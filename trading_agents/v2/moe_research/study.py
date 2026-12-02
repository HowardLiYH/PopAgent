"""Causal OOF preparation and complete, bounded experiment evidence."""

from dataclasses import asdict
import lzma
from pathlib import Path
import time

import numpy as np
import pandas as pd

from ..cross_asset.models import fit_model, predict
from ..provenance import canonical, digest
from .features import context, mature_training, Scaling
from .model import CorrectionModel
from .resources import guard
from .system import SharedSpecialistSystem


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (canonical(value) + "\n").encode()
    if path.suffix == ".xz":
        with lzma.open(path, "xb") as f:
            f.write(encoded)
    else:
        with path.open("xb") as f:
            f.write(encoded)


def prequential(frame, cutoffs, *, deadline):
    frame = frame.sort_values(["symbol", "origin"]).reset_index(drop=True).copy()
    for key in ["oof_base", "oof_cutoff", "oof_max_maturity"]:
        frame[key] = np.nan
    frame["oof_fit"] = ""
    folds = []
    for cutoff, end in zip(cutoffs[:-1], cutoffs[1:]):
        if time.monotonic() > deadline:
            raise TimeoutError("OOF phase deadline")
        train = frame[
            frame.feature_valid & frame.target_valid & frame.maturity.lt(cutoff)
        ]
        evaluate = frame[
            frame.feature_valid & frame.origin.ge(cutoff) & frame.origin.lt(end)
        ]
        fit = fit_model(train, "V3", int(cutoff)) if len(train) else None
        receipt = dict(
            cutoff=int(cutoff),
            end=int(end),
            train_rows=len(train),
            candidate_rows=len(evaluate),
            fitted=fit is not None,
        )
        if fit is not None:
            receipt["fit"] = asdict(fit)
            receipt["id"] = fit.identifier()
            if len(evaluate):
                values, clips = predict(fit, evaluate)
                frame.loc[evaluate.index, "oof_base"] = values
                frame.loc[evaluate.index, "oof_cutoff"] = cutoff
                frame.loc[evaluate.index, "oof_max_maturity"] = fit.max_maturity
                frame.loc[evaluate.index, "oof_fit"] = fit.identifier()
                receipt["prediction_clips"] = int(clips.sum())
        folds.append(receipt)
    return frame, folds


def monthly_cutoffs(frame):
    start = (
        pd.to_datetime(frame.origin.min(), unit="ms", utc=True)
        .to_period("M")
        .start_time.tz_localize("UTC")
    )
    end = (
        pd.to_datetime(frame.origin.max(), unit="ms", utc=True)
        + pd.offsets.MonthBegin()
    )
    return [int(t.timestamp() * 1000) for t in pd.date_range(start, end, freq="MS")]


def residual_prefix(oof, cutoff, config):
    eligible = (
        oof.feature_valid
        & oof.target_valid
        & oof.maturity.lt(cutoff)
        & np.isfinite(oof.oof_base)
    )
    eligible &= np.isfinite(context(oof, config)).all(axis=1)
    return oof[eligible].copy()


def train_attempt(
    shared, training, cutoff, config, seed, kind, out, identity, deadline
):
    """Write every attempted fit, including partial numerical/time failures."""
    guard(Path("."), additional=30_000_000)
    lineage = mature_training(training, cutoff)
    if len(training) < config["minimum_oof_rows"]:
        raise ValueError("insufficient mature OOF rows")
    rawx = training[config["feature_columns"]].to_numpy(float)
    rawc = context(training, config)
    scaling = Scaling.fit(rawx, rawc)
    x, c = scaling.transform(rawx, rawc)
    model = CorrectionModel(kind, config, seed, x.shape[1], c.shape[1])
    receipt = dict(
        **lineage,
        model=kind,
        seed=int(seed),
        context_hash=digest(rawc.tolist()),
        raw_features_hash=digest(rawx.tolist()),
        scaler=scaling.state(),
    )
    try:
        receipt["optimizer"] = model.fit(
            x,
            c,
            training.oof_base.to_numpy(),
            training.target.to_numpy(),
            deadline=deadline,
        )
        receipt["status"] = "completed"
    except Exception as error:
        receipt.update(
            status="failed",
            error=repr(error),
            trace=getattr(model, "last_trace", []),
            partial_state=model.state(),
        )
        write_json(Path(out) / "fits" / (identity + ".failed.json.xz"), receipt)
        raise
    system = SharedSpecialistSystem(shared, model, scaling, receipt)
    write_json(
        Path(out) / "fits" / (identity + ".json.xz"),
        dict(receipt=receipt, state=system.state()),
    )
    return system


def batch_predictions(system, frame, base):
    base = np.asarray(base, float)
    context_valid = np.isfinite(context(frame, system.correction.config)).all(axis=1)
    values = base.copy()
    details = {"fallback": ~context_valid, "clipped": np.zeros(len(frame), bool)}
    if system.correction.kind != "B4":
        details.update(
            gate=np.zeros((len(frame), 3)), heads=np.full((len(frame), 3), np.nan)
        )
    if context_valid.any():
        values[context_valid], sub = system.predict_dense(
            frame.loc[context_valid], base[context_valid]
        )
        details["clipped"][context_valid] = sub["clipped"]
        for key in ["gate", "heads"]:
            if key in details:
                details[key][context_valid] = sub[key]
    return values, details


def resource_receipt(start, cpu, root):
    import resource
    import sys

    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return dict(
        seconds=time.monotonic() - start,
        cpu_seconds=time.process_time() - cpu,
        peak_rss_bytes=int(rss if sys.platform == "darwin" else rss * 1024),
        storage=guard(root),
        market_requests=0,
        usd=0,
    )
