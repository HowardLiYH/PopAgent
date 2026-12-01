import itertools
import math
from dataclasses import replace
import numpy as np
import pytest
from trading_agents.v2.learning import (
    OnlineAggregator,
    normalize,
    pool,
    switching_oracle,
)
from trading_agents.v2.synthetic import (
    benchmark,
    forecasts_at,
    generate,
    outcome_at,
    HOUR,
)


def test_fixed_share_independent_numerical_reference():
    stream = generate(5, "stationary")
    model = OnlineAggregator(6, "fixed_share", eta=0.8, alpha=0.02)
    reference = [1 / 6] * 6
    for t in range(8):
        _, weights = model.predict(
            str(t), forecasts_at(stream, t), stream.contexts[t], t * HOUR + 2
        )
        assert np.allclose(weights, reference, rtol=0, atol=1e-14)
        model.update(str(t), outcome_at(stream, t), (t + 4) * HOUR + 2)
        losses = [
            min((float(p) - float(stream.outcomes[t])) ** 2 / 0.0004, 1)
            for p in stream.predictions[t]
        ]
        posterior = [p * math.exp(-0.8 * loss) for p, loss in zip(reference, losses)]
        total = sum(posterior)
        reference = [0.98 * p / total + 0.02 / 6 for p in posterior]


@pytest.mark.parametrize("mode", OnlineAggregator.MODES)
def test_normalization_missing_and_delayed_once(mode):
    stream = generate(1, "missing")
    model = OnlineAggregator(6, mode)
    f = forecasts_at(stream, 0)
    mean, weights = model.predict("x", f, stream.contexts[0], 2)
    assert np.isfinite(mean) and abs(weights.sum() - 1) < 1e-14
    assert np.all(weights[~stream.mask[0]] == 0)
    with pytest.raises(ValueError):
        model.update("x", outcome_at(stream, 0), 4 * HOUR + 1)
    model.update("x", outcome_at(stream, 0), 4 * HOUR + 2)
    with pytest.raises(ValueError):
        model.update("x", outcome_at(stream, 0), 5 * HOUR)
    mean, w = model.predict("missing", (None,) * 6, np.zeros(3), 6 * HOUR)
    assert mean == 0 and w.sum() == 0


def test_switching_oracle_against_brute_force():
    losses = np.array([[0.3, 0.1], [0.2, 0.4], [0.9, 0.0], [0.8, 0.1]])
    for budget in (0, 1, 2):
        possible = [
            sum(losses[t, j] for t, j in enumerate(path))
            for path in itertools.product(range(2), repeat=4)
            if sum(a != b for a, b in zip(path, path[1:])) <= budget
        ]
        assert switching_oracle(losses, budget) == pytest.approx(min(possible))


def test_extreme_logits_and_losses():
    assert np.allclose(
        normalize(np.array([-1e200, 1e200, 0]), [True, True, False]), [0, 1, 0]
    )
    stream = generate(1, "stationary")
    model = OnlineAggregator(6, "fixed_share")
    stream = replace(stream, outcomes=np.full(512, 1e100))
    model.predict("x", forecasts_at(stream, 0), stream.contexts[0], 2)
    loss = model.update("x", outcome_at(stream, 0), 4 * HOUR + 2)
    assert np.all(np.isfinite(model.log_weights)) and np.all(loss <= 1)
    assert pool((), (), 2) is None


def test_synthetic_determinism_future_labels_and_context_controls():
    stream = generate(7, "abrupt")
    assert np.array_equal(stream.outcomes, generate(7, "abrupt").outcomes)
    a = benchmark(7, "abrupt", trace=True, stream=stream)
    changed = stream.outcomes.copy()
    changed[300:] += 0.1
    b = benchmark(7, "abrupt", trace=True, stream=replace(stream, outcomes=changed))
    for name in a["trace"]["predictions"]:
        assert (
            a["trace"]["predictions"][name][:304]
            == b["trace"]["predictions"][name][:304]
        )
    no_context = generate(7, "no_context")
    assert not np.array_equal(no_context.contexts, stream.contexts)
    assert not any("regime" in key for key in OnlineAggregator(6).__dict__)


def test_benchmark_export_is_finite_canonical_json():
    from trading_agents.v2.provenance import canonical

    assert canonical(benchmark(9, "abrupt"))
