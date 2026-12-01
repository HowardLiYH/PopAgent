from dataclasses import replace
import json

import numpy as np
import pytest

from trading_agents.v2.full_pipeline.capabilities import default_registry, Registry
from trading_agents.v2.full_pipeline.adapters import (
    variance_packet,
    ewma_feature_packet,
)
from trading_agents.v2.full_pipeline.runtime import Pipeline
from trading_agents.v2.full_pipeline.durable import AtomicStore, BoundedQueue
from trading_agents.v2.provenance import canonical

H = 3600000


def event(identifier, kind, t, payload=None, namespace="fixture"):
    return dict(
        id=identifier, kind=kind, known_ms=t, namespace=namespace, payload=payload or {}
    )


def prepared(n=1):
    symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT"][:n]
    p = Pipeline(symbols, policy="fixed_reference", fixture=True)
    p.apply(
        event(
            "valuation",
            "valuation",
            H + 300000,
            dict(
                schema="native_trade_proxy",
                boundary_ms=H,
                prices={s: "100" for s in symbols},
            ),
        )
    )
    for s in symbols:
        body = variance_packet(
            p.registry,
            s,
            2 * H,
            0.01,
            source_hash="a" * 64,
            feature_hash="b" * 64,
            feature_end=H,
            available_ms=2 * H - 1000,
        )
        assert p.apply(event("forecast-" + s, "forecast", 2 * H - 1, body))["accepted"]
    return p


def decision(n=1):
    return dict(
        correlation=np.eye(n).tolist(),
        correlation_available_ms=H,
        correlation_maturity_ms=H,
        correlation_source_hash="c" * 64,
    )


def test_registry_rejects_failed_enablement_and_incompatible_units_and_model():
    r = default_registry()
    with pytest.raises(ValueError, match="unsupported"):
        replace(r.entries["options_unavailable"], enabled_for_research=True)
    p = prepared()
    original = p.events[-1]["event"]["payload"]
    for field, value in [("units", "probability"), ("registry_hash", "0" * 64)]:
        payload = {**original, field: value}
        assert not p.apply(event(field, "forecast", 2 * H - 1, payload))["accepted"]
    payload = {**original, "forecast": {**original["forecast"], "model": "wrong"}}
    assert not p.apply(event("wrong-model", "forecast", 2 * H - 1, payload))["accepted"]
    assert (
        Registry.restore(json.loads(canonical(r.state()))).fingerprint == r.fingerprint
    )


def test_missing_domains_cash_default_and_no_automatic_flatten():
    p = Pipeline(["BTCUSDT"])
    r = p.apply(event("cash", "decision", 2 * H))
    assert not r["approved"] and not p.engine.orders
    assert all(not x["eligible_forecasts"] for x in p.masks(2 * H).values())
    p = prepared()
    p.apply(event("decision", "decision", 2 * H, decision()))
    oid = next(iter(p.engine.pending))
    remaining = p.engine.pending[oid]["remaining"]
    p.apply(
        event(
            "fill",
            "print",
            3 * H,
            dict(order_id=oid, price="100", available_quantity=str(abs(remaining) / 2)),
        )
    )
    positions = canonical(p.engine.account.positions)
    pending = canonical(p.engine.pending)
    p.apply(
        event("rollback", "rollback", 3 * H, dict(disable_capabilities=["price_ewma"]))
    )
    assert not p.apply(event("absent", "decision", 3 * H + 1, decision()))["approved"]
    assert (
        canonical(p.engine.account.positions) == positions
        and canonical(p.engine.pending) == pending
    )


def test_joint_three_asset_risk_invalid_covariance_and_stale_account():
    p = prepared(3)
    before = canonical(p.engine.checkpoint())
    bad = decision(3)
    bad["correlation"][0][1] = float("nan")
    with pytest.raises(ValueError):
        p.apply(event("nan", "decision", 2 * H, bad))
    assert canonical(p.engine.checkpoint()) == before
    bad = decision(3)
    bad["correlation"][0][1] = 2
    bad["correlation"][1][0] = 2
    assert not p.apply(event("badpsd", "decision", 2 * H, bad))["approved"]
    assert p.apply(event("good", "decision", 2 * H, decision(3)))["approved"]
    assert len(p.engine.pending) == 3
    assert not p.apply(event("pending", "decision", 2 * H + 1, decision(3)))["approved"]


def test_atomic_interruption_restore_stale_writer_and_tampering(tmp_path):
    p = prepared()
    store = AtomicStore(tmp_path / "state.json")
    first = event("decision", "decision", 2 * H, decision())
    p.apply(first, store)
    restored = Pipeline.from_store(store)
    before = canonical(p.checkpoint())
    with pytest.raises(InterruptedError):
        p.apply(event("expire", "expiry", 4 * H), store, interrupt=True)
    assert (
        canonical(p.checkpoint())
        == before
        == canonical(Pipeline.from_store(store).checkpoint())
    )
    p.apply(event("expiry-other", "expiry", 4 * H), store)
    with pytest.raises(ValueError, match="stale checkpoint writer"):
        restored.apply(event("stale-writer", "expiry", 4 * H), store)
    assert Pipeline.from_store(store).engine.account.reconcile() == 0
    row = json.loads(store.path.read_text())
    row["state"]["metrics"]["fills"] = 999
    store.path.write_text(json.dumps(row))
    with pytest.raises(ValueError, match="hash"):
        store.read()


def test_queue_ordering_backpressure_retry_and_idempotence():
    q = BoundedQueue(2)
    p = Pipeline(["BTCUSDT"])
    a = event("a", "decision", 1)
    b = event("b", "decision", 2)
    c = event("c", "decision", 3)
    q.put(b)
    q.put(a)
    assert not q.put(a)
    with pytest.raises(BufferError):
        q.put(c)
    with pytest.raises(RuntimeError):
        q.drain(lambda e: (_ for _ in ()).throw(RuntimeError()), 2)
    assert len(q.heap) == 2
    assert q.drain(p.apply, 2) == 2 and [r["event"]["id"] for r in p.events] == [
        "a",
        "b",
    ]
    assert not q.heap and not q.seen and p.apply(a) is False
    q.put(c)
    q.drain(p.apply, 3)
    with pytest.raises(ValueError, match="late"):
        q.put(event("old", "decision", 1))
    with pytest.raises(ValueError, match="conflicting"):
        p.apply({**a, "payload": {"extra": 1}})


def test_outcomes_strict_maturity_duplicates_and_namespace_isolation():
    p = prepared()
    f = "fixture:forecast-BTCUSDT"
    end = 2 * H + 24 * H + 300000
    body = dict(forecast_id=f, value=0.02, available_ms=end)
    with pytest.raises(ValueError, match="immature"):
        p.apply(event("outcome", "outcome", end, body))
    p.apply(event("outcome", "outcome", end + 1, body))
    assert p.apply(event("outcome", "outcome", end + 1, body)) is False
    with pytest.raises(ValueError, match="duplicate"):
        p.apply(event("other", "outcome", end + 2, body))
    p.apply(event("cash", "decision", end + 3, namespace="one"))
    p.apply(event("cash", "decision", end + 3, namespace="two"))
    assert canonical(
        Pipeline.restore(json.loads(canonical(p.checkpoint()))).checkpoint()
    ) == canonical(p.checkpoint())


def test_history_adapter_clock_gaps_and_future_mutation():
    r = default_registry()
    origin = 100 * 24 * H
    history = [
        dict(
            feature_end_ms=origin - H - (2 - i) * 24 * H,
            available_ms=origin - H - (2 - i) * 24 * H + 300000,
            value=0.01 + i * 0.001,
            source_hash="a" * 64,
        )
        for i in range(3)
    ]
    packet = ewma_feature_packet(r, "BTCUSDT", origin, history)
    assert packet["forecast"]["variance"] == pytest.approx(0.0101764)
    with pytest.raises(ValueError, match="gapped"):
        ewma_feature_packet(r, "BTCUSDT", origin, history[::2])
    history[-1]["available_ms"] = origin
    with pytest.raises(ValueError):
        ewma_feature_packet(r, "BTCUSDT", origin, history)


def test_missing_chain_delayed_disclosure_stale_and_future_feature():
    p = prepared()
    original = p.events[-1]["event"]["payload"]
    for field, value in [
        ("available_ms", 2 * H + 1),
        ("feature_end_ms", 2 * H),
        ("max_label_maturity_ms", 2 * H),
    ]:
        payload = {**original, "forecast": {**original["forecast"], field: value}}
        assert not p.apply(event(field, "forecast", 2 * H - 1, payload))["accepted"]
    assert not p.apply(
        event("late", "decision", 2 * H + 1, {**decision(), "deadline_ms": 2 * H})
    )["approved"]
    assert not p.apply(event("stale", "decision", 27 * H, decision()))["approved"]
    assert p.masks(27 * H)["options"]["enabled"] is False


def test_integrated_feature_mapping_and_all_missing_domain_ablations(tmp_path):
    from trading_agents.v2.full_pipeline.fixtures import integrated_fixture
    from trading_agents.v2.full_pipeline.capabilities import DOMAINS

    full, report = integrated_fixture(3, store_path=tmp_path / "complete.json")
    assert (
        report["independent_equity_error"] == "0E-20"
        or float(report["independent_equity_error"]) == 0
    )
    assert report["mature_outcomes"] == 8 and report["decision"]["approved"]
    for domain in DOMAINS:
        runtime, ablated = integrated_fixture(3, missing_domain=domain)
        assert float(ablated["independent_equity_error"]) == 0
        if domain == "price":
            assert not ablated["decision"]["approved"]
        else:
            assert canonical(runtime.engine.checkpoint()) == canonical(
                full.engine.checkpoint()
            )
    assert full.metrics["fills"] == 3


def test_disabled_optional_source_cannot_map_into_risk():
    p = prepared()
    body = p.events[-1]["event"]["payload"]
    body = {**body, "feature_record_id": "missing"}
    assert not p.apply(event("mapping", "forecast", 2 * H - 1, body))["accepted"]


def test_serial_workload_orders_same_time_fills_before_advancing_watermark(tmp_path):
    from trading_agents.v2.full_pipeline.benchmark import serial_workload

    p, aux, trace, r = serial_workload(
        3, 2, four_experts=True, store_path=tmp_path / "benchmark.json"
    )
    assert r["risk_forecasts"] == 6 and len(aux) == 24
    assert r["final_backlog"] == 0 and r["unaccepted_events"] == 0
    assert float(r["independent_equity_error"]) == 0
    assert len(trace) == len(p.events)


def test_minimal_btc_disables_fixture_domains_and_cash_has_no_orders():
    from trading_agents.v2.full_pipeline.fixtures import integrated_fixture

    p, r = integrated_fixture(1, policy="cash", full_domains=False)
    assert len(p.forecasts) == 1 and not p.engine.orders
    assert all(
        not c.enabled_for_research
        for c in p.registry.entries.values()
        if c.domain != "price"
    )
    with pytest.raises(ValueError, match="namespace"):
        p.apply(event("collision", "decision", 28 * H, namespace="a:b"))


def test_committed_but_unacknowledged_write_recovers_once(tmp_path, monkeypatch):
    p = Pipeline(["BTCUSDT"])
    store = AtomicStore(tmp_path / "state.json")
    first = event("first", "decision", 1)
    p.apply(first, store)
    original = store.write

    def lose_ack(*args, **kwargs):
        original(*args, **kwargs)
        raise InterruptedError("lost acknowledgement after durable commit")

    monkeypatch.setattr(store, "write", lose_ack)
    second = event("second", "decision", 2)
    with pytest.raises(InterruptedError):
        p.apply(second, store)
    assert len(p.events) == 1
    recovered = Pipeline.from_store(store)
    assert len(recovered.events) == 2 and recovered.apply(second) is False
    assert not recovered.engine.orders


def test_synthetic_variance_stress_reduces_exposure_and_rejects_bad_scale():
    from trading_agents.v2.full_pipeline.fixtures import integrated_fixture

    _, base = integrated_fixture(3)
    _, high = integrated_fixture(3, variance_scale=4)
    assert sum(abs(x) for x in high["decision"]["weights"].values()) <= sum(
        abs(x) for x in base["decision"]["weights"].values()
    )
    assert float(high["independent_equity_error"]) == 0
    for scale in (0, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="scale"):
            integrated_fixture(3, variance_scale=scale)
