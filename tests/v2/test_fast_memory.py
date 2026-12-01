"""Exact equivalence across missing experts, activation masks and delayed feedback."""

import numpy as np
import pytest
from trading_agents.v2.competence import MemoryAggregator, CompetenceMemory
from trading_agents.v2.fast_memory import FastMemoryAggregator, FastCompetenceMemory
from trading_agents.v2.continual_study import REGISTRY
from trading_agents.v2.synthetic import (
    FAMILIES,
    INSTRUMENT,
    HOUR,
    generate,
    forecasts_at,
    outcome_at,
)
from trading_agents.v2.provenance import digest


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("use_memory", (True, False))
def test_fast_memory_preserves_exact_predictions_feedback_and_evidence(
    family, use_memory
):
    stream = generate(6000, family)
    gates = [
        cls(REGISTRY, INSTRUMENT, use_memory=use_memory)
        for cls in (MemoryAggregator, FastMemoryAggregator)
    ]
    for t in range(512):
        now = t * HOUR + 2
        if t >= 4:
            losses = [
                g.update(str(t - 4), outcome_at(stream, t - 4), now) for g in gates
            ]
            assert np.array_equal(*losses)
        forecasts = forecasts_at(stream, t)
        mask = np.array([f is not None for f in forecasts]) & (
            (np.arange(6) + t) % 3 != 0
        )
        results = [
            g.predict(str(t), forecasts, stream.contexts[t], now, active_mask=mask)
            for g in gates
        ]
        assert results[0][0] == results[1][0]
        assert np.array_equal(results[0][1], results[1][1])
    for t in range(512, 516):
        losses = [
            g.update(str(t - 4), outcome_at(stream, t - 4), t * HOUR + 2) for g in gates
        ]
        assert np.array_equal(*losses)
    assert np.array_equal(gates[0].log_weights, gates[1].log_weights)
    assert gates[0].scored == gates[1].scored
    assert not gates[0].pending and not gates[1].pending
    assert digest(gates[0].memory.evidence) == digest(gates[1].memory.evidence)
    assert digest(gates[0].memory.snapshot()) == digest(gates[1].memory.snapshot())


@pytest.mark.parametrize("cls", (CompetenceMemory, FastCompetenceMemory))
def test_fast_and_reference_reject_invalid_evidence_without_changes(cls):
    stream = generate(6000, "abrupt")
    forecasts, outcome = forecasts_at(stream, 0), outcome_at(stream, 0)
    context = stream.contexts[0]
    memory = cls(REGISTRY, INSTRUMENT)
    losses = np.clip((stream.predictions[0] - outcome.value) / 0.02, -1, 1) ** 2
    before = digest(memory.snapshot())
    for invalid in (
        np.full(6, np.nan),
        np.full(6, np.inf),
        np.zeros((6, 1)),
        np.full(6, -1),
        np.full(6, 2),
        np.minimum(losses + 0.01, 1),
    ):
        with pytest.raises(ValueError):
            memory.observe(forecasts, context, invalid, outcome, 4 * HOUR + 2)
        assert digest(memory.snapshot()) == before
    with pytest.raises(ValueError, match="not mature"):
        memory.observe(forecasts, context, losses, outcome, outcome.available_ms)
    assert digest(memory.snapshot()) == before
    memory.observe(forecasts, context, losses, outcome, 4 * HOUR + 2)
    after = digest(memory.snapshot())
    with pytest.raises(ValueError, match="duplicate"):
        memory.observe(forecasts, context, losses, outcome, 4 * HOUR + 3)
    assert digest(memory.snapshot()) == after


def test_context_perturbations_preserve_experts_outcomes_and_causal_prefix():
    from tools.v2.run_memory_resource import transform

    original = generate(6000, "abrupt")
    initial = original.contexts.copy()
    for condition in ("clean", "noisy", "irrelevant", "remapped"):
        changed = transform(original, condition, 6000)
        assert np.array_equal(changed.predictions, original.predictions)
        assert np.array_equal(changed.outcomes, original.outcomes)
        assert np.array_equal(changed.mask, original.mask)
        assert np.array_equal(changed.contexts[:, 0], original.contexts[:, 0])
        assert np.array_equal(
            changed.contexts, transform(original, condition, 6000).contexts
        )
        if condition == "remapped":
            assert np.array_equal(changed.contexts[:256], initial[:256])
            assert np.array_equal(changed.contexts[256:, 1:], -initial[256:, 1:])
    assert np.array_equal(initial, original.contexts)


def test_resource_decision_requires_each_protected_context_and_known_ratio():
    from tools.v2.run_memory_resource import (
        analyze,
        CONDITIONS,
        METHODS,
        SEEDS,
        ratio_interval,
    )

    result = ratio_interval(
        np.arange(1, 13) * 0.5, np.arange(1, 13), np.random.default_rng(1)
    )
    assert result["ratio"] == 0.5
    assert result["paired_95_percent_interval"] == [0.5, 0.5]
    rows = []
    for family in FAMILIES:
        for seed in SEEDS:
            for condition in CONDITIONS:
                methods = {
                    m: {
                        "metrics": {"mse": 1.0, "recurrence_mse": 1.0},
                        "median_cpu_seconds": 1.0,
                    }
                    for m in METHODS
                }
                methods["memory"]["median_cpu_seconds"] = 2.0
                methods["fast_memory"]["metrics"]["recurrence_mse"] = (
                    0.98 if condition == "clean" and family != "stationary" else 1.0
                )
                rows.append(
                    {
                        "family": family,
                        "seed": seed,
                        "condition": condition,
                        "methods": methods,
                    }
                )
    assert analyze(rows)["decision"]["worth_separately_frozen_real_data_test"]
    for row in rows:
        if row["condition"] == "remapped":
            row["methods"]["fast_memory"]["metrics"]["mse"] = 1.2
    assert not analyze(rows)["decision"]["worth_separately_frozen_real_data_test"]
