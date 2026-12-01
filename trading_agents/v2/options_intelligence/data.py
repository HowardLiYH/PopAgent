"""Native options archive normalization; raw fields and unresolved semantics survive."""

import csv
import datetime as dt
import hashlib
import io
import math
from pathlib import Path
import re
import zipfile
from zoneinfo import ZoneInfo


DAY = 86_400_000
HOUR = 3_600_000


def archive_rows(path, expected_sha256):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("source hash differs")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if len(entries) != 1 or entries[0].file_size > 10_000_000:
            raise ValueError("archive member/expansion cap")
        with archive.open(entries[0]) as stream:
            yield from csv.DictReader(io.TextIOWrapper(stream))


def index_snapshot(rows, origin_ms, max_age_ms=60_000):
    cutoff = origin_ms - HOUR
    selected = None
    previous = None
    count = duplicates = 0
    for row in rows:
        t, value = int(row["calc_time"]), float(row["index_value"])
        if (
            row["symbol"] != "BTCBVOLUSDT"
            or t <= 0
            or not math.isfinite(value)
            or value <= 0
        ):
            raise ValueError("invalid native index row")
        if previous and t < previous[0]:
            raise ValueError("unsorted native index")
        if previous and t == previous[0]:
            if value != previous[1]:
                raise ValueError("conflicting native index revision")
            duplicates += 1
        else:
            count += 1
        previous = (t, value)
        if t < cutoff:
            selected = (t, value)
    if selected is None or cutoff - selected[0] > max_age_ms:
        return {
            "origin": origin_ms,
            "eligible": False,
            "reason": "stale_or_missing_index",
            "rows": count,
        }
    t, value = selected
    return {
        "origin": origin_ms,
        "eligible": True,
        "index_event_ms": t,
        "index_available_ms": t + 300000,
        "availability_basis": "modeled_5min_not_historical_receipt",
        "index_points": value,
        "iv_feature": math.log(value),
        "rows": count,
        "duplicates": duplicates,
        "cutoff_age_ms": cutoff - t,
    }


def normalize_chain(row, source_hash, received_ms):
    match = re.fullmatch(r"(BTC|ETH)-(\d{6})-(\d+(?:\.\d+)?)-([CP])", row["symbol"])
    if not match:
        raise ValueError("unrecognized native option identity")
    asset, expiry, strike, side = match.groups()
    expiry_date = dt.datetime.strptime(expiry, "%y%m%d").date()
    date = dt.date.fromisoformat(row["date"])
    hour = int(row["hour"])
    if not 0 <= hour < 24:
        raise ValueError("bad hour")
    if row["type"] != side or row["underlying"] != asset + "USDT":
        raise ValueError("native identity mismatch")
    flags = []
    if expiry_date <= date:
        flags.append("expiry_date_reached;exact_expiry_clock_unverified")
    if row["strike"] != strike:
        if row["strike"] != expiry + "-" + strike:
            raise ValueError("unexplained strike discrepancy")
        flags.append("strike_field_contains_expiry;parsed_native_id")

    def number(name):
        value = row.get(name)
        if value in (None, ""):
            return None
        result = float(value)
        if not math.isfinite(result):
            raise ValueError("nonfinite chain field")
        return result

    numbers = {
        name: number(name)
        for name in [
            "best_bid_price",
            "best_ask_price",
            "mark_price",
            "mark_iv",
            "delta",
            "gamma",
            "vega",
            "theta",
            "openinterest_contracts",
            "openinterest_usdt",
            "volume_contracts",
            "volume_usdt",
            "best_buy_iv",
            "best_sell_iv",
        ]
    }
    bid, ask = numbers["best_bid_price"], numbers["best_ask_price"]
    if bid is not None and ask is not None and bid > ask:
        flags.append("crossed_quote_ineligible")
    if numbers["volume_usdt"] == numbers["volume_contracts"] and numbers[
        "volume_contracts"
    ] not in (None, 0):
        flags.append("volume_usdt_duplicates_contracts;unit_unverified")
    if (
        numbers["openinterest_contracts"] is not None
        and numbers["openinterest_contracts"] < 0
    ):
        flags.append("invalid_oi")
    hour_start = int(
        dt.datetime.combine(date, dt.time(hour), dt.timezone.utc).timestamp() * 1000
    )
    return {
        "venue": "Binance",
        "namespace": "option_EOHSummary",
        "native_id": row["symbol"],
        "underlying": row["underlying"],
        "side": "call" if side == "C" else "put",
        "expiry_date": str(expiry_date),
        "expiry_ms_verified": None,
        "strike": float(strike),
        "source_strike_raw": row["strike"],
        "hour_start_ms": hour_start,
        "conservative_summary_end_ms": hour_start + HOUR,
        "public_available_ms_verified": None,
        "received_ms": received_ms,
        "source_hash": source_hash,
        "source_revision": source_hash,
        "premium_quote_currency": "USDT",
        "historical_multiplier_verified": None,
        "greek_convention_verified": False,
        "oi_asof_verified": False,
        "chain_complete": False,
        "feature_status": "schema_fixture_only;not2025OI_or_verified_GEX",
        "quality_flags": flags,
        **numbers,
    }


def session_boundary(date, holiday_dates, early_close, timezone="America/New_York"):
    if date.weekday() >= 5 or date.isoformat() in holiday_dates:
        return None
    hour, minute = early_close.get(date.isoformat(), (16, 0))
    return dt.datetime.combine(
        date, dt.time(hour, minute), ZoneInfo(timezone)
    ).astimezone(dt.timezone.utc)
