"""Past-only joint risk estimates and bounded signed portfolio optimization."""

from dataclasses import dataclass
from itertools import product
import numpy as np


@dataclass(frozen=True)
class PortfolioLimits:
    gross: float = 0.75
    net: float = 0.50
    per_asset: float = 0.30
    turnover: float = 1.0
    stress_loss: float = 0.15

    def __post_init__(self):
        values = (self.gross, self.net, self.per_asset, self.turnover, self.stress_loss)
        if not all(np.isfinite(x) and x > 0 for x in values) or not (
            self.net <= self.gross <= 1 and self.per_asset <= self.gross
        ):
            raise ValueError("invalid conservative portfolio limits")


def covariance(returns, available_ms, decision_ms, minimum=30, shrinkage=0.2):
    """Complete-case covariance; missing observations are not zero returns."""
    values = np.asarray(returns, dtype=float)
    times = np.asarray(available_ms)
    if (
        values.ndim != 2
        or times.shape != (len(values),)
        or values.shape[1] < 2
        or minimum < 2
        or not 0 <= shrinkage <= 1
        or not np.issubdtype(times.dtype, np.integer)
    ):
        raise ValueError("aligned returns and integer availability required")
    selected = values[(times < decision_ms) & np.isfinite(values).all(axis=1)]
    if np.any(times < 0) or np.any(np.diff(times) <= 0):
        raise ValueError("unique chronological availability required")
    if len(selected) < minimum:
        raise ValueError("insufficient complete past joint returns")
    sample = np.cov(selected, rowvar=False, ddof=1)
    result = (1 - shrinkage) * sample + shrinkage * np.diag(np.diag(sample))
    result += np.eye(values.shape[1]) * 1e-10
    if not np.isfinite(result).all() or np.linalg.eigvalsh(result).min() < -1e-12:
        raise ArithmeticError("non-PSD joint covariance")
    return result, len(selected)


def optimize(
    mean,
    cov,
    current,
    funding=None,
    cost=0.0006,
    limits=None,
    liquidity=None,
    scenarios=None,
    risk_aversion=20.0,
):
    """Exact search on a small declared grid, including the unchanged portfolio."""
    limits = limits or PortfolioLimits()
    current = np.asarray(current, dtype=float)
    if current.ndim != 1 or len(current) != 3 or not np.isfinite(current).all():
        raise ValueError("three finite current weights required")
    mean, cov = np.asarray(mean, dtype=float), np.asarray(cov, dtype=float)
    funding = np.zeros(3) if funding is None else np.asarray(funding, dtype=float)
    liquidity = (
        np.full(3, limits.turnover)
        if liquidity is None
        else np.asarray(liquidity, dtype=float)
    )
    scenarios = (
        np.zeros((1, 3)) if scenarios is None else np.asarray(scenarios, dtype=float)
    )
    valid = (
        mean.shape == (3,)
        and cov.shape == (3, 3)
        and funding.shape == (3,)
        and liquidity.shape == (3,)
        and scenarios.ndim == 2
        and scenarios.shape[1] == 3
        and all(
            np.isfinite(x).all() for x in (mean, cov, funding, liquidity, scenarios)
        )
        and np.isfinite(cost)
        and cost >= 0
        and np.isfinite(risk_aversion)
        and risk_aversion > 0
    )
    if valid:
        valid = bool(
            np.all(liquidity >= 0)
            and np.allclose(cov, cov.T, atol=1e-12, rtol=0)
            and np.linalg.eigvalsh(cov).min() >= -1e-12
        )
    if not valid:
        return np.zeros(3), {
            "fallback": True,
            "reason": "invalid optimizer inputs",
            "candidates": 0,
        }
    choices = [
        sorted(set((-0.25, -0.125, 0.0, 0.125, 0.25, float(v)))) for v in current
    ]
    best, utility, count = None, -np.inf, 0
    for values in product(*choices):
        weights = np.asarray(values)
        delta = np.abs(weights - current)
        if (
            np.abs(weights).sum() > limits.gross + 1e-12
            or abs(weights.sum()) > limits.net + 1e-12
            or np.max(np.abs(weights)) > limits.per_asset + 1e-12
            or delta.sum() > limits.turnover + 1e-12
            or np.any(delta > liquidity + 1e-12)
            or np.any(scenarios @ weights < -limits.stress_loss - 1e-12)
        ):
            continue
        count += 1
        score = float(
            (mean - funding) @ weights
            - risk_aversion / 2 * (weights @ cov @ weights)
            - cost * delta.sum()
        )
        if score > utility + 1e-15:
            best, utility = weights.copy(), score
    if best is None:
        return np.zeros(3), {
            "fallback": True,
            "reason": "no feasible grid point",
            "candidates": count,
        }
    return best, {
        "fallback": False,
        "objective": utility,
        "candidates": count,
        "predicted_return": float(mean @ best),
        "expected_funding_cost": float(funding @ best),
        "expected_execution_cost": float(cost * np.abs(best - current).sum()),
        "variance": float(best @ cov @ best),
    }
