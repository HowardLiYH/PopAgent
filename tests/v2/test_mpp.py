"""Independent short-horizon reference and delayed-contract MPP tests."""

from dataclasses import replace
import json
import math
import numpy as np
import pytest
from trading_agents.v2.learning import OnlineAggregator, normalize
from trading_agents.v2.mpp import MPPAggregator
from trading_agents.v2.synthetic import HOUR, forecasts_at, generate, outcome_at


def scalar_step(prior, history, losses, eta, alpha, variant):
    # Independent scalar loops; history does not yet contain this posterior.
    logits = [
        math.log(max(w, np.finfo(float).tiny)) - eta * loss
        for w, loss in zip(prior, losses)
    ]
    raw = [math.exp(x - max(logits)) for x in logits]
    v = [x / sum(raw) for x in raw]
    t = len(history)
    p = (
        [1.0] + [0.0] * (t - 1)
        if variant == "fs_start"
        else [1 / t] * t
        if variant == "uniform_past"
        else [1 / (t - q) / sum(1 / k for k in range(1, t + 1)) for q in range(t)]
    )
    result = [
        (1 - alpha) * v[j] + alpha * sum(p[q] * history[q][j] for q in range(t))
        for j in range(len(prior))
    ]
    history.append(v.copy())
    return result


@pytest.mark.parametrize("variant", MPPAggregator.VARIANTS)
@pytest.mark.parametrize("alpha", [0, 0.02, 1])
def test_all_variants_bruteforce_first_and_later_updates(variant, alpha):
    stream = generate(73, "missing")
    gate = MPPAggregator(6, variant, alpha=alpha)
    prior, history = [1 / 6] * 6, [[1 / 6] * 6]
    for t in range(18):
        f = forecasts_at(stream, t)
        mean, weights = gate.predict(str(t), f, stream.contexts[t], t * HOUR + 2)
        active = [i for i, x in enumerate(f) if x is not None]
        expected = [
            prior[j] / sum(prior[i] for i in active) if j in active else 0
            for j in range(6)
        ]
        np.testing.assert_allclose(weights, expected, rtol=0, atol=1e-12)
        observed = [
            min(((x.distribution.mean - stream.outcomes[t]) / 0.02) ** 2, 1)
            if x is not None
            else min(((mean - stream.outcomes[t]) / 0.02) ** 2, 1)
            for x in f
        ]
        losses = gate.update(str(t), outcome_at(stream, t), (t + 4) * HOUR + 2)
        np.testing.assert_allclose(losses, observed, rtol=0, atol=1e-12)
        prior = scalar_step(prior, history, observed, 0.8, alpha, variant)
        np.testing.assert_allclose(np.exp(gate.log_weights), prior, rtol=0, atol=1e-12)
        np.testing.assert_allclose(gate.posteriors, history, rtol=0, atol=1e-12)
        assert np.min(prior) >= 0 and sum(prior) == pytest.approx(1)


@pytest.mark.parametrize("seed", [74, 75, 76])
def test_fs_start_matches_existing_delayed_fixed_share(seed):
    stream = generate(seed, "missing")
    original, mpp = OnlineAggregator(6, "fixed_share"), MPPAggregator(6, "fs_start")
    for t in range(512):
        now = t * HOUR + 2
        if t >= 4:
            a = original.update(str(t - 4), outcome_at(stream, t - 4), now)
            b = mpp.update(str(t - 4), outcome_at(stream, t - 4), now)
            np.testing.assert_allclose(a, b, rtol=0, atol=1e-12)
        for gate in (original, mpp):
            value, weights = gate.predict(
                str(t), forecasts_at(stream, t), stream.contexts[t], now
            )
            if gate is original:
                reference_value, reference_weights = value, weights
            else:
                assert abs(value - reference_value) < 1e-12
                np.testing.assert_allclose(
                    weights, reference_weights, rtol=0, atol=1e-12
                )


@pytest.mark.parametrize("variant", MPPAggregator.VARIANTS)
def test_missing_extreme_identical_and_idempotence(variant):
    stream = generate(77, "stationary")
    stream = replace(
        stream, predictions=np.full((512, 6), 1e100), outcomes=np.full(512, -1e100)
    )
    gate = MPPAggregator(6, variant)
    gate.predict("x", forecasts_at(stream, 0), stream.contexts[0], 2)
    before = gate.checkpoint()
    with pytest.raises(ValueError):
        gate.update("x", outcome_at(stream, 0), 4 * HOUR + 1)
    assert gate.checkpoint() == before
    gate.update("x", outcome_at(stream, 0), 4 * HOUR + 2)
    np.testing.assert_allclose(np.exp(gate.log_weights), np.full(6, 1 / 6), atol=1e-14)
    with pytest.raises(ValueError):
        gate.update("x", outcome_at(stream, 0), 10 * HOUR)
    with pytest.raises(ValueError):
        gate.predict("x", forecasts_at(stream, 0), stream.contexts[0], 2)
    mean, w = gate.predict("absent", (None,) * 6, stream.contexts[1], HOUR + 2)
    assert mean == 0 and w.sum() == 0
    before_weights = normalize(gate.log_weights, np.ones(6, bool))
    gate.update("absent", outcome_at(stream, 1), 20 * HOUR)
    assert len(gate.posteriors) == 3
    np.testing.assert_allclose(np.exp(gate.log_weights), before_weights, atol=1e-14)
    with pytest.raises(TypeError):
        gate.posteriors[0][0] = 0


@pytest.mark.parametrize("variant", MPPAggregator.VARIANTS)
def test_restart_and_future_invariance(variant):
    stream = generate(78, "missing")
    changed = stream.outcomes.copy()
    changed[20:] += 0.1
    future = replace(stream, outcomes=changed)
    a, b = MPPAggregator(6, variant), MPPAggregator(6, variant)
    restored = None
    for t in range(40):
        now = t * HOUR + 2
        if t >= 4:
            a.update(str(t - 4), outcome_at(stream, t - 4), now)
            b.update(str(t - 4), outcome_at(future, t - 4), now)
            if t >= 16:
                restored.update(str(t - 4), outcome_at(stream, t - 4), now)
        av, aw = a.predict(str(t), forecasts_at(stream, t), stream.contexts[t], now)
        bv, bw = b.predict(str(t), forecasts_at(future, t), future.contexts[t], now)
        if t < 24:
            assert av == bv and np.array_equal(aw, bw)
        if t == 15:
            restored = MPPAggregator.restore(json.loads(json.dumps(a.checkpoint())))
        if t >= 16:
            cv, cw = restored.predict(
                str(t), forecasts_at(stream, t), stream.contexts[t], now
            )
            assert cv == av and np.array_equal(cw, aw)
    assert restored.checkpoint() == a.checkpoint()
    bad = a.checkpoint()
    bad["posteriors"][0][0] = 0
    with pytest.raises(ValueError):
        MPPAggregator.restore(bad)
