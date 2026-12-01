"""Proper-score interfaces and synthetic distribution fixtures; no learned model enabled."""

from dataclasses import dataclass
import math
from statistics import NormalDist


@dataclass(frozen=True)
class NormalForecast:
    mean: float
    sigma: float

    def __post_init__(self):
        if (
            not math.isfinite(self.mean)
            or not math.isfinite(self.sigma)
            or self.sigma <= 0
        ):
            raise ValueError("finite mean and positive scale required")

    def cdf(self, x):
        if not math.isfinite(x):
            raise ValueError("finite observation required")
        return NormalDist(self.mean, self.sigma).cdf(x)

    def quantile(self, p):
        if not 0 < p < 1:
            raise ValueError("open quantile probability required")
        return NormalDist(self.mean, self.sigma).inv_cdf(p)

    def log_score(self, y):
        if not math.isfinite(y):
            raise ValueError("finite observation required")
        return (
            0.5 * math.log(2 * math.pi)
            + math.log(self.sigma)
            + 0.5 * ((y - self.mean) / self.sigma) ** 2
        )

    def crps(self, y):
        if not math.isfinite(y):
            raise ValueError("finite observation required")
        z = (y - self.mean) / self.sigma
        phi = math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)
        return self.sigma * (
            z * (2 * NormalDist().cdf(z) - 1) + 2 * phi - 1 / math.sqrt(math.pi)
        )


def mixture_quantile(components, weights, p):
    if (
        len(components) != len(weights)
        or not components
        or any(not math.isfinite(w) or w < 0 for w in weights)
        or abs(sum(weights) - 1) > 1e-12
        or not 1e-10 <= p <= 1 - 1e-10
    ):
        raise ValueError("normalized nonnegative mixture required")
    lo = min(c.quantile(max(1e-12, p / 2)) for c in components)
    hi = max(c.quantile(min(1 - 1e-12, (1 + p) / 2)) for c in components)
    for _ in range(80):
        mid = (lo + hi) / 2
        if sum(w * c.cdf(mid) for w, c in zip(weights, components)) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def pinball(y, q, p):
    if not 0 < p < 1 or not math.isfinite(y + q):
        raise ValueError("invalid quantile score")
    return (p - (y < q)) * (y - q)


def brier(probability, event):
    if (
        not math.isfinite(probability)
        or not 0 <= probability <= 1
        or event not in (0, 1)
    ):
        raise ValueError("invalid binary score")
    return (probability - event) ** 2


def calibration(values, probabilities):
    if len(values) != len(probabilities) or not values:
        raise ValueError("aligned calibration rows required")
    return {
        "n": len(values),
        "mean_brier": sum(brier(p, y) for p, y in zip(probabilities, values))
        / len(values),
        "mean_predicted": sum(probabilities) / len(values),
        "observed_frequency": sum(values) / len(values),
    }
