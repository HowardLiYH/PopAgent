from copy import deepcopy
from decimal import Decimal

import numpy as np
import pytest

from trading_agents.v2.cross_asset.panel import HOUR, DELAY
from trading_agents.v2.cross_asset.xpr.account import ResearchAccount
from trading_agents.v2.cross_asset.xpr.allocation import ResearchEngine, allocate
from trading_agents.v2.cross_asset.xpr.fixtures import (
    synthetic_replay,
    independent_equity_states,
)


@pytest.mark.parametrize("n", [1, 3, 5, 13])
@pytest.mark.parametrize(
    "mode", ["native_trade_proxy", "verified_funding_trade_valuation"]
)
def test_complete_n_replay(n, mode):
    engine, states, result = synthetic_replay(n, mode)
    assert Decimal(independent_equity_states(engine, states)) <= Decimal("1e-18")
    assert result["orders"]["expired"] == 1 and result["orders"]["filled"] >= 1
    assert engine.account.positions["SYNTHETIC00"]["q"] < 0
    assert Decimal(result["tie_before_quantity"]) > 0
    assert Decimal(result["tie_after_quantity"]) < 0
    assert engine.account.fees > 0
    assert engine.account.apply(engine.account.journal[-1]["event"]) is False
    repeated, _, _ = synthetic_replay(n, mode)
    assert repeated.checkpoint() == engine.checkpoint()


@pytest.mark.parametrize("n", [1, 3, 5, 13])
def test_cash_and_allocator(n):
    engine, states, result = synthetic_replay(n, cash=True)
    assert (
        engine.account.equity == 10000
        and engine.account.fees == 0
        and engine.account.funding == 0
    )
    assert independent_equity_states(engine, states) == "0"
    v = np.linspace(0.00001, 0.001, n)
    r = 0.2 * np.eye(n) + 0.8 * np.ones((n, n))
    sigma = r * np.sqrt(v[:, None] * v[None, :])
    for signs in [np.ones(n), np.where(np.arange(n) % 2 == 0, 1, -1)]:
        w = allocate(signs, v, sigma)
        assert abs(w).sum() <= 1 and np.max(abs(w)) <= 0.25
        assert np.sqrt(w @ sigma @ w) * np.sqrt(365) <= 0.1 + 1e-12
    assert allocate(np.zeros(n), v, sigma) is None
    assert allocate(np.ones(n), v, np.zeros((n, n))) is None


def seeded():
    e = ResearchEngine(["A", "B", "C", "D", "E"])
    e.act(
        {
            "id": "v",
            "kind": "valuation",
            "schema": "native_trade_proxy",
            "known_ms": HOUR + DELAY,
            "boundary_ms": HOUR,
            "prices": {s: "100" for s in e.account.symbols},
        }
    )
    return e


def test_independent_risk_pending_stale_cash_unknown():
    e = seeded()
    result = e.propose_weights(
        "too-big", 2 * HOUR, {s: 0.25 for s in e.account.symbols}
    )
    assert (
        not result["approved"] and "margin_fee_gap_pending_reserve" in result["reasons"]
    )
    result = e.propose_weights("valid", 2 * HOUR, {"A": 0.1})
    assert result["approved"]
    assert not e.propose_weights("pending", 2 * HOUR, {"B": 0.1})["approved"]
    assert e.act(e.actions[-1]["command"]) is False
    stale = seeded().propose_weights("stale", 5 * HOUR, {"A": 0.1})
    assert not stale["approved"]
    c = deepcopy(e.actions[-1]["command"])
    c["targets"]["B"] = "99"
    with pytest.raises(ValueError, match="conflicting"):
        e.act(c)
    assert e.account.halted
    assert ResearchEngine.restore(e.checkpoint()).account.halted


def test_late_unknown_and_checkpoint_tampering():
    for command in [
        {"id": "bad", "kind": "unknown", "known_ms": 2 * HOUR},
        {"id": "bad", "kind": "expiry", "known_ms": 0},
    ]:
        e = seeded()
        with pytest.raises(ValueError):
            e.act(command)
        assert e.account.halted
    e = seeded()
    check = e.checkpoint()
    check["actions"][0]["command"]["prices"]["A"] = "110"
    with pytest.raises(ValueError):
        ResearchEngine.restore(check)


def test_early_expired_and_price_drift_fill():
    e = seeded()
    r = e.propose_weights("p", 2 * HOUR, {"A": 0.1})
    oid = r["orders"][0]
    p = {
        "id": "early",
        "kind": "print",
        "known_ms": 2 * HOUR + 1,
        "order_id": oid,
        "price": "100",
        "available_quantity": "100",
    }
    assert not e.act(p)["fill"]
    p.update(id="drift", known_ms=3 * HOUR, price="10000")
    assert not e.act(p)["fill"]
    p.update(id="expired", known_ms=4 * HOUR, price="100")
    assert not e.act(p)["fill"]
    e.act({"id": "expiry", "kind": "expiry", "known_ms": 4 * HOUR})
    assert not e.pending and e.account.positions["A"]["q"] == 0


def test_funding_mode_ties_and_atomic_rollback():
    e, _, _ = synthetic_replay(5)
    account = ResearchAccount.restore(e.account.checkpoint())
    before = account.state()
    event = deepcopy(account.journal[-1]["event"])
    event.update(id="late", known_ms=0)
    with pytest.raises(ValueError):
        account.apply(event)
    after = account.state()
    assert after["cash"] == before["cash"] and after["positions"] == before["positions"]
    assert after["halted"]
    event = {
        "id": "badfund",
        "schema": "native_trade_proxy",
        "kind": "proxy_settlement",
        "known_ms": 10 * HOUR,
        "effective_ms": 9 * HOUR,
        "symbol": "SYNTHETIC00",
        "reference": "100",
        "rate": ".1",
        "source_hash": "a" * 64,
        "source_event_id": "badfund",
        "basis": "native_trade_close_proxy",
        "reference_boundary_ms": 9 * HOUR - DELAY,
    }
    a = ResearchAccount.restore(e.account.checkpoint())
    with pytest.raises(ValueError, match="future/tied"):
        a.apply(event)
    a = ResearchAccount.restore(e.account.checkpoint())
    event["kind"] = "verified_settlement"
    with pytest.raises(ValueError, match="mixed"):
        a.apply(event)


def test_fill_concentration_rechecked_at_later_price():
    e = seeded()
    result = e.propose_weights("p", 2 * HOUR, {"A": 0.1})
    fill = e.act(
        {
            "id": "newprice",
            "kind": "print",
            "known_ms": 3 * HOUR,
            "order_id": result["orders"][0],
            "price": "300",
            "available_quantity": "100",
        }
    )
    assert fill == {"fill": False, "reason": "fill_drift_concentration"}
    assert e.account.positions["A"]["q"] == 0
