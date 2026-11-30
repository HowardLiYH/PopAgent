from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D
import numpy as np
import pytest
from trading_agents.v2.contracts import (
    InstrumentKey,
    InstrumentMetadata,
    MarketEvent,
    EventClock,
    PerpContext,
    Trade,
    FundingEvent,
    PortfolioTarget,
)
from trading_agents.v2.joint import JointPaperEngine
from trading_agents.v2.portfolio import covariance, optimize, PortfolioLimits
from trading_agents.v2.provenance import digest


ASSETS = tuple(
    InstrumentKey(
        venue="synthetic",
        market="linear_perpetual",
        instrument_id=s + "USDT",
        underlying=s,
        quote_currency="USDT",
        settlement_currency="USDT",
    )
    for s in ("BTC", "ETH", "SOL")
)
META = tuple(
    InstrumentMetadata(
        instrument=i,
        version="engineering-1",
        effective_ms=0,
        available_ms=0,
        tick_size="0.01",
        quantity_step=step,
        min_quantity=step,
        min_notional="0",
        max_leverage=1,
        maintenance_fraction=0.005,
        provenance="synthetic joint fixture",
    )
    for i, step in zip(ASSETS, ("0.01", "0.1", "1"))
)
PRICES = ("100", "20", "5")


def event(i, payload, now, name, event_ms=None):
    return MarketEvent(
        event_id=name,
        instrument=i,
        metadata_version="engineering-1",
        source="synthetic",
        clock=EventClock(
            event_ms=now if event_ms is None else event_ms,
            available_ms=now,
            received_ms=now,
            availability_basis="observed",
        ),
        payload=payload,
    )


def prepared(**kwargs):
    engine = JointPaperEngine(
        META, initial="1000", fee_rate="0.001", slippage="0", **kwargs
    )
    for i, p in zip(ASSETS, PRICES):
        engine.ingest(event(i, PerpContext(mark_price=p), 1, "mark-" + i.underlying))
    return engine


def targets(engine, quantities=("2", "-5", "10"), now=2, prefix="batch"):
    account = engine.snapshot()["account"]
    return tuple(
        PortfolioTarget(
            decision_id=prefix + "-" + i.underlying,
            asof_ms=now,
            instrument=i,
            target_quantity_base=D(q),
            target_notional_usd=D(q) * engine.ledger.marks[i],
            target_weight=float(D(q) * engine.ledger.marks[i] / account.equity),
            leverage_setting=1,
            margin_mode="cross",
            forecast_ids=("synthetic-forecast",),
            risk_snapshot_id=account.snapshot_id,
        )
        for i, q in zip(ASSETS, quantities)
    )


def trade(i, price, now=4, quantity="1000", name=None):
    return event(
        i,
        Trade(trade_id="print", side="BUY", price=price, quantity_base=quantity),
        now,
        name or "trade-" + i.underlying + str(now),
    )


def test_joint_hand_accounting_single_collateral_and_exact_funding():
    e = prepared()
    t = targets(e)
    result = e.admit(t, e.snapshot()["version"], 100)
    assert len(result["intents"]) == 3 and D(result["reserved_gross"]) == D("350")
    assert len({r.account_snapshot_id for r in result["risk"]}) == 1
    for i, p in zip(ASSETS, PRICES):
        assert len(e.ingest(trade(i, p))) == 1
    assert not e.snapshot()["pending"]
    assert e.snapshot()["account"].equity == D("999.65")
    for i, p in zip(ASSETS, ("110", "18", "4")):
        e.ingest(event(i, PerpContext(mark_price=p), 5, "new-" + i.underlying))
    assert e.ledger.reconcile() == D("1019.65")
    for i, p in zip(ASSETS, PRICES):
        e.ingest(
            event(
                i,
                FundingEvent(
                    settlement_id="settlement",
                    rate="0.01",
                    reference_price=p,
                    reference_kind="synthetic",
                    interval_seconds=28800,
                ),
                6,
                "fund-" + i.underlying,
            )
        )
    assert e.ledger.funding == D("-1.5") and e.ledger.reconcile() == D("1018.15")
    assert sum(o.ledger is e.ledger for o in e.oms.values()) == 3


def test_joint_reserve_retries_conflicts_and_concurrency():
    e = prepared()
    version = e.snapshot()["version"]
    t = targets(e)
    result = e.admit(t, version, 100)
    assert digest(e.admit(t, version, 100)) == digest(result)
    with pytest.raises(ValueError, match="conflicting"):
        e.admit(targets(e, ("1", "-5", "10")), version, 100)
    with pytest.raises(PermissionError):
        e.admit(targets(e, prefix="new"), e.snapshot()["version"], 100)
    e = prepared()
    version = e.snapshot()["version"]

    def submit(prefix):
        try:
            return e.admit(targets(e, prefix=prefix), version, 100)["batch_id"]
        except PermissionError:
            return None

    with ThreadPoolExecutor(2) as pool:
        result = list(pool.map(submit, ("a", "b")))
    assert sum(x is not None for x in result) == 1
    assert sum(len(o.orders) for o in e.oms.values()) == 3


def test_joint_caps_unsupported_currency_margin_and_allocation():
    e = prepared()
    before = digest(e.checkpoint())
    for quantities in (("2.9", "14.5", "58"), ("2", "10", "40")):
        with pytest.raises(PermissionError):
            e.admit(targets(e, quantities), e.snapshot()["version"], 100)
    assert digest(e.checkpoint()) == before
    for change in (
        {"margin_mode": "isolated"},
        {"leverage_setting": 2},
        {"target_weight": 0.8},
    ):
        ts = list(targets(e))
        ts[0] = PortfolioTarget.model_validate(ts[0].model_dump() | change)
        with pytest.raises(PermissionError):
            e.admit(ts, e.snapshot()["version"], 100)
    altered = list(META)
    instrument = InstrumentKey.model_validate(
        ASSETS[0].model_dump() | {"quote_currency": "USD"}
    )
    altered[0] = InstrumentMetadata.model_validate(
        META[0].model_dump() | {"instrument": instrument}
    )
    with pytest.raises(ValueError, match="currency"):
        JointPaperEngine(altered)


def test_atomic_rollback_when_one_oms_rejects(monkeypatch):
    e = prepared()
    before = digest(e.checkpoint())
    last = sorted(e.oms, key=digest)[-1]

    def fail(*args):
        raise ValueError("injected final leg failure")

    monkeypatch.setattr(e.oms[last], "submit", fail)
    with pytest.raises(ValueError, match="injected"):
        e.admit(targets(e), e.snapshot()["version"], 100)
    assert digest(e.checkpoint()) == before


def test_future_trade_partial_expiry_rounding_and_adverse_recheck():
    e = prepared()
    e.admit(targets(e, ("2.009", "-5.09", "10.9")), e.snapshot()["version"], 10)
    assert not e.ingest(trade(ASSETS[0], "100", now=2))
    fills = e.ingest(trade(ASSETS[0], "100", now=4, quantity="50"))
    assert fills[0].quantity_base == D("0.50")
    assert e.oms[ASSETS[0]].status[fills[0].intent_id] == "partial_cancelled"
    e.ingest(event(ASSETS[0], PerpContext(mark_price="100"), 10, "expiry-clock"))
    assert not e.snapshot()["pending"]
    assert sum(len(o.fills) for o in e.oms.values()) == 1
    e = prepared()
    e.admit(targets(e), e.snapshot()["version"], 100)
    assert not e.ingest(trade(ASSETS[0], "500"))
    assert not e.snapshot()["pending"] and e.ledger.reconcile() == 1000


def test_stale_original_event_time_unknown_and_reconcile():
    e = prepared(max_age_ms=8)
    for i, p in zip(ASSETS, PRICES):
        e.ingest(
            event(
                i, PerpContext(mark_price=p), 10, "delayed-" + i.underlying, event_ms=1
            )
        )
    with pytest.raises(PermissionError, match="stale"):
        e.admit(targets(e, now=11), e.snapshot()["version"], 100)
    e = prepared()
    e.set_unknown()
    with pytest.raises(PermissionError, match="unknown"):
        e.admit(targets(e), e.snapshot()["version"], 100)
    with pytest.raises(ValueError):
        e.reconcile_local("bad")
    e.reconcile_local(digest(e.ledger.checkpoint()))
    assert not e.snapshot()["unknown"]


def test_joint_checkpoint_resume_idempotence_and_conflicting_event():
    e = prepared()
    t = targets(e)
    version = e.snapshot()["version"]
    e.admit(t, version, 100)
    checkpoint = e.checkpoint()
    restored = JointPaperEngine.restore(checkpoint)
    assert digest(restored.checkpoint()) == digest(checkpoint)
    assert digest(restored.admit(t, version, 100)) == digest(e.admit(t, version, 100))
    for i, p in zip(ASSETS, PRICES):
        observation = trade(i, p)
        assert digest(e.ingest(observation)) == digest(restored.ingest(observation))
        before = digest(e.checkpoint())
        assert not e.ingest(observation)
        assert digest(e.checkpoint()) == before
    assert digest(e.checkpoint()) == digest(restored.checkpoint())
    with pytest.raises(ValueError, match="conflicting"):
        e.ingest(trade(ASSETS[0], "101"))
    # Caller changes to a returned checkpoint cannot mutate the authority.
    checkpoint["state"]["batches"].clear()
    assert len(e.batches) == 1


def test_joint_reversal_and_no_shared_collateral_multiplication():
    e = prepared()
    e.admit(targets(e), e.snapshot()["version"], 100)
    for i, p in zip(ASSETS, PRICES):
        e.ingest(trade(i, p))
    ts = targets(e, ("-1", "2", "0"), now=5, prefix="reversal")
    e.admit(ts, e.snapshot()["version"], 100)
    for i, p in zip(ASSETS, PRICES):
        e.ingest(trade(i, p, now=6, quantity="10000"))
    assert [e.ledger.positions[i]["quantity"] for i in ASSETS] == [
        D("-1"),
        D("2"),
        D("0"),
    ]
    assert e.ledger.initial == 1000 and e.ledger.reconcile() < 1000


def test_supplied_margin_rules_and_joint_cost_shock_reference():
    e = prepared()
    e.admit(targets(e), e.snapshot()["version"], 100)
    for i, p in zip(ASSETS, PRICES):
        e.ingest(trade(i, p))
    state = e.stress()
    assert D(state["initial_margin_1x"]) == 350
    assert D(state["maintenance_margin"]) == D("1.75")
    shocked = e.stress(
        {ASSETS[0]: "-0.2", ASSETS[1]: "0.3", ASSETS[2]: "-0.4"},
        fee_cost="2",
        funding_cost="1",
    )
    assert D(shocked["equity"]) == D("906.65")
    assert D(shocked["initial_margin_1x"]) == 320
    assert e.stress({ASSETS[1]: "10"})["maintenance_breach"]
    with pytest.raises(ValueError):
        e.stress({ASSETS[0]: "-1"})


def test_covariance_psd_past_only_missing_and_correlated_stress():
    rng = np.random.default_rng(1)
    data = rng.normal(0, 0.01, (80, 3))
    data[:, 1] = data[:, 0]
    times = np.arange(80, dtype=np.int64)
    a, count = covariance(data, times, 40)
    assert count == 40 and np.linalg.eigvalsh(a).min() > 0
    changed = data.copy()
    changed[40:] = 1e6
    b, _ = covariance(changed, times, 40)
    np.testing.assert_array_equal(a, b)
    changed[:20, 1] = np.nan
    with pytest.raises(ValueError, match="insufficient"):
        covariance(changed, times, 40)
    assert a[0, 1] > 0


def test_grid_optimizer_cost_funding_constraints_and_fallback():
    cov = np.eye(3) * 0.0001
    w, report = optimize(
        [0.01, -0.01, 0.005],
        cov,
        [0, 0, 0],
        funding=[0.02, 0, 0],
        scenarios=[[-0.3, -0.4, -0.5], [0.3, 0.4, 0.5]],
    )
    assert w[0] <= 0 and w[1] <= 0 and not report["fallback"]
    limits = PortfolioLimits()
    assert abs(w).sum() <= limits.gross and abs(w.sum()) <= limits.net
    unchanged, _ = optimize([0, 0, 0], cov, [0, 0, 0], cost=0.01)
    np.testing.assert_array_equal(unchanged, [0, 0, 0])
    for invalid in (np.full((3, 3), np.nan), -np.eye(3)):
        safe, status = optimize([1, 1, 1], invalid, [0.1, -0.1, 0.1])
        assert status["fallback"] and abs(safe).sum() == 0
    small, _ = optimize([1, 1, 1], cov, [0, 0, 0], liquidity=[0.01, 0.01, 0.01])
    np.testing.assert_array_equal(small, [0, 0, 0])


def test_joint_correlation_changes_allocation_and_duplicate_times_rejected():
    mean = [0.001, 0.001, 0.001]
    independent, _ = optimize(mean, np.eye(3) * 0.0001, [0, 0, 0])
    correlated, _ = optimize(
        mean, np.full((3, 3), 0.000099) + np.eye(3) * 0.000001, [0, 0, 0]
    )
    assert np.abs(correlated).sum() < np.abs(independent).sum()
    with pytest.raises(ValueError, match="unique"):
        covariance(np.ones((40, 3)), np.zeros(40, dtype=int), 1)


def test_common_risk_cap_matches_independent_reference_and_never_scales_up():
    from trading_agents.v2.utility import cap_predicted_risk

    w = np.array([0.25, 0.25, -0.25])
    cov = np.eye(3) * 0.04
    actual, report = cap_predicted_risk(w, cov)
    reference = 0.005 / np.sqrt(sum(0.04 * v * v for v in w))
    np.testing.assert_allclose(actual, w * reference, atol=1e-15, rtol=0)
    assert report["predicted_sd_after"] == pytest.approx(0.005)
    small = np.array([0.01, -0.01, 0])
    same, _ = cap_predicted_risk(small, cov)
    np.testing.assert_array_equal(same, small)
    zero, _ = cap_predicted_risk(np.zeros(3), cov)
    np.testing.assert_array_equal(zero, np.zeros(3))


def test_common_risk_cap_rejects_invalid_covariance_and_bounds_exposures():
    from trading_agents.v2.utility import cap_predicted_risk

    for cov in (-np.eye(3), np.full((3, 3), np.nan), np.eye(2)):
        with pytest.raises(ValueError):
            cap_predicted_risk([0.1, 0.1, 0.1], cov)
    w, report = cap_predicted_risk([1, -0.5, 0.25], np.eye(3) * 1e-6)
    assert abs(w).sum() <= 0.375 + 1e-15 and abs(w).max() <= 0.25
    assert report["scale_down"] <= 1 and not report["actual_risk_equalized"]


def test_shared_checkpoint_compaction_restores_exact_state_after_json():
    import json
    from trading_agents.v2.utility import pack_checkpoint, unpack_checkpoint
    from trading_agents.v2.provenance import canonical

    e = prepared()
    e.admit(targets(e), e.snapshot()["version"], 100)
    e.ingest(trade(ASSETS[0], "100"))
    checkpoint = e.checkpoint()
    packed = json.loads(canonical(pack_checkpoint(checkpoint)))
    expanded = unpack_checkpoint(packed)
    restored = JointPaperEngine.restore(expanded)
    assert digest(checkpoint) == digest(expanded) == digest(restored.checkpoint())
    assert all(
        "shared_ledger_sha256" in o["state"]["ledger"]
        for o in packed["joint_checkpoint"]["state"]["oms"]
    )


def test_shared_checkpoint_compaction_rejects_mutated_ledger():
    from trading_agents.v2.utility import pack_checkpoint, unpack_checkpoint

    packed = pack_checkpoint(prepared().checkpoint())
    packed["shared_ledger"]["journal"][0]["hash"] = "0" * 64
    with pytest.raises(ValueError, match="reference"):
        unpack_checkpoint(packed)


def test_long_utility_paired_blocks_recover_constant_difference():
    from tools.v2.run_long_utility import comparisons, PERIODS, PROFILES, POLICIES

    rows, returns = {}, {}
    for period, _, _ in PERIODS:
        for profile, _, _ in PROFILES:
            for policy in POLICIES:
                key = (period, profile, policy)
                rows[key] = {
                    "turnover_initial_equity_units": 1.0,
                    "replay_cpu_seconds": 1.0,
                    "max_drawdown": 0.01,
                }
                returns[key] = np.linspace(-0.001, 0.001, 60) + (
                    0.0001 if policy == "hierarchical" else 0
                )
    result = comparisons(rows, returns)
    primary = [
        r
        for r in result
        if r["method"] == "hierarchical" and r["baseline"] == "fixed_share"
    ]
    assert len(primary) == 6
    for row in primary:
        assert row["mean_net_return_difference"] == pytest.approx(0.0001)
        np.testing.assert_allclose(
            row["paired_95_percent_interval"], [0.0001, 0.0001], atol=1e-18, rtol=0
        )
        assert row["all_criteria_pass"] and not row["confirmatory"]
