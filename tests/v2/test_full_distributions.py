import math

import numpy as np
import pytest

from trading_agents.v2.full_pipeline.distributions import (
    NormalForecast,
    mixture_quantile,
    pinball,
    brier,
    calibration,
)


def test_mixture_inverts_cdf_instead_of_averaging_quantiles():
    c = [NormalForecast(-2, 0.5), NormalForecast(2, 2)]
    w = [0.5, 0.5]
    for p in [0.01, 0.5, 0.99]:
        q = mixture_quantile(c, w, p)
        assert sum(a * x.cdf(q) for a, x in zip(w, c)) == pytest.approx(p, abs=1e-12)
    assert (
        abs(
            mixture_quantile(c, w, 0.95)
            - sum(a * x.quantile(0.95) for a, x in zip(w, c))
        )
        > 0.1
    )
    with pytest.raises(ValueError):
        mixture_quantile(c, [1, 1], 0.5)


def test_proper_scores_independent_integral_and_expected_minima():
    n = NormalForecast(0, 1)
    assert n.log_score(0) == pytest.approx(0.5 * math.log(2 * math.pi))
    grid = np.linspace(-9, 9, 100001)
    cdf = np.array([n.cdf(x) for x in grid])
    integral = np.trapezoid((cdf - (grid >= 0.7)) ** 2, grid)
    assert n.crps(0.7) == pytest.approx(integral, abs=1e-4)
    assert 0.3 * brier(0.3, 1) + 0.7 * brier(0.3, 0) < 0.3 * brier(
        0.6, 1
    ) + 0.7 * brier(0.6, 0)
    uniform = np.linspace(0, 1, 10001)
    assert np.mean([pinball(y, 0.8, 0.8) for y in uniform]) < np.mean(
        [pinball(y, 0.5, 0.8) for y in uniform]
    )
    assert n.cdf(n.quantile(0.975)) == pytest.approx(0.975)
    assert calibration([0, 1], [0.2, 0.8])["mean_brier"] == pytest.approx(0.04)
