"""Fixed-direction proxy diagnostic, distinct from the existing XP allocator."""

import numpy as np

from ..cross_asset.xpr.allocation import allocate
from ..cross_asset.xpr.risk import covariance

TAU = 0.10 / np.sqrt(365)
BASKET = np.full(3, 1 / 3)
S_MAX = min(1.0, float(np.min(0.25 / BASKET)))
MODELS = ("B0", "B1", "B2", "B4", "B5", "MR-S")


def scale(z):
    z = np.asarray(z, float)
    if not np.isfinite(z).all() or (z < 0).any():
        raise ValueError("finite nonnegative variance required")
    result = np.full_like(z, S_MAX)
    np.divide(TAU, np.sqrt(z), out=result, where=z > 0)
    return np.minimum(S_MAX, result)


def loss(s, z):
    z = np.asarray(z, float)
    if not np.isfinite(z).all() or (z < 0).any():
        raise ValueError("invalid realized proxy")
    return (np.asarray(s) * np.sqrt(z) / TAU - 1) ** 2


def diagnostic(h, y):
    if not np.isfinite(h) or h <= 0:
        raise ValueError("positive forecast required")
    s, oracle = float(scale(h)), float(scale(y))
    j, optimal = float(loss(s, y)), float(loss(oracle, y))
    regret = j - optimal
    if regret < -1e-12:
        raise ArithmeticError("negative excess proxy loss")
    return dict(
        h=float(h),
        y=float(y),
        scale=s,
        oracle_scale=oracle,
        J=j,
        oracle_J=optimal,
        regret=regret,
        capped=bool(s == S_MAX),
        oracle_capped=bool(oracle == S_MAX),
        realized_risk=s * np.sqrt(y),
        risk_gap=s * np.sqrt(y) - TAU,
        over_target=bool(s * np.sqrt(y) > TAU),
        absolute_qlike=float(np.log(h) + y / h),
        normalized_qlike=float(y / h - np.log(y / h) - 1) if y > 0 else None,
    )


def allocations(v, r):
    sigma = covariance(v, r)
    h = float(BASKET @ sigma @ BASKET)
    fixed = float(scale(h)) * BASKET
    operational = allocate(np.ones(3), v, sigma)
    if operational is None:
        raise ValueError("invalid operational allocation")
    u = 1 / np.sqrt(v)
    u /= u.sum()
    before = u * min(1, TAU / np.sqrt(u @ sigma @ u))
    return dict(
        covariance=sigma.tolist(),
        h=h,
        fixed_weights=fixed.tolist(),
        weights=operational.tolist(),
        variance_before_cap=float(before @ sigma @ before),
        variance_after_cap=float(operational @ sigma @ operational),
    )
