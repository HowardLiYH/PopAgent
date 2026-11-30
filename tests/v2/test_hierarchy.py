import numpy as np
import pytest
from trading_agents.v2.hierarchy import HierarchicalAggregator, SlowContextual
from trading_agents.v2.synthetic import generate, forecasts_at, outcome_at, HOUR
from trading_agents.v2.structural_study import gates, relative_interval


def test_hierarchy_equivalence_normalization_causal_feedback_and_missing():
    s = generate(88, "missing")
    gate = HierarchicalAggregator(("a", "a", "b", "b", "c", "c"))
    for t in range(20):
        if t >= 4:
            gate.update(str(t - 4), outcome_at(s, t - 4), t * HOUR + 2)
        f = forecasts_at(s, t)
        mean, w = gate.predict(str(t), f, s.contexts[t], t * HOUR + 2)
        assert (
            abs(mean - sum(x * (v.distribution.mean if v else 0) for x, v in zip(w, f)))
            < 1e-12
        )
        assert abs(w.sum() - 1) < 1e-12
        assert np.all(w[~s.mask[t]] == 0)
    with pytest.raises(ValueError):
        gate.update("19", outcome_at(s, 19), 23 * HOUR + 1)
    before = gate.global_gate.coefficients.copy()
    assert np.isfinite(before).all()
    mean, w = gate.predict("none", (None,) * 6, [1.0, 0.0, 0.0], 30 * HOUR)
    assert mean == 0 and w.sum() == 0


def test_slow_domain_updates_consume_all_feedback_without_future_labels():
    s = generate(1, "abrupt")
    gate = SlowContextual(6, update_interval=4)
    for t in range(4):
        gate.predict(str(t), forecasts_at(s, t), s.contexts[t], t * HOUR + 2)
        gate.update(str(t), outcome_at(s, t), (t + 4) * HOUR + 2)
        if t < 3:
            assert not gate.coefficients.any()
    assert gate.coefficients.any() and len(gate.scored) == 4 and not gate.pending
    assert not gate.accumulator.any()


def test_shrinkage_ablations_and_domain_failure():
    s = generate(4, "abrupt")
    f = list(forecasts_at(s, 0))
    f[:2] = [None, None]
    for shrink, interval in ((0.2, 4), (0, 4), (0.2, 1), (0, 1)):
        gate = HierarchicalAggregator(
            ("a", "a", "b", "b", "c", "c"), shrinkage=shrink, domain_interval=interval
        )
        _, w = gate.predict("x", tuple(f), s.contexts[0], 2)
        assert np.all(w[:2] == 0) and w.sum() == pytest.approx(1)
        gate.update("x", outcome_at(s, 0), 4 * HOUR + 2)


def test_slow_gradient_matches_independent_four_observation_reference():
    stream = generate(52, "stationary")
    gate = SlowContextual(6, update_interval=4)
    total = np.zeros((6, 3))
    for t in range(4):
        values = stream.predictions[t]
        mean = values.mean()
        gradient = np.outer(
            2
            * np.clip(mean - stream.outcomes[t], -1, 1)
            / 0.0004
            * np.full(6, 1 / 6)
            * (values - mean),
            stream.contexts[t],
        )
        gradient *= min(1, 4 / max(np.linalg.norm(gradient), 1e-30))
        total += gradient
        gate.predict(str(t), forecasts_at(stream, t), stream.contexts[t], t * HOUR + 2)
        gate.update(str(t), outcome_at(stream, t), (t + 4) * HOUR + 2)
    np.testing.assert_allclose(gate.coefficients, -0.05 * total / 4, atol=1e-14)


def test_structural_controls_membership_and_paired_constant_improvement():
    registry = gates(("a", "a", "b", "b", "c", "c"), 3)
    assert len(registry) == 9
    assert registry["permuted_domains"].domains == ("a", "b", "c", "a", "b", "c")
    assert registry["hierarchical"].parameter_count == 15
    result = relative_interval([0.9, 1.8, 2.7], [1, 2, 3], np.random.default_rng(2))
    assert result["paired_95_percent_interval"] == pytest.approx([-0.1, -0.1])
