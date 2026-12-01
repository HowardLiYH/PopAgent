import json
import pytest
from trading_agents.v2.execution_audit.sources import current_metadata, catalog


def test_current_metadata_cannot_establish_historical_filters():
    rows = []
    for base in ("BTC", "ETH", "SOL"):
        rows.append(
            dict(
                symbol=base + "USDT",
                baseAsset=base,
                quoteAsset="USDT",
                marginAsset="USDT",
                contractType="PERPETUAL",
                status="TRADING",
                onboardDate=1,
                pricePrecision=8,
                quantityPrecision=8,
                filters=[
                    dict(
                        filterType="LOT_SIZE",
                        minQty=".001",
                        maxQty="100",
                        stepSize=".001",
                    ),
                    dict(
                        filterType="MARKET_LOT_SIZE",
                        minQty=".001",
                        maxQty="100",
                        stepSize=".001",
                    ),
                    dict(
                        filterType="PRICE_FILTER",
                        minPrice=".01",
                        maxPrice="1000000",
                        tickSize=".01",
                    ),
                    dict(filterType="MIN_NOTIONAL", notional="100"),
                ],
            )
        )
    r = current_metadata(json.dumps(dict(symbols=rows)), "2026-12-01")
    assert r["BTCUSDT"]["filters"]["LOT_SIZE"]["stepSize"] == ".001"
    assert r["BTCUSDT"]["historical_2025_eligibility"].startswith("unknown")
    assert not r["BTCUSDT"]["price_precision_is_tick"]
    rows[0]["filters"].append(rows[0]["filters"][0])
    with pytest.raises(ValueError, match="duplicate"):
        current_metadata(json.dumps(dict(symbols=rows)), "2026-12-01")


def test_catalog_absence_requires_exact_prefix_and_complete_response():
    body = '<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/"><Name>data.binance.vision</Name><Prefix>fixed</Prefix><IsTruncated>false</IsTruncated></ListBucketResult>'
    assert catalog(body, "fixed")["empty_complete_prefix"]
    assert not catalog(body.replace("false", "true"), "fixed")["empty_complete_prefix"]
    with pytest.raises(ValueError, match="prefix"):
        catalog(body, "other")


def test_catalog_presence_is_not_payload_or_liquidity_verification():
    body = '<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/"><Name>data.binance.vision</Name><Prefix>fixed</Prefix><IsTruncated>false</IsTruncated><Contents><Key>fixed.zip</Key><Size>123</Size></Contents></ListBucketResult>'
    r = catalog(body, "fixed")
    assert r["objects"][0]["bytes"] == 123
    assert not r["payload_verified"] and not r["liquidity_eligibility"]
    with pytest.raises(ValueError, match="member"):
        catalog(body.replace("123", "-1"), "fixed")
