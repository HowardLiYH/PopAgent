"""Explicit opt-in adapter to the unchanged multi-asset risk and execution pipeline."""

from dataclasses import replace
import numpy as np

from ..full_pipeline.capabilities import Registry, default_registry, DAY
from ..full_pipeline.adapters import variance_packet
from ..full_pipeline.runtime import Pipeline
from ..cross_asset.xpr.fixtures import independent_equity_states
from ..provenance import canonical, digest
from .lifecycle import MatureFeedback, forecast_identity


def research_registry(system, *, enable=False, synthetic=False):
    default = default_registry()
    capability = replace(
        default.entries["price_ewma"],
        identifier="mr_variance",
        status="enabled_for_research" if enable else "candidate",
        source_status="synthetic_fixture" if synthetic else "eligible_research",
        model_version="mr-shared-residual-001",
        checkpoint=system.fingerprint,
        evidence=("mr-001",),
        coverage="explicit experimental native-price variance only",
        enabled_for_research=enable,
        promoted=False,
    )
    return Registry("mr-opt-in-1", [*default.entries.values(), capability])


def offline_demo(system, rows):
    """Actual trained forecasts, fixed synthetic directions, existing ledger and risk."""
    origin = int(rows.origin.iloc[0])
    if rows.origin.nunique() != 1 or rows.symbol.nunique() != len(rows):
        raise ValueError("one synchronous synthetic origin required")
    symbols = rows.symbol.tolist()
    registry = research_registry(system, enable=True, synthetic=True)
    runtime = Pipeline(
        symbols, registry=registry, policy="fixed_reference", fixture=True
    )
    feedback, states, inference = MatureFeedback(), [], {}
    hour = 3600000

    def call(kind, clock, payload=None, name=None):
        result = runtime.apply(
            dict(
                namespace="mr",
                id=name or kind + str(clock),
                kind=kind,
                known_ms=clock,
                payload=payload or {},
            )
        )
        if runtime.engine.actions:
            states.append(
                dict(
                    action=runtime.engine.actions[-1]["command"]["id"],
                    state=runtime.engine.account.state(),
                )
            )
        return result

    call(
        "valuation",
        origin - hour + 300000,
        dict(
            schema="native_trade_proxy",
            boundary_ms=origin - hour,
            prices={s: str(100 + i) for i, s in enumerate(symbols)},
        ),
    )
    for i in range(len(rows)):
        row = rows.iloc[[i]]
        s = row.symbol.iloc[0]
        result = system.infer(row, mode="top1")
        inference[s] = result
        identity = forecast_identity(s, origin, system.fingerprint)
        feature_hash = digest(
            row[["symbol", "origin", "x0", "x1", "x2"]].to_dict("records")
        )
        feedback.register(
            identity,
            origin,
            origin + DAY + 300000,
            result,
            system.fingerprint,
            feature_hash,
        )
        packet = variance_packet(
            registry,
            s,
            origin,
            result["variance"],
            source_hash="a" * 64,
            feature_hash=feature_hash,
            feature_end=origin - hour,
            available_ms=origin - 1000,
            training_cutoff=system.receipt["cutoff"],
            max_label_maturity=system.receipt["max_maturity"],
            capability="mr_variance",
            inference_seconds=result["seconds"],
        )
        accepted = call("forecast", origin - 1, packet, name=identity)
        if not accepted["accepted"]:
            raise AssertionError(accepted)
    decision = call(
        "decision",
        origin,
        dict(
            variance_capability="mr_variance",
            correlation=np.eye(len(symbols)).tolist(),
            correlation_available_ms=origin - hour,
            correlation_maturity_ms=origin - hour,
            correlation_source_hash="b" * 64,
        ),
    )
    for i, (oid, order) in enumerate(list(runtime.engine.pending.items())):
        call(
            "print",
            origin + hour,
            dict(
                order_id=oid,
                price=str(101 + i),
                available_quantity=str(abs(order["remaining"])),
            ),
            name="fill" + str(i),
        )
    call(
        "valuation",
        origin + hour + 300000,
        dict(
            schema="native_trade_proxy",
            boundary_ms=origin + hour,
            prices={s: str(102 + i) for i, s in enumerate(symbols)},
        ),
    )
    call("expiry", origin + 2 * hour)
    for key, packet in list(runtime.forecasts.items()):
        identity = key.split(":", 1)[1]
        value = float(
            rows.loc[rows.symbol.eq(packet.forecast.instrument_id), "target"].iloc[0]
        )
        call(
            "outcome",
            origin + 2 * DAY,
            dict(forecast_id=key, value=value, available_ms=origin + DAY + 300000),
            name="outcome" + identity,
        )
        feedback.release(identity, value, origin + 2 * DAY, origin + DAY + 300000)
    checkpoint = runtime.checkpoint()
    assert canonical(Pipeline.restore(checkpoint).checkpoint()) == canonical(checkpoint)
    return dict(
        decision=decision,
        forecasts=inference,
        mature_feedback=feedback.state(),
        pipeline_checkpoint=checkpoint,
        events=runtime.events,
        independent_cashbook_error=independent_equity_states(runtime.engine, states),
        metrics=runtime.metrics,
        default_registry_unchanged="mr_variance" not in default_registry().entries,
        enabled_only_in_fixture=True,
        source="synthetic engineering; no market PnL or directional skill claim",
    )
