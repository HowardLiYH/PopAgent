"""Descriptive dependence diagnostics on already-closed comparisons."""

import numpy as np
import pandas as pd

DAY = 86400000


def paired_daily_differences(frame, scope, variant, baseline="price", loss="Q"):
    selected = frame[(frame.scope == scope) & frame.variant.isin([baseline, variant])]
    if selected.duplicated(["origin", "symbol", "variant"]).any():
        raise ValueError("duplicate loss cell")
    wide = selected.pivot(index="origin", columns=["symbol", "variant"], values=loss)
    expected = pd.MultiIndex.from_product(
        [["BTCUSDT", "ETHUSDT"], [baseline, variant]], names=["symbol", "variant"]
    )
    if set(wide.columns) != set(expected):
        raise ValueError("unexpected/missing asset-model cells")
    wide = wide.reindex(columns=expected).sort_index()
    if wide.empty or not np.isfinite(wide.to_numpy()).all():
        raise ValueError("missing/nonfinite matched losses")
    dates = wide.index.to_numpy(dtype=np.int64)
    if np.any(np.diff(dates) != DAY):
        raise ValueError("daily spacing required; do not compress gaps")
    differences = np.mean(
        [
            wide[(s, variant)].to_numpy() - wide[(s, baseline)].to_numpy()
            for s in ("BTCUSDT", "ETHUSDT")
        ],
        axis=0,
    )
    return dates, differences


def dependence_diagnostic(values, lag, numerical_zero_tolerance=1e-12):
    """Bartlett HAC variance ratio, not an exact IID count or a new test."""
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or not np.isfinite(x).all() or not 0 <= lag < len(x):
        raise ValueError("finite 1D series longer than the fixed lag required")
    centered = x - np.mean(x)
    n = len(x)
    gamma = [float(np.dot(centered[k:], centered[: n - k]) / n) for k in range(lag + 1)]
    lrv = gamma[0] + 2 * sum((1 - k / (lag + 1)) * gamma[k] for k in range(1, lag + 1))
    if not 0 <= numerical_zero_tolerance < 1:
        raise ValueError("invalid numerical zero tolerance")
    degenerate = max(abs(centered)) <= numerical_zero_tolerance
    effective = (
        n * gamma[0] / lrv if not degenerate and gamma[0] > 0 and lrv > 0 else None
    )
    return dict(
        observed_dates=n,
        lag=lag,
        gamma0=gamma[0],
        long_run_variance=lrv,
        variance_of_mean=lrv / n,
        effective_dates_diagnostic=effective,
        exact_independent_sample_count=None,
        status="undefined_degenerate"
        if effective is None
        else "assumption_dependent_estimate",
        exceeds_observed=effective is not None and effective > n,
    )
