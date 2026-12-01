"""Explicit synthetic six-domain integration; no real source or efficacy claims."""

from dataclasses import replace
import math

import numpy as np

from ..provenance import canonical, digest
from ..cross_asset.xpr.fixtures import independent_equity_states
from .adapters import variance_packet
from .capabilities import default_registry, Registry, DOMAINS
from .runtime import Pipeline
from .durable import AtomicStore

HOUR = 3600000
DAY = 24 * HOUR


def fixture_registry():
    base = default_registry()
    entries = list(base.entries.values())
    for domain in DOMAINS[1:]:
        entries.append(
            replace(
                base.entries[domain + "_unavailable"],
                identifier="fixture_" + domain,
                status="validated",
                source_status="synthetic_fixture",
                model_version="known_truth_variance_mapping_v1",
                checkpoint=digest({"fixture": domain, "version": 1}),
                coverage="synthetic known truth only",
                evidence=("full-integration-fixture",),
                enabled_for_research=True,
            )
        )
    return Registry("full-fixture-v1", entries)


def integrated_fixture(
    n=3,
    *,
    policy="fixed_reference",
    missing_domain=None,
    store_path=None,
    cost_multiplier=1,
    full_domains=True,
    registry=None,
    variance_scale=1.0,
):
    if not math.isfinite(variance_scale) or variance_scale <= 0:
        raise ValueError("positive finite variance scale required")
    symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT"] + [
        f"SYNTHETIC{i}" for i in range(3, 13)
    ]
    symbols = symbols[:n]
    runtime = Pipeline(
        symbols,
        registry=registry
        or (fixture_registry() if full_domains else default_registry()),
        policy=policy,
        fixture=True,
        cost_multiplier=cost_multiplier,
    )
    states = []
    store = AtomicStore(store_path) if store_path else None

    def call(kind, t, payload=None, name=None):
        e = dict(
            namespace="integration",
            id=name or f"{kind}:{t}",
            kind=kind,
            known_ms=t,
            payload=payload or {},
        )
        result = runtime.apply(e, store)
        if runtime.engine.actions:
            states.append(
                {
                    "action": runtime.engine.actions[-1]["command"]["id"],
                    "state": runtime.engine.account.state(),
                }
            )
        return result

    call(
        "valuation",
        HOUR + 300000,
        dict(
            schema="native_trade_proxy",
            boundary_ms=HOUR,
            prices={s: str(100 + i) for i, s in enumerate(symbols)},
        ),
    )
    for domain in DOMAINS[1:]:
        if (
            domain == missing_domain
            or "fixture_" + domain not in runtime.registry.entries
        ):
            continue
        cap = "fixture_" + domain
        body = dict(
            capability=cap,
            registry_hash=runtime.registry.fingerprint,
            source_hash=digest({"synthetic": domain}),
            permission="synthetic known truth",
            event_ms=HOUR,
            available_ms=HOUR + 300000,
            units="synthetic_context",
            value=0.2,
            max_age_ms=2 * HOUR,
        )
        call("feature", 2 * HOUR - 2000, body, name="feature-" + domain)
    for domain in DOMAINS[1:]:
        if (
            domain == missing_domain
            or "fixture_" + domain not in runtime.registry.entries
        ):
            continue
        feature = runtime.features["integration:feature-" + domain]
        packet = variance_packet(
            runtime.registry,
            symbols[0],
            2 * HOUR,
            0.01 + 0.001 * abs(feature["value"]),
            source_hash=feature["source_hash"],
            feature_hash=digest(feature),
            feature_end=HOUR,
            available_ms=2 * HOUR - 1000,
            capability="fixture_" + domain,
        )
        packet["feature_record_id"] = "integration:feature-" + domain
        call("forecast", 2 * HOUR - 1, packet, name="forecast-" + domain)
    for i, s in enumerate(symbols):
        if missing_domain == "price":
            continue
        packet = variance_packet(
            runtime.registry,
            s,
            2 * HOUR,
            (0.01 + i * 0.001) * variance_scale,
            source_hash="a" * 64,
            feature_hash="b" * 64,
            feature_end=HOUR,
            available_ms=2 * HOUR - 1000,
        )
        call("forecast", 2 * HOUR - 1, packet, name="forecast-" + s)
    decision = dict(
        correlation=np.eye(n).tolist(),
        correlation_available_ms=HOUR,
        correlation_maturity_ms=HOUR,
        correlation_source_hash="c" * 64,
    )
    result = call("decision", 2 * HOUR, decision)
    for i, (oid, order) in enumerate(list(runtime.engine.pending.items())):
        call(
            "print",
            3 * HOUR,
            dict(
                order_id=oid,
                price=str(101 + i),
                available_quantity=str(abs(order["remaining"]) / (2 if i == 0 else 1)),
            ),
            name="fill:" + symbols[i],
        )
    call(
        "valuation",
        3 * HOUR + 300000,
        dict(
            schema="native_trade_proxy",
            boundary_ms=3 * HOUR,
            prices={s: str(102 + i) for i, s in enumerate(symbols)},
        ),
    )
    call(
        "proxy_settlement",
        3 * HOUR + 301000,
        dict(
            schema="native_trade_proxy",
            effective_ms=3 * HOUR + 1000,
            symbol=symbols[0],
            rate=".0001",
            reference="100",
            basis="native_trade_close_proxy",
            reference_boundary_ms=HOUR,
            source_hash="d" * 64,
            source_event_id="synthetic-funding",
            classification="UNKNOWN",
        ),
    )
    call("expiry", 4 * HOUR)
    checkpoint = runtime.checkpoint()
    assert canonical(Pipeline.restore(checkpoint).checkpoint()) == canonical(checkpoint)
    if store:
        assert canonical(Pipeline.from_store(store).checkpoint()) == canonical(
            checkpoint
        )
    for key, packet in list(runtime.forecasts.items()):
        call(
            "outcome",
            27 * HOUR,
            dict(forecast_id=key, value=0.012, available_ms=26 * HOUR + 300000),
            name="outcome:" + key,
        )
    error = independent_equity_states(runtime.engine, states)
    report = dict(
        n=n,
        policy=policy,
        missing_domain=missing_domain,
        variance_scale=variance_scale,
        events=len(runtime.events),
        forecasts=len(runtime.forecasts),
        mature_outcomes=len(runtime.outcomes),
        decision=result,
        account=runtime.engine.account.state(),
        masks=runtime.masks(2 * HOUR),
        independent_equity_error=error,
        checkpoint_exact=True,
        metrics=runtime.metrics,
        source="synthetic known truth; proxy prices/fees/funding, no efficacy",
        config_hash=digest(
            {
                "registry": runtime.registry.state(),
                "policy": policy,
                "cost_multiplier": cost_multiplier,
                "variance_scale": variance_scale,
            }
        ),
    )
    return runtime, report
