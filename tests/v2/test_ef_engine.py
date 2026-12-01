from decimal import Decimal
import pytest
from trading_agents.v2.cross_asset.xpr.account import ResearchAccount
from trading_agents.v2.execution_fidelity.engine import (
    MODE,
    MarkAccount,
    MarkEngine,
    InventoryCashbook,
)
from trading_agents.v2.execution_fidelity.marks import HOUR, DELAY


def mark(h, price="100"):
    return dict(
        id=f"mark{h}",
        kind="valuation",
        schema=MODE,
        known_ms=h * HOUR + DELAY,
        boundary_ms=h * HOUR,
        prices={"BTCUSDT": price},
        basis="binance_native_mark_close",
        availability_basis="retrospective_boundary_plus5min_assumption",
        source_hashes={"BTCUSDT": "a" * 64},
    )


def setup(cost=1):
    e = MarkEngine(["BTCUSDT"], cost_multiplier=cost)
    e.act(mark(1))
    e.propose_weights("decision", 2 * HOUR, {"BTCUSDT": 0.1})
    order = next(iter(e.orders))
    command = dict(
        id="fill",
        kind="print",
        known_ms=3 * HOUR,
        order_id=order,
        price="105",
        available_quantity="10",
        basis="native_trade_first_print",
        source_symbol="BTCUSDT",
        source_hash="b" * 64,
        event_open_ms=3 * HOUR,
    )
    return e, command


def funding(effective, reference="110", rate="0.01"):
    return dict(
        id="fund",
        kind="verified_settlement",
        schema=MODE,
        known_ms=effective + DELAY,
        effective_ms=effective,
        symbol="BTCUSDT",
        reference=reference,
        rate=rate,
        basis="observed_funding_reference",
        classification="Regular",
        source_hash="c" * 64,
        source_event_id="fund",
    )


def test_mark_trade_and_funding_prices_stay_distinct_and_cashbook_reconciles():
    e, command = setup()
    r = e.act(command)
    assert r["price"] == "105.01050000"
    assert e.account.prices["BTCUSDT"] == Decimal(100)
    book = InventoryCashbook(["BTCUSDT"])
    book.fill("BTCUSDT", 3 * HOUR, r["quantity"], r["price"], r["fee"])
    e.act(funding(3 * HOUR + 1))
    held, flow = book.settle("BTCUSDT", 3 * HOUR + 1, "110", "0.01")
    assert held == 10 and flow == -11
    e.act(mark(4, "120"))
    assert e.account.equity == book.equity({"BTCUSDT": "120"})
    # 10 * (120 - 105.0105) - 0.5250525 - 11, plus initial cash.
    assert e.account.equity == Decimal("10138.36994750000000")
    assert MarkEngine.restore(e.checkpoint()).checkpoint() == e.checkpoint()
    assert (
        MarkAccount.restore(e.account.checkpoint()).checkpoint()
        == e.account.checkpoint()
    )


def test_tied_funding_uses_pre_fill_quantity_and_duplicates_are_idempotent():
    e, c = setup()
    e.act(c)
    e.act(funding(3 * HOUR))
    assert e.account.funding == 0
    before = e.checkpoint()
    assert e.act(c) is False
    assert e.checkpoint() == before


def test_reject_trade_as_mark_and_mark_as_fill_without_relaxing_old_modes():
    for field, value in [
        ("basis", "trade_close"),
        ("source_hashes", {}),
        ("known_ms", HOUR + DELAY - 1),
    ]:
        e = MarkEngine(["BTCUSDT"])
        bad = mark(1)
        bad[field] = value
        with pytest.raises(ValueError):
            e.act(bad)
        assert e.account.halted
    e, c = setup()
    c["basis"] = "binance_native_mark_close"
    with pytest.raises(ValueError):
        e.act(c)
    assert e.account.fees == 0
    with pytest.raises(ValueError):
        ResearchAccount(["BTCUSDT"], MODE)
    with pytest.raises(ValueError):
        MarkEngine(["NVDAUSDT"])


def test_stale_marks_and_hour_mark_funding_substitution_rejected():
    e, c = setup()
    c.update(known_ms=4 * HOUR, event_open_ms=4 * HOUR)
    with pytest.raises(ValueError, match="stale"):
        e.act(c)
    e, c = setup()
    e.act(c)
    f = funding(3 * HOUR + 1)
    f["basis"] = "binance_native_mark_close"
    with pytest.raises(ValueError):
        e.act(f)


def test_fixed_fill_valuation_identity_long_short_and_cash():
    book = InventoryCashbook(["BTCUSDT", "ETHUSDT"])
    book.fill("BTCUSDT", 1, "2", "100", "1")
    book.fill("ETHUSDT", 1, "-3", "50", "1")
    trade = {"BTCUSDT": "110", "ETHUSDT": "40"}
    marks = {"BTCUSDT": "111", "ETHUSDT": "42"}
    assert book.equity(marks) - book.equity(trade) == 2 * 1 - 3 * 2
    assert InventoryCashbook(["BTCUSDT"]).equity({}) == 10000


def test_identical_fill_doubled_cost_and_future_mark_do_not_change_prior_decision():
    a, ca = setup(1)
    b, cb = setup(2)
    assert a.orders == b.orders
    ra = a.act(ca)
    rb = b.act(cb)
    assert Decimal(rb["fee"]) > Decimal(ra["fee"])
    assert Decimal(rb["price"]) > Decimal(ra["price"])
    assert b.account.equity < a.account.equity
    before = a.actions[:2]
    a.act(mark(4, "5000"))
    assert a.actions[:2] == before
