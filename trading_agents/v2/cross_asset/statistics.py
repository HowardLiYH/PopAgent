"""Matched date-equal comparisons; calendar blocks keep joint market dates intact."""

import math

import numpy as np
import pandas as pd

from .models import normalized_qlike, qlike
from .panel import DAY
from .runner import MODELS


def block_interval(dates, effects, *, block=14, draws=2000, seed=20261201):
    series = (
        pd.Series(np.asarray(effects), index=np.asarray(dates))
        .groupby(level=0)
        .mean()
        .sort_index()
    )
    if series.empty:
        return {"interval": None, "calendar_days": 0, "observed_dates": 0, "blocks": 0}
    grid = np.arange(series.index.min(), series.index.max() + DAY, DAY)
    n = len(grid)
    info = {
        "calendar_days": n,
        "observed_dates": len(series),
        "blocks": n // block,
        "interval": None,
    }
    if n // block < 4 or len(series) < 20:
        return info
    values = series.reindex(grid).to_numpy()
    info["observed_blocks"] = sum(
        bool(np.isfinite(values[k : k + block]).any())
        for k in range(0, (n // block) * block, block)
    )
    if info["observed_blocks"] < 4:
        return info
    rng = np.random.default_rng(seed)
    results = []
    # Chunking controls memory and preserves the fixed draw sequence.
    for first in range(0, draws, 100):
        starts = rng.integers(
            0, n, size=(min(100, draws - first), math.ceil(n / block))
        )
        indices = ((starts[:, :, None] + np.arange(block)) % n).reshape(
            len(starts), -1
        )[:, :n]
        sampled = values[indices]
        count = np.isfinite(sampled).sum(axis=1)
        if (count == 0).any():
            return {**info, "reason": "empty sampled calendar blocks"}
        results.extend(np.nansum(sampled, axis=1) / count)
    info["interval"] = np.quantile(results, [0.025, 0.975]).tolist()
    return info


def compare(frame, candidate, comparator, *, triple=False, bootstrap=True):
    mask = frame.target_valid & np.isfinite(frame[[candidate, comparator]]).all(axis=1)
    if triple:
        mask &= np.isfinite(frame[["V1", "V3", "V4"]]).all(axis=1)
    g = frame[mask].copy()
    result = {
        "candidate": candidate,
        "comparator": comparator,
        "paired_rows": len(g),
        "assets": int(g.symbol.nunique()),
        "dates": int(g.origin.nunique()),
        "mask": "V1_V3_V4" if triple else "pair",
        "difference": None,
        "q_candidate": None,
        "q_comparator": None,
        "q_reduction_pct": None,
        "positive_rows": int((g.target > 0).sum()),
        "asset_macro": None,
        "intervals": {},
        "per_asset": {},
        "leave_one_out": {},
    }
    if g.empty:
        return result
    g["difference"] = qlike(g[candidate], g.target) - qlike(g[comparator], g.target)
    result["difference"] = float(g.groupby("origin").difference.mean().mean())
    per_asset = g.groupby("symbol").difference.mean()
    result["per_asset"] = per_asset.to_dict()
    result["asset_macro"] = float(per_asset.mean())
    for symbol in sorted(g.symbol.unique()):
        others = g[g.symbol.ne(symbol)]
        result["leave_one_out"][symbol] = (
            float(others.groupby("origin").difference.mean().mean())
            if len(others)
            else None
        )
    positive = g[g.target.gt(0)].copy()
    if len(positive):
        qa = normalized_qlike(
            positive[candidate].to_numpy(), positive.target.to_numpy()
        )
        qb = normalized_qlike(
            positive[comparator].to_numpy(), positive.target.to_numpy()
        )
        a = float(pd.Series(qa, index=positive.origin).groupby(level=0).mean().mean())
        b = float(pd.Series(qb, index=positive.origin).groupby(level=0).mean().mean())
        result.update(
            q_candidate=a,
            q_comparator=b,
            q_reduction_pct=100 * (b - a) / b if b > 1e-10 else None,
        )
    if bootstrap:
        result["intervals"] = {
            str(k): block_interval(g.origin, g.difference, block=k) for k in (7, 14, 28)
        }
    return result


def loss_table(frame):
    rows = []
    for model in MODELS:
        g = frame[frame.target_valid & np.isfinite(frame[model])]
        positive = g[g.target.gt(0)]
        raw = (
            pd.Series(qlike(g[model], g.target), index=g.origin).groupby(level=0).mean()
            if len(g)
            else []
        )
        norm = (
            pd.Series(
                normalized_qlike(
                    positive[model].to_numpy(), positive.target.to_numpy()
                ),
                index=positive.origin,
            )
            .groupby(level=0)
            .mean()
            if len(positive)
            else []
        )
        rows.append(
            {
                "model": model,
                "rows": len(g),
                "dates": int(g.origin.nunique()),
                "assets": int(g.symbol.nunique()),
                "positive_rows": len(positive),
                "mean_L": float(np.mean(raw)) if len(raw) else None,
                "mean_Q": float(np.mean(norm)) if len(norm) else None,
                "prediction_clips": int(g[model + "_clipped"].sum()),
            }
        )
    return rows
