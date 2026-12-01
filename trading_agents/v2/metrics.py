"""Forecast scores and cash-flow-neutral metrics on regular marked equity."""

import math
import numpy as np


def forecast_metrics(predictions, outcomes):
    p = np.asarray(predictions, dtype=float)
    y = np.asarray(outcomes, dtype=float)
    if (
        p.ndim != 1
        or p.shape != y.shape
        or not len(p)
        or not np.isfinite(p).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("finite matched predictions/outcomes required")
    return {
        "mse": float(np.mean((p - y) ** 2)),
        "mae": float(np.mean(np.abs(p - y))),
        "sign_accuracy": float(np.mean(np.sign(p) == np.sign(y))),
        "n": len(p),
    }


def equity_metrics(states, step_ms):
    if len(states) < 2 or type(step_ms) is not int or step_ms <= 0:
        raise ValueError("regular marked series required")
    times = np.array([s.asof_ms for s in states], dtype=np.int64)
    if not np.all(np.diff(times) == step_ms):
        raise ValueError("irregular or missing marked equity clock")
    equity = np.array([float(s.equity) for s in states])
    flows = np.array([float(s.external_flows) for s in states])
    if not np.isfinite(equity).all() or np.any(equity <= 0):
        raise ValueError("positive finite equity required")
    returns = (equity[1:] - np.diff(flows)) / equity[:-1] - 1
    if np.any(returns <= -1) or not np.isfinite(returns).all():
        raise ValueError("invalid flow-neutral returns")
    wealth = np.r_[1.0, np.cumprod(1 + returns)]
    drawdown = wealth / np.maximum.accumulate(wealth) - 1
    years = (times[-1] - times[0]) / (365.25 * 86400000)
    long_enough = times[-1] - times[0] >= 30 * 86400000
    cagr = math.expm1(math.log(wealth[-1]) / years) if long_enough else None
    return {
        "flow_neutral_return": float(wealth[-1] - 1),
        "max_drawdown": float(-drawdown.min()),
        "cagr": cagr,
        "annualization_note": "CAGR withheld below 30 days",
        "fees": str(states[-1].fees_paid - states[0].fees_paid),
        "funding_pnl": str(states[-1].funding_pnl - states[0].funding_pnl),
        "marked_samples": len(states),
        "cadence_ms": step_ms,
        "terminal_equity": str(states[-1].equity),
    }
