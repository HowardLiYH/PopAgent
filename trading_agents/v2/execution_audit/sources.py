"""Validate current-only contract metadata and bounded public archive catalogs."""

from decimal import Decimal
import json
import xml.etree.ElementTree as ET

SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")


def current_metadata(body, received_at):
    source = json.loads(body)
    rows = [r for r in source["symbols"] if r["symbol"] in SYMBOLS]
    if len(rows) != 3 or {r["symbol"] for r in rows} != set(SYMBOLS):
        raise ValueError("exact three native symbols required")
    result = {}
    for r in rows:
        if (
            r["contractType"] != "PERPETUAL"
            or r["quoteAsset"] != "USDT"
            or r["marginAsset"] != "USDT"
        ):
            raise ValueError("wrong contract identity")
        filters = {f["filterType"]: f for f in r["filters"]}
        if len(filters) != len(r["filters"]):
            raise ValueError("ambiguous duplicate filter")
        for kind, fields in (
            ("LOT_SIZE", ("minQty", "maxQty", "stepSize")),
            ("MARKET_LOT_SIZE", ("minQty", "maxQty", "stepSize")),
            ("PRICE_FILTER", ("minPrice", "maxPrice", "tickSize")),
            ("MIN_NOTIONAL", ("notional",)),
        ):
            for field in fields:
                value = Decimal(filters[kind][field])
                if not value.is_finite() or value < 0:
                    raise ValueError("invalid filter number")
        result[r["symbol"]] = dict(
            symbol=r["symbol"],
            base_asset=r["baseAsset"],
            quote_asset=r["quoteAsset"],
            margin_asset=r["marginAsset"],
            contract_type=r["contractType"],
            status=r["status"],
            onboard_ms=r["onboardDate"],
            filters=filters,
            market_take_bound=r.get("marketTakeBound"),
            observed_at=received_at,
            historical_2025_eligibility="unknown; current snapshot cannot be backdated",
            price_precision_is_tick=False,
            quantity_precision_is_step=False,
        )
    return result


def catalog(body, prefix):
    root = ET.fromstring(body)
    ns = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
    if (
        root.tag != "{http://s3.amazonaws.com/doc/2006-03-01/}ListBucketResult"
        or root.findtext("s:Name", namespaces=ns) != "data.binance.vision"
        or root.findtext("s:Prefix", namespaces=ns) != prefix
    ):
        raise ValueError("wrong catalog bucket/prefix")
    truncated = root.findtext("s:IsTruncated", namespaces=ns)
    if truncated not in ("true", "false"):
        raise ValueError("missing completeness marker")
    rows = []
    for item in root.findall("s:Contents", ns):
        key = item.findtext("s:Key", namespaces=ns)
        size = int(item.findtext("s:Size", namespaces=ns))
        if not key.startswith(prefix) or size < 0:
            raise ValueError("invalid catalog member")
        rows.append(
            dict(
                key=key,
                bytes=size,
                last_modified=item.findtext("s:LastModified", namespaces=ns),
            )
        )
    if len({r["key"] for r in rows}) != len(rows):
        raise ValueError("duplicate catalog member")
    return dict(
        prefix=prefix,
        objects=rows,
        truncated=truncated == "true",
        empty_complete_prefix=not rows and truncated == "false",
        payload_verified=False,
        liquidity_eligibility=False,
    )
