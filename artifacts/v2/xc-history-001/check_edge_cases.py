"""Offline counterexamples for gaps, valid signed funding and event preservation."""

import copy
import datetime as dt
from decimal import Decimal
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import audit_sample as audit


root = Path(".evidence/xc-20261201/market")
receipts = {
    r["name"]: r for r in json.loads((root / "requests.json").read_text())["requests"]
}
bars = audit.read_zip(root, "BTCUSDT_klines", receipts)
checks = []


def reject(name, rows):
    try:
        audit.audit_bars(rows)
    except AssertionError:
        checks.append(name)
    else:
        raise AssertionError("Invalid fixture accepted: " + name)


reject("missing_bar_rejected", bars[:-1])
reject("duplicate_bar_rejected", bars + bars[-1:])
bad = copy.deepcopy(bars)
bad[1]["close"] = "NaN"
reject("nan_price_rejected", bad)
bad = copy.deepcopy(bars)
bad[1]["taker_buy_volume"] = str(Decimal(bad[1]["volume"]) + 1)
reject("impossible_taker_volume_rejected", bad)
funding = audit.read_zip(root, "NVDAUSDT_fundingRate", receipts)
result = audit.audit_funding(funding, "NVDAUSDT")
assert result["rows"] == 95 and len(result["multi_event_hour_slots"]) == 1
checks.append("two_same_hour_funding_events_preserved")
assert audit.finite("-0.01") < 0
checks.append("negative_funding_accepted")
for q in (Decimal("2"), Decimal("-2")):
    mark, dividend = Decimal("200"), Decimal("0.25")
    cash = -q * mark * (-dividend / mark)
    assert cash == q * dividend
    assert (
        q * (-dividend) + cash == 0
    )  # Idealized ex-dividend drop, not actual market PnL.
checks.append("synthetic_cash_dividend_sign_and_no_double_count")
ny = ZoneInfo("America/New_York")
for month, expected_hour in ((9, 0), (12, 1)):
    local = dt.datetime(2026, month, 9, 20, tzinfo=ny)
    assert local.astimezone(dt.timezone.utc).hour == expected_hour
checks.append("ET_dividend_clock_respects_DST")
out = {"checks": checks, "passed": len(checks), "actual_financial_replay": False}
Path(__file__).with_name("edge_case_checks.json").write_text(
    json.dumps(out, indent=2) + "\n"
)
print(json.dumps(out))
