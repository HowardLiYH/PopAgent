"""Independent cash-flow audit covers reversals and both funding-rate signs."""

from copy import deepcopy
import pytest
from tools.v2.audit_long_utility import reference_equity


def fixture():
    def event(time, payload):
        return {
            "clock": {"received_ms": time},
            "instrument": {"instrument_id": "BTCUSDT"},
            "payload": payload,
        }

    events = [
        event(t, {"kind": "context", "mark_price": str(p)})
        for t, p in ((0, 100), (1, 100), (2, 110), (3, 108), (4, 106))
    ]
    events += [
        event(2, {"kind": "funding", "rate": ".01", "reference_price": "110"}),
        event(4, {"kind": "funding", "rate": "-.02", "reference_price": "108"}),
    ]
    fills = [
        {
            "time_ms": t,
            "instrument": {"instrument_id": "BTCUSDT"},
            "side": side,
            "quantity_base": qty,
            "price": price,
            "fee_settlement": fee,
        }
        for t, side, qty, price, fee in (
            (1, "BUY", "2", "101", ".202"),
            (3, "SELL", "3", "109", ".327"),
        )
    ]
    states = [
        {
            "asof_ms": t,
            "equity": equity,
            "fees_paid": fees,
            "funding_pnl": funding,
            "external_flows": "0",
            "positions": [{"asset": "BTCUSDT", "quantity": qty, "notional": notional}],
        }
        for t, equity, fees, funding, qty, notional in (
            (0, "10000", "0", "0", "0", "0"),
            (1, "9997.798", ".202", "0", "2", "200"),
            (2, "10015.598", ".202", "-2.2", "2", "220"),
            (3, "10014.271", ".529", "-2.2", "-1", "-108"),
            (4, "10014.111", ".529", "-4.36", "-1", "-106"),
        )
    ]
    return events, fills, states


def test_cash_flow_reference_matches_hand_computed_reversal_and_funding():
    report = reference_equity(*fixture())
    assert report["hourly_states_reconstructed"] == 5
    assert float(report["maximum_equity_error_usdt"]) == 0
    assert report["funding_pnl"] == "-4.36"


def test_cash_flow_reference_rejects_corrupt_equity_and_missing_time():
    events, fills, states = fixture()
    broken = deepcopy(states)
    broken[-1]["equity"] = "10014.12"
    with pytest.raises(ValueError, match="equity discrepancy"):
        reference_equity(events, fills, broken)
    broken = deepcopy(states)
    broken[-1]["asof_ms"] = 99
    with pytest.raises(ValueError, match="unreconstructed"):
        reference_equity(events, fills, broken)
