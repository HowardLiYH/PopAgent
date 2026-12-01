"""Measured serial engineering workload; synthetic expert outcomes never imply skill."""

from dataclasses import asdict
import resource
import time

import numpy as np

from ..experts import REGISTRY, FittedExpert
from ..provenance import digest, canonical
from .adapters import ewma_feature_packet
from .capabilities import DAY
from .runtime import Pipeline
from .durable import AtomicStore, BoundedQueue

H = 3600000


def percentiles(values):
    if not values:
        return {"n": 0, "p50": None, "p95": None, "p99": None, "max": None}
    a = np.asarray(values)
    return dict(
        n=len(a),
        p50=float(np.quantile(a, 0.5)),
        p95=float(np.quantile(a, 0.95)),
        p99=float(np.quantile(a, 0.99)),
        max=float(a.max()),
    )


def serial_workload(n, cycles, *, four_experts=False, store_path=None, seed=20261201):
    rng = np.random.default_rng(seed)
    symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT"][:n]
    p = Pipeline(symbols, policy="fixed_reference", fixture=True)
    store = AtomicStore(store_path) if store_path else None
    queue = BoundedQueue(64)
    durations = {
        k: [] for k in ["feature", "inference", "fit", "decision", "event_commit"]
    }
    expert_rows = []
    states = []
    start = time.monotonic()
    cpu = time.process_time()
    traces = []
    # Fixed synthetic compatible4h-return training tasks; no market efficacy calculation.
    features = rng.normal(size=(n, 256, 7))
    outcomes = rng.normal(0, 0.01, size=(n, 256))
    models = {}
    daily = {
        s: (0.01 + rng.uniform(0, 0.002, size=cycles + 40)).tolist() for s in symbols
    }

    def call(kind, t, identity, payload):
        event = dict(
            namespace="capacity", id=identity, kind=kind, known_ms=t, payload=payload
        )
        before = time.perf_counter()
        queue.put(event)
        answers = []
        queue.drain(lambda e: answers.append(p.apply(e, store)), t)
        result = answers[-1]
        durations["event_commit"].append(time.perf_counter() - before)
        traces.append(event)
        if p.engine.actions:
            states.append(
                {
                    "action": p.engine.actions[-1]["command"]["id"],
                    "state": p.engine.account.state(),
                }
            )
        return result

    for cycle in range(cycles):
        cycle_started = time.perf_counter()
        origin = (60 + cycle) * DAY
        prices = {s: str(100 + i + cycle * 0.01) for i, s in enumerate(symbols)}
        call(
            "valuation",
            origin - H + 300000,
            f"valuation{cycle}",
            dict(schema="native_trade_proxy", boundary_ms=origin - H, prices=prices),
        )
        for i, s in enumerate(symbols):
            before = time.perf_counter()
            history = [
                dict(
                    value=daily[s][cycle + k],
                    feature_end_ms=origin - H - (29 - k) * DAY,
                    available_ms=origin - H - (29 - k) * DAY + 300000,
                    source_hash=digest({"seed": seed, "symbol": s, "day": cycle + k}),
                )
                for k in range(30)
            ]
            durations["feature"].append(time.perf_counter() - before)
            before = time.perf_counter()
            packet = ewma_feature_packet(p.registry, s, origin, history)
            durations["inference"].append(time.perf_counter() - before)
            if four_experts:
                if cycle % 5 == 0:
                    for spec in REGISTRY:
                        before = time.perf_counter()
                        models[(s, spec.expert_id)] = FittedExpert(spec).fit(
                            features[i], outcomes[i]
                        )
                        durations["fit"].append(time.perf_counter() - before)
                for spec in REGISTRY:
                    model = models[(s, spec.expert_id)]
                    before = time.perf_counter()
                    value = float(
                        model.predict(features[i, cycle % 256 : cycle % 256 + 1])[0]
                    )
                    durations["inference"].append(time.perf_counter() - before)
                    expert_rows.append(
                        dict(
                            symbol=s,
                            origin=origin,
                            expert=asdict(spec),
                            value=value,
                            checkpoint=digest(model.snapshot()),
                            train_maturity_ms=origin - DAY,
                            known_ms=origin - 1,
                            use="synthetic computational workload only;4h return separate from24h variance",
                        )
                    )
            call("forecast", origin - 1, f"forecast:{cycle}:{s}", packet)
        call(
            "decision",
            origin,
            f"decision:{cycle}",
            dict(
                correlation=np.eye(n).tolist(),
                correlation_available_ms=origin - H,
                correlation_maturity_ms=origin - DAY,
                correlation_source_hash="a" * 64,
                deadline_ms=origin + 60000,
            ),
        )
        durations["decision"].append(time.perf_counter() - cycle_started)
        call(
            "valuation",
            origin + 300000,
            f"reference:{cycle}",
            dict(schema="native_trade_proxy", boundary_ms=origin, prices=prices),
        )
        for fid, packet in list(p.forecasts.items()):
            if (
                fid not in p.outcomes
                and packet.forecast.origin_ms + DAY + 300000 < origin + 300001
            ):
                call(
                    "outcome",
                    origin + 300001,
                    f"outcome:{fid}",
                    dict(forecast_id=fid, value=0.011, available_ms=origin + 300000),
                )
        for oid, order in sorted(p.engine.pending.items()):
            call(
                "print",
                origin + H,
                f"fill:{cycle}:{oid}",
                dict(
                    order_id=oid,
                    price=prices[order["symbol"]],
                    available_quantity=str(abs(order["remaining"])),
                ),
            )
        call(
            "proxy_settlement",
            origin + H + 301000,
            f"funding:{cycle}",
            dict(
                schema="native_trade_proxy",
                effective_ms=origin + H + 1000,
                symbol=symbols[0],
                rate=".0001",
                reference=prices[symbols[0]],
                basis="native_trade_close_proxy",
                reference_boundary_ms=origin,
                source_hash="b" * 64,
                source_event_id=f"funding{cycle}",
                classification="UNKNOWN",
            ),
        )
        call("expiry", origin + 2 * H, f"expiry:{cycle}", {})
    elapsed = time.monotonic() - start
    from ..cross_asset.xpr.fixtures import independent_equity_states

    error = independent_equity_states(p.engine, states)
    restore_start = time.perf_counter()
    restored = Pipeline.restore(p.checkpoint())
    restore_seconds = time.perf_counter() - restore_start
    assert canonical(restored.checkpoint()) == canonical(p.checkpoint())
    result = dict(
        assets=n,
        cycles=cycles,
        expert_implementations=5 if four_experts else 1,
        trained_instances=4 * n if four_experts else 0,
        state_instances=n,
        forecast_jobs=len(expert_rows) + len(p.forecasts),
        risk_forecasts=len(p.forecasts),
        auxiliary_return_forecasts=len(expert_rows),
        refits=len(durations["fit"]),
        horizons_hours=[4, 24] if four_experts else [24],
        source="fixed synthetic price/context/funding trace; no real ingestion-rate or efficacy claim",
        seconds=elapsed,
        cpu_seconds=time.process_time() - cpu,
        peak_rss_platform_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        events=len(p.events),
        events_per_second=len(p.events) / elapsed,
        latency_seconds={k: percentiles(v) for k, v in durations.items()},
        independent_equity_error=error,
        restore_seconds=restore_seconds,
        committed_event_loss=0,
        metrics=p.metrics,
        checkpoint_bytes=len(canonical(p.checkpoint()).encode()),
        trace_hash=digest(traces),
        checkpoint_hash=digest(p.checkpoint()),
        output_hash=digest(expert_rows),
        worker_count=1,
        queue_high_water=queue.high_water,
        final_backlog=len(queue.heap),
        unaccepted_events=queue.rejected,
        checkpoint_write_bytes=store.bytes_written if store else 0,
        parallel_equivalence="not exercised; no worker implementation justified by serial profile",
        active_transport=False,
        external_usd=0,
    )
    return p, expert_rows, traces, result
