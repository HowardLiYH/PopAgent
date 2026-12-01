"""Offline, fixed monthly XV experiment. No paper/live execution dependency."""

from dataclasses import asdict
import json
from pathlib import Path
import socket
import time

import numpy as np
import pandas as pd

from ..provenance import digest
from .models import fit_model, predict
from .panel import DAY, EPS, HOUR, add_context

MODELS = ("V0last", "V0ewma", "V1", "V2", "V3", "V4", "V5", "V6cross", "V6own")
OWN = ("x0", "x1", "x2")


def deny_network(*args, **kwargs):
    raise RuntimeError("XV modeling is offline")


def offline():
    socket.socket = deny_network
    socket.create_connection = deny_network


def cap_history(examples, target, cutoff, days):
    """Apply cap before context, training transforms, smearing and EWMA."""
    out = examples.copy()
    start = cutoff - days * DAY
    restricted = out.symbol.eq(target)
    out.loc[restricted & out.feature_start.lt(start), "feature_valid"] = False
    # Donor contexts must never contain the target's excluded warm-up history.
    out = add_context(out)
    state = np.nan
    for idx in out.index[restricted]:
        row = out.loc[idx]
        x = row["last"] if row.origin - HOUR - DAY >= start else np.nan
        state = (
            np.nan
            if not np.isfinite(x)
            else x
            if not np.isfinite(state)
            else 0.94 * state + 0.06 * x
        )
        out.loc[idx, "ewma"] = state
    return out


def run_study(
    examples, *, name, start, end, source_hash, root, deadline, target=None, cap=None
):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    fits, predictions, availability = [], [], []
    base = add_context(
        examples.sort_values(["symbol", "origin"]).reset_index(drop=True)
    )
    months = pd.date_range(pd.Timestamp(start), pd.Timestamp(end), freq="MS", tz="UTC")
    for month in months:
        if time.monotonic() > deadline:
            raise TimeoutError("XV model phase deadline")
        cutoff = int(month.timestamp() * 1000)
        next_month = int((month + pd.offsets.MonthBegin()).timestamp() * 1000)
        panel = cap_history(base, target, cutoff, cap) if cap else base
        train = panel[
            panel.feature_valid & panel.target_valid & panel.maturity.lt(cutoff)
        ]
        evaluate = panel[
            panel.origin.ge(cutoff)
            & panel.origin.lt(next_month)
            & panel.origin.le(int(pd.Timestamp(end, tz="UTC").timestamp() * 1000))
        ].copy()
        if target:
            evaluate = evaluate[evaluate.symbol.eq(target)]
        evaluate["study"] = name
        evaluate["fit_cutoff"] = cutoff
        evaluate["cap_days"] = cap or 0
        evaluate["cap_start"] = cutoff - cap * DAY if cap else -1
        for model in MODELS:
            evaluate[model] = np.nan
            evaluate[model + "_fit"] = ""
            evaluate[model + "_clipped"] = False
        eligible = (
            evaluate.feature_valid if cap else pd.Series(True, index=evaluate.index)
        )
        for model, col in (("V0last", "last"), ("V0ewma", "ewma")):
            mask = eligible & np.isfinite(evaluate[col])
            evaluate.loc[mask, model] = np.maximum(evaluate.loc[mask, col], EPS)
            evaluate.loc[mask, model + "_clipped"] = evaluate.loc[mask, col] < EPS

        def apply(model, tr, ev, columns=OWN):
            fit = fit_model(tr, model, cutoff, columns) if len(tr) else None
            availability.append(
                {
                    "study": name,
                    "cutoff": cutoff,
                    "model": model,
                    "local_symbol": tr.symbol.iloc[0]
                    if model == "V1" and len(tr)
                    else None,
                    "train_rows": len(tr),
                    "train_assets": tr.symbol.nunique(),
                    "candidate_predictions": len(ev),
                    "fitted": fit is not None,
                }
            )
            if fit is None:
                return
            record = {
                **asdict(fit),
                "study": name,
                "source_hash": source_hash,
                "cap_days": cap,
                "target": target,
                "id": fit.identifier(),
            }
            key = digest({"source": source_hash, "fit": record})
            cache = root / "fits" / (key + ".json")
            cache.parent.mkdir(exist_ok=True)
            encoded = json.dumps(record, sort_keys=True, allow_nan=False) + "\n"
            if cache.exists() and cache.read_text() != encoded:
                raise ValueError("non-deterministic fit restart")
            cache.write_text(encoded)
            fits.append(record)
            if len(ev):
                values, clips = predict(fit, ev)
                evaluate.loc[ev.index, model] = values
                evaluate.loc[ev.index, model + "_fit"] = key
                evaluate.loc[ev.index, model + "_clipped"] = clips

        good = evaluate[evaluate.feature_valid]
        for symbol in sorted(evaluate.symbol.unique()):
            apply("V1", train[train.symbol.eq(symbol)], good[good.symbol.eq(symbol)])
        for model in ("V2", "V3", "V4", "V5"):
            apply(model, train, good)
        extra = ["cross0", "cross1", "cross2", "own1", "own2", "own3"]
        common_train = train[np.isfinite(train[extra]).all(axis=1)]
        common_eval = good[np.isfinite(good[extra]).all(axis=1)]
        apply(
            "V6cross", common_train, common_eval, OWN + ("cross0", "cross1", "cross2")
        )
        apply("V6own", common_train, common_eval, OWN + ("own1", "own2", "own3"))
        predictions.append(evaluate)
    return pd.concat(predictions, ignore_index=True), fits, availability
