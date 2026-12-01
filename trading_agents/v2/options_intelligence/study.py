"""Shared fixed experimental harness for newly declared information blocks."""

from dataclasses import asdict

import numpy as np
import pandas as pd

from ..cross_asset.models import fit_model, predict, qlike, normalized_qlike
from ..cross_asset.panel import DAY
from ..cross_asset.statistics import block_interval


def rolling_study(
    frame, symbols, feature, *, minimum_days=60, maximum_days=365, include_static=False
):
    columns = ["x0", "x1", "x2", "own1", feature]
    valid = frame[
        np.isfinite(frame[columns]).all(axis=1)
        & (frame.feature_end + 300000 < frame.origin)
    ].copy()
    if not (valid.info_available_ms < valid.origin).all():
        raise ValueError("unavailable information feature")
    if valid.duplicated(["symbol", "origin"]).any():
        raise ValueError("duplicate study row")
    dates = valid.groupby("origin").symbol.nunique()
    valid = valid[valid.origin.isin(dates[dates == len(symbols)].index)]
    valid["static"] = 0.0
    variants = {
        "price": ("x0", "x1", "x2"),
        "information": ("x0", "x1", "x2", feature),
        "own_lag": ("x0", "x1", "x2", "own1"),
    }
    if include_static:
        variants["static"] = ("x0", "x1", "x2", "static")
    predictions, fits, exclusions = [], [], []
    for origin in sorted(valid.origin.unique()):
        current = valid[valid.origin == origin]
        train = valid[
            (valid.maturity < origin)
            & (valid.origin >= origin - maximum_days * DAY)
            & valid.target_valid
        ]
        common = train.groupby("origin").symbol.nunique()
        train = train[train.origin.isin(common[common == len(symbols)].index)]
        if train.origin.nunique() < minimum_days:
            exclusions.append(
                {
                    "origin": int(origin),
                    "reason": "mature_training_warmup",
                    "training_dates": int(train.origin.nunique()),
                }
            )
            continue
        for scope, model in [("local", "V1"), ("pooled", "V3")]:
            groups = (
                [
                    (s, train[train.symbol == s], current[current.symbol == s])
                    for s in symbols
                ]
                if scope == "local"
                else [("shared", train, current)]
            )
            for group, training, decision in groups:
                for variant, features in variants.items():
                    fit = fit_model(training, model, int(origin), columns=features)
                    if fit is None:
                        raise ValueError(
                            "unexpected fit abstention after common eligibility"
                        )
                    values, clips = predict(fit, decision)
                    record = {
                        "scope": scope,
                        "group": group,
                        "variant": variant,
                        "fit_id": fit.identifier(),
                        **asdict(fit),
                    }
                    fits.append(record)
                    for row, value, clipped in zip(
                        decision.to_dict("records"), values, clips
                    ):
                        predictions.append(
                            {
                                "symbol": row["symbol"],
                                "origin": int(origin),
                                "target": row["target"],
                                "scope": scope,
                                "variant": variant,
                                "forecast": float(value),
                                "fit_id": fit.identifier(),
                                "max_training_maturity": fit.max_maturity,
                                "info_available_ms": int(row["info_available_ms"]),
                                "clipped": bool(clipped),
                            }
                        )
    return pd.DataFrame(predictions), fits, exclusions


def score_study(predictions):
    frame = predictions[
        np.isfinite(predictions.target) & (predictions.target >= 0)
    ].copy()
    frame["L"] = qlike(frame.forecast.to_numpy(), frame.target.to_numpy())
    frame["Q"] = normalized_qlike(frame.forecast.to_numpy(), frame.target.to_numpy())
    summary, pairs = [], []
    for (scope, variant), g in frame.groupby(["scope", "variant"]):
        summary.append(
            {
                "scope": scope,
                "variant": variant,
                "rows": len(g),
                "dates": int(g.origin.nunique()),
                "assets": sorted(g.symbol.unique().tolist()),
                "L": float(g.groupby("origin").L.mean().mean()),
                "Q_positive": float(g.groupby("origin").Q.mean().mean()),
                "calibration_realized_over_predicted": float(
                    (g.target / g.forecast).groupby(g.origin).mean().mean()
                ),
                "per_asset_Q": g.groupby("symbol").Q.mean().to_dict(),
            }
        )
    for scope in sorted(frame.scope.unique()):
        g = frame[frame.scope == scope]
        loss = g.pivot(index=["symbol", "origin"], columns="variant", values="L")
        for control in ["price", "own_lag"]:
            paired = loss[["information", control]].dropna()
            difference = paired.information - paired[control]
            dates = paired.index.get_level_values("origin")
            pairs.append(
                {
                    "scope": scope,
                    "candidate": "information",
                    "control": control,
                    "rows": len(difference),
                    "dates": int(dates.nunique()),
                    "absolute_difference": float(
                        difference.groupby(dates).mean().mean()
                    ),
                    "intervals": {
                        str(b): block_interval(dates, difference, block=b)
                        for b in (7, 14, 28)
                    },
                    "per_asset_difference": difference.groupby(level="symbol")
                    .mean()
                    .to_dict(),
                }
            )
    return frame, {"summary": summary, "pairs": pairs}
