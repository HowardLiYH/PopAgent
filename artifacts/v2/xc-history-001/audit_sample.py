"""Offline integrity/coverage audit. Does not calculate returns or strategy PnL."""

from collections import Counter
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

SYMBOLS = ("BTCUSDT", "XAUUSDT", "XAGUSDT", "NVDAUSDT", "SPYUSDT")
START, END, HOUR = 1788220800000, 1790812800000, 3_600_000


def finite(value, nonnegative=False, positive=False):
    x = Decimal(value)
    assert x.is_finite(), "nonfinite numeric field"
    assert not nonnegative or x >= 0, "negative unsigned field"
    assert not positive or x > 0, "nonpositive price"
    return x


def audit_bars(rows):
    times = [int(r["open_time"]) for r in rows]
    assert times == list(range(START, END, HOUR)), (
        "gap, duplicate, order or range error"
    )
    for r in rows:
        o, h, low, c = [
            finite(r[k], positive=True) for k in ("open", "high", "low", "close")
        ]
        assert low <= min(o, c) <= max(o, c) <= h, "OHLC ordering"
        assert int(r["close_time"]) == int(r["open_time"]) + HOUR - 1
        for total, buy in (
            ("volume", "taker_buy_volume"),
            ("quote_volume", "taker_buy_quote_volume"),
        ):
            assert finite(r[buy], nonnegative=True) <= finite(
                r[total], nonnegative=True
            )
        assert int(r["count"]) >= 0
    return {
        "rows": len(rows),
        "missing_hours": 0,
        "duplicate_hours": 0,
        "first_open_ms": times[0],
        "last_close_ms": int(rows[-1]["close_time"]),
        "zero_volume_rows": sum(Decimal(r["volume"]) == 0 for r in rows),
    }


def audit_funding(rows, symbol):
    times = [int(r["calc_time"]) for r in rows]
    assert times and times == sorted(times)
    assert all(START <= t < END for t in times)
    for r in rows:
        finite(r["last_funding_rate"])  # Negative funding is valid.
        assert finite(r["funding_interval_hours"], positive=True) <= 24
    # Diagnose extra events without changing their original timestamps or assigning types.
    slots = Counter(t // HOUR * HOUR for t in times)
    nominal_hours = 4 if symbol in ("XAUUSDT", "XAGUSDT") else 8
    expected = set(range(START, END, nominal_hours * HOUR))
    assert expected.issubset(slots), "missing nominal funding slot"
    return {
        "rows": len(rows),
        "fields": list(rows[0]),
        "interval_counts": dict(Counter(r["funding_interval_hours"] for r in rows)),
        "exact_timestamp_duplicates": len(times) - len(set(times)),
        "multi_event_hour_slots": {str(t): n for t, n in slots.items() if n > 1},
        "nominal_slots_missing": 0,
        "non_nominal_hour_slots": len(set(slots) - expected),
        "off_hour_events_at_least_one_second": [t for t in times if t % HOUR >= 1000],
        "first_event_ms": times[0],
        "last_event_ms": times[-1],
        "has_rate_type": "rateType" in rows[0],
        "has_settlement_mark": "markPrice" in rows[0],
        "cashflow_completeness_certified": False,
    }


def read_zip(root, name, receipts):
    raw = (root / (name + ".body")).read_bytes()
    checksum = (root / (name + "_checksum.body")).read_bytes()
    for key, data in ((name, raw), (name + "_checksum", checksum)):
        assert receipts[key]["status"] == "success"
        assert hashlib.sha256(data).hexdigest() == receipts[key]["sha256"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert len(z.namelist()) == 1
        assert z.infolist()[0].file_size < 10_000_000
        assert z.testzip() is None
        expected_hash, expected_file = checksum.decode().strip().split()
        assert expected_file == name_to_archive(name), "checksum filename mismatch"
        assert expected_hash == hashlib.sha256(raw).hexdigest(), (
            "provider checksum mismatch"
        )
        return list(
            csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8"))
        )


def name_to_archive(name):
    symbol, feed = name.split("_", 1)
    return f"{symbol}-{'1h' if feed == 'klines' else 'fundingRate'}-2026-09.zip"


def main():
    root, output = Path(sys.argv[1]), Path(sys.argv[2])
    ledger = json.loads((root / "requests.json").read_text())
    plan_path = Path(__file__).with_name("sample_plan.json")
    assert hashlib.sha256(plan_path.read_bytes()).hexdigest() == ledger["plan_sha256"]
    plan = json.loads(plan_path.read_text())
    assert plan["frozen_at"] < ledger["started_at"]
    receipts = {r["name"]: r for r in ledger["requests"]}
    assert len(receipts) == len(ledger["requests"]) == 21
    assert [r["url"] for r in ledger["requests"]] == [
        r["url"] for r in plan["requests"]
    ]
    report = {
        "period_utc": plan["period_utc"],
        "symbols": {},
        "provider_checksums_passed": 10,
        "requests": 21,
        "received_bytes": sum(r["bytes"] for r in receipts.values()),
        "usd": 0,
        "financial_backtest_run": False,
    }
    archive_btc = None
    for symbol in SYMBOLS:
        bars = read_zip(root, symbol + "_klines", receipts)
        funding = read_zip(root, symbol + "_fundingRate", receipts)
        report["symbols"][symbol] = {
            "bars": audit_bars(bars),
            "funding": audit_funding(funding, symbol),
        }
        if symbol == "BTCUSDT":
            archive_btc = funding
    raw = (root / "BTCUSDT_funding_rest.body").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == receipts["BTCUSDT_funding_rest"]["sha256"]
    rest = json.loads(raw)
    assert 0 < len(rest) < 1000
    assert all(r["symbol"] == "BTCUSDT" and r["rateType"] == "Regular" for r in rest)
    assert all(finite(r["markPrice"], positive=True) for r in rest)
    a = [(int(r["calc_time"]), Decimal(r["last_funding_rate"])) for r in archive_btc]
    b = [(r["fundingTime"], Decimal(r["fundingRate"])) for r in rest]
    assert a == b, "BTC archive/REST disagreement"
    report["btc_cross_source"] = {
        "events": len(rest),
        "timestamps_and_rates_exact_match": True,
        "regular_events": len(rest),
        "positive_settlement_marks": len(rest),
    }
    report["matched_hour_slots"] = 720
    report["bar_rows"] = 3600
    report["funding_archive_rows"] = sum(
        v["funding"]["rows"] for v in report["symbols"].values()
    )
    report["limits"] = [
        "30 calendar dates, not 3600 independent observations",
        "Source checksums do not prove original availability or economic accuracy",
        "TradFi archive events have no type or settlement mark; special classification unverified",
        "No TradFi mark/index/vendor data acquired; no financial efficacy claim",
    ]
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
