import numpy as np
import pytest
from trading_agents.v2.competence import (
    CompetenceMemory,
    MemoryAggregator,
    ReversibleArchive,
)
from trading_agents.v2.synthetic import (
    INSTRUMENT,
    generate,
    forecasts_at,
    outcome_at,
    HOUR,
)
from trading_agents.v2.provenance import digest

REGISTRY = tuple(("specialist-" + str(j), "generator-v1") for j in range(6))


def test_competence_weighted_moments_effective_count_and_shrinkage():
    stream = generate(20, "stationary")
    stream.predictions[:2] = 0
    stream.outcomes[:2] = [0.0, 0.02]
    memory = CompetenceMemory(REGISTRY, INSTRUMENT, decay=0.5, prior_mass=20)
    for t, loss in enumerate((0.0, 1.0)):
        memory.observe(
            forecasts_at(stream, t),
            [1, -1, 0],
            np.full(6, loss),
            outcome_at(stream, t),
            (t + 4) * HOUR + 2,
        )
    row = memory.stats[memory.key(0, 0)]
    assert row["mass"] == 1.5 and row["squared_mass"] == 1.25
    assert row["sum"] == row["sum2"] == 1.0
    assert memory.estimate(0)[0] == pytest.approx(2 / 3)
    assert memory.estimate(3)[0] == pytest.approx(2 / 3)
    state = memory.snapshot()
    assert state["evidence_count"] == 12
    assert state["statistics"][0]["effective_count"] == pytest.approx(1.8)


def test_competence_rejects_future_duplicate_version_without_mutation():
    stream = generate(9, "abrupt")
    memory = CompetenceMemory(REGISTRY, INSTRUMENT)
    f = forecasts_at(stream, 0)
    outcome = outcome_at(stream, 0)
    losses = np.clip((stream.predictions[0] - outcome.value) / 0.02, -1, 1) ** 2
    with pytest.raises(ValueError, match="mature"):
        memory.observe(f, [1, 0, 0], np.zeros(6), outcome, outcome.available_ms)
    assert not memory.evidence
    memory.observe(f, [1, 0, 0], losses, outcome, outcome.available_ms + 1)
    before = digest(memory.snapshot())
    with pytest.raises(ValueError, match="duplicate"):
        memory.observe(f, [1, 0, 0], losses, outcome, outcome.available_ms + 2)
    bad = list(forecasts_at(stream, 1))
    bad[0] = bad[0].model_copy(update={"expert_version": "changed"})
    with pytest.raises(ValueError, match="incompatible"):
        memory.observe(bad, [1, 0, 0], np.zeros(6), outcome_at(stream, 1), 6 * HOUR)
    assert digest(memory.snapshot()) == before


def test_past_horizon_forecast_and_false_loss_are_rejected():
    stream = generate(31, "abrupt")
    f = forecasts_at(stream, 0)
    with pytest.raises(ValueError, match="horizon ended"):
        type(f[0]).model_validate(
            f[0].model_dump()
            | {"produced_ms": 4 * HOUR, "valid_until_ms": 4 * HOUR + 1}
        )
    memory = CompetenceMemory(REGISTRY, INSTRUMENT)
    with pytest.raises(ValueError, match="differs"):
        memory.observe(f, [1, 0, 0], np.zeros(6), outcome_at(stream, 0), 4 * HOUR + 2)
    assert not memory.evidence and not memory.stats


def test_shadow_expert_scored_but_never_used_for_prediction():
    stream = generate(1, "abrupt")
    gate = MemoryAggregator(REGISTRY, INSTRUMENT)
    f = list(forecasts_at(stream, 0))
    f[4:] = [None, None]
    mean, w = gate.predict(
        "zero",
        tuple(f),
        stream.contexts[0],
        2,
        np.array([1, 1, 1, 0, 0, 0], dtype=bool),
    )
    assert w[3:].sum() == 0 and mean == pytest.approx(w[:3] @ stream.predictions[0, :3])
    gate.update("zero", outcome_at(stream, 0), 4 * HOUR + 2)
    assert len(gate.memory.evidence) == 4
    assert gate.memory.evidence[-1]["expert_id"] == "specialist-3"
    assert gate.memory.key(4, None) not in gate.memory.stats
    with pytest.raises(ValueError):
        gate.update("zero", outcome_at(stream, 0), 4 * HOUR + 3)


def test_archive_budget_and_reversible_snapshot_identity():
    snapshots = [
        {"expert_id": str(j), "coefficients": [j, 0], "version": "v1"} for j in range(6)
    ]
    archive = ReversibleArchive(snapshots, "memory_archive", 4)
    first = archive.restore_expert(0)
    for t in range(128, 140):
        active, computed = archive.select(
            t, np.ones(6, dtype=bool), np.arange(6), np.array([4, 3, 2, 1, 0, 5])
        )
        assert active.sum() == 3 and computed.sum() == 4 and np.all(~active | computed)
    assert digest(first) == digest(archive.restore_expert(0))
    first["coefficients"][0] = 999
    assert archive.restore_expert(0)["coefficients"][0] == 0
    assert archive.active_jobs == 36 and archive.shadow_jobs == 12
    assert any(t["action"] == "dormant" for t in archive.transitions)


def test_archive_random_control_determinism_missing_and_cold_start():
    snapshots = [{"expert": j} for j in range(6)]
    a = ReversibleArchive(snapshots, "random", 10)
    b = ReversibleArchive(snapshots, "random", 10)
    for t in range(128, 140):
        ma = a.select(t, [1, 0, 1, 1, 1, 1], np.zeros(6), np.zeros(6))
        mb = b.select(t, [1, 0, 1, 1, 1, 1], np.zeros(6), np.zeros(6))
        for x, y in zip(ma, mb):
            np.testing.assert_array_equal(x, y)
        assert not ma[1][1]
    stream = generate(3, "abrupt")
    gate = MemoryAggregator(REGISTRY, INSTRUMENT)
    mean, weights = gate.predict("missing", (None,) * 6, stream.contexts[0], 2)
    assert mean == 0 and weights.sum() == 0
