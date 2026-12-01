from copy import deepcopy
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from trading_agents.v2.execution_fidelity.engine import InventoryCashbook, MODE
from trading_agents.v2.execution_fidelity.marks import HOUR, DELAY
from trading_agents.v2.rule_execution.engine import (
    RuleEngine,
    adapt,
    resolve_rule,
    round_delta,
)

CFG = json.loads(Path("configs/v2/er_frozen.json").read_text())


def account(symbol="BTCUSDT", price="100", held="0"):
    return SimpleNamespace(
        positions={symbol: {"q": D(held)}},
        prices={symbol: D(price)},
        price_clocks={symbol: HOUR},
        equity=D("10000"),
    )


def mark(h, symbol="BTCUSDT", price="100"):
    return dict(
        id=f"mark{h}",
        kind="valuation",
        schema=MODE,
        known_ms=h * HOUR + DELAY,
        boundary_ms=h * HOUR,
        prices={symbol: price},
        basis="binance_native_mark_close",
        availability_basis="retrospective_boundary_plus5min_assumption",
        source_hashes={symbol: "a" * 64},
    )


def setup():
    e = RuleEngine(["BTCUSDT"], registry=CFG["scenarios"]["C"], scenario="C")
    e.act(mark(1))
    e.propose_weights("d", 2 * HOUR, {"BTCUSDT": 0.1})
    oid = next(iter(e.orders))
    c = dict(
        id="fill",
        kind="print",
        known_ms=3 * HOUR,
        order_id=oid,
        price="100",
        available_quantity="10",
        basis="native_trade_first_print",
        source_symbol="BTCUSDT",
        source_hash="b" * 64,
        event_open_ms=3 * HOUR,
    )
    return e, c


@pytest.mark.parametrize(
    "delta,minimum,step,expected",
    [
        ("0.001999", "0.001", "0.001", "0.001"),
        ("-0.001999", "0.001", "0.001", "-0.001"),
        ("0.0199", "0.01", "0.01", "0.01"),
        ("-0.0199", "0.01", "0.01", "-0.01"),
        ("0.000999", "0.001", "0.001", "0"),
        ("1", "1", "0.000001", "1"),
        ("0.0099", "0.003", "0.002", "0.009"),
        ("-0.0099", "0.003", "0.002", "-0.009"),
    ],
)
def test_hand_calculated_toward_zero_and_offset_grids(delta, minimum, step, expected):
    assert round_delta(delta, minimum, step) == D(expected)


@pytest.mark.parametrize(
    "symbol,price,weight,expected",
    [
        ("BTCUSDT", "50000", "0.00999", "0.001"),
        ("ETHUSDT", "2000", "0.00219", "0.010"),
        ("SOLUSDT", "100", "0.000599", "0.05"),
    ],
)
def test_current_three_assets_hand_boundaries(symbol, price, weight, expected):
    targets, rows = adapt(
        account(symbol, price), CFG["scenarios"]["C"], 2 * HOUR, {symbol: weight}
    )
    assert D(targets[symbol]) == D(expected)
    assert rows[0]["evidence_class"] == "CURRENT_METADATA_COUNTERFACTUAL"
    assert rows[0]["was_rounded"]


def test_dated_notional_is_on_rounded_delta_and_never_rounds_up():
    a = account(price="50000")
    targets, r = adapt(a, CFG["scenarios"]["B"], 2 * HOUR, {"BTCUSDT": "0.0099999"})
    assert targets["BTCUSDT"] == "0" and r[0]["reasons"] == ["below_minimum_notional"]
    targets, r = adapt(a, CFG["scenarios"]["B"], 2 * HOUR, {"BTCUSDT": "0.01"})
    assert D(targets["BTCUSDT"]) == D(".002") and not r[0]["reasons"]


def test_scheduled_sol_transition_does_not_invent_step_history():
    registry = CFG["scenarios"]["B"]
    t = 1744191000000
    before = resolve_rule(registry, "SOLUSDT", t - 1)
    after = resolve_rule(registry, "SOLUSDT", t)
    assert before["minimum_quantity"] == "1" and after["minimum_quantity"] == "0.01"
    assert before["step"] == after["step"] == "0.000001"
    assert (
        "step" in before["assumed_fields"]
        and "minimum_notional" in before["assumed_fields"]
    )
    assert round_delta("0.5", before["minimum_quantity"], before["step"]) == 0
    assert round_delta("0.5", after["minimum_quantity"], after["step"]) == D(".5")


def test_unknown_future_expired_rules_and_missing_mark_are_not_zero_prices():
    reg = deepcopy(CFG["scenarios"]["C"])
    for change in [
        {"evidence_class": "UNKNOWN"},
        {"step": None},
        {"version": "unknown-future-v99"},
        {"effective_from_ms": 3 * HOUR},
        {"effective_to_ms": 2 * HOUR},
    ]:
        candidate = deepcopy(reg)
        candidate["BTCUSDT"].update(change)
        targets, rows = adapt(account(), candidate, 2 * HOUR, {"BTCUSDT": ".1"})
        assert targets["BTCUSDT"] == "0" and rows[0]["reasons"] == [
            "unknown_or_out_of_interval_rule"
        ]
    a = account()
    a.prices = {}
    _, rows = adapt(a, reg, 2 * HOUR, {"BTCUSDT": ".1"})
    assert rows[0]["mark"] is None and rows[0]["desired_quantity"] is None
    assert rows[0]["reasons"] == ["missing_stale_or_unavailable_mark"]


def test_reversal_rounds_delta_not_target_and_has_no_implicit_reduce_only():
    a = account(price="100", held="0.5015")
    targets, rows = adapt(a, CFG["scenarios"]["C"], 2 * HOUR, {"BTCUSDT": "-0.005"})
    assert D(rows[0]["raw_delta"]) == D("-1.0015")
    assert D(rows[0]["rounded_delta"]) == D("-1.001")
    assert D(targets["BTCUSDT"]) == D("-.4995")
    # A physically reducing subminimum order has no inferred exception.
    _, rows = adapt(
        account(price="100", held="1"),
        CFG["scenarios"]["C"],
        2 * HOUR,
        {"BTCUSDT": ".009"},
    )
    assert rows[0]["reasons"] == ["below_minimum_notional"]
    e, _ = setup()
    c = deepcopy(e.actions[1]["command"])
    c.update(id="other", reduce_only=True)
    with pytest.raises(ValueError, match="reduce-only"):
        e.act(c)


def test_maximum_and_risk_pending_checks_follow_rule_rounding():
    _, rows = adapt(
        account(price="1"), CFG["scenarios"]["C"], 2 * HOUR, {"BTCUSDT": ".02"}
    )
    assert rows[0]["reasons"] == ["above_maximum_quantity"]
    e, _ = setup()
    r = e.propose_weights("pending", 2 * HOUR + 1, {"BTCUSDT": 0.2})
    assert "pending_batch" in r["reasons"] and not r["approved"]
    e = RuleEngine(["BTCUSDT"], registry=CFG["scenarios"]["C"], scenario="C")
    e.act(mark(1))
    r = e.propose_weights("too_large", 2 * HOUR, {"BTCUSDT": 0.3})
    assert "concentration:BTCUSDT" in r["reasons"] and not e.orders


def test_partial_fills_are_not_new_orders_duplicates_restart_and_cashbook():
    with localcontext() as ctx:
        ctx.prec = 40
        e, c = setup()
        c["available_quantity"] = "0.0005"
        r = e.act(c)
        assert r["fill"] and r["quantity"] == "0.000500"
        book = InventoryCashbook(["BTCUSDT"])
        book.fill("BTCUSDT", 3 * HOUR, r["quantity"], r["price"], r["fee"])
        assert e.account.equity == book.equity({"BTCUSDT": "100"})
        checkpoint = e.checkpoint()
        assert e.act(c) is False and e.checkpoint() == checkpoint
        assert RuleEngine.restore(checkpoint).checkpoint() == checkpoint
        e.act(dict(id="expire", kind="expiry", known_ms=4 * HOUR))
        assert not e.pending and next(iter(e.orders.values()))["status"] == "expired"
        assert RuleEngine.restore(e.checkpoint()).checkpoint() == e.checkpoint()
        tamper = deepcopy(checkpoint)
        tamper["registry"]["BTCUSDT"]["step"] = ".01"
        with pytest.raises(ValueError):
            RuleEngine.restore(tamper)


def test_early_fill_future_marks_and_altered_adapter_cannot_change_prior_intent():
    e, c = setup()
    early = dict(c, id="early", known_ms=2 * HOUR + 1, event_open_ms=2 * HOUR + 1)
    assert not e.act(early)["fill"]
    intent = deepcopy(e.actions[1])
    e.act(c)
    e.act(mark(4, price="5000"))
    assert e.actions[1] == intent
    e, _ = setup()
    c = deepcopy(e.actions[1]["command"])
    c["id"] = "altered"
    c["targets"]["BTCUSDT"] = "9"
    with pytest.raises(ValueError, match="altered"):
        e.act(c)
