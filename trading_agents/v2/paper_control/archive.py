"""Restore existing models and features; fitting is deliberately absent."""

import hashlib
import json
import lzma
from pathlib import Path

import numpy as np
import pandas as pd

from ..moe_research.system import SharedExpert, SharedSpecialistSystem
from ..provenance import digest
from ..cross_asset.xpr.risk import NativeRiskPanel

START, END = 1735689600000, 1767225600000
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
DAY = 86400000


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_inputs(root):
    manifest = json.loads(
        (root / "artifacts/v2/pc0-freeze-001/inputs.json").read_text()
    )
    for name, row in manifest.items():
        if sha(root / name) != row["sha256"]:
            raise ValueError("changed pinned input: " + name)
    return manifest


def restored_forecasts(root):
    root = Path(root)
    manifest = verify_inputs(root)
    frame = pd.read_parquet(root / ".evidence/mr-market-001/legacy-predictions.parquet")
    frame = (
        frame[frame.origin.between(START, END - 1)]
        .copy()
        .sort_values(["origin", "symbol"])
    )
    if frame.duplicated(["origin", "symbol"]).any() or set(frame.symbol) != set(
        SYMBOLS
    ):
        raise ValueError("duplicate or wrong native contract identity")
    if not (frame.feature_end + 300000 < frame.origin).all():
        raise ValueError("future feature")
    if not (frame.feature_end == frame.origin - 3600000).all():
        raise ValueError("changed one-hour feature lag")
    if not (
        (frame.target_end == frame.origin + DAY)
        & (frame.maturity == frame.target_end + 300000)
    ).all():
        raise ValueError("changed target/maturity clock")
    comparisons, max_error = [], 0.0

    def equal(actual, expected, identity):
        nonlocal max_error
        actual, expected = np.asarray(actual), np.asarray(expected)
        error = float(np.max(np.abs(actual - expected)))
        max_error = max(max_error, error)
        if not np.allclose(actual, expected, rtol=1e-13, atol=1e-14):
            raise ValueError("forecast identity failure " + identity)
        comparisons.append(
            dict(
                id=identity,
                rows=len(actual),
                max_abs_error=error,
                byte_equal=bool(np.array_equal(actual, expected)),
            )
        )

    equal(frame.B0, frame.ewma, "B0_saved_EWMA_state")
    for model, original in [("B1", "V1"), ("B2", "V3"), ("B3", "V4")]:
        for fit_id, group in frame.groupby(original + "_fit"):
            p = root / f".evidence/xv-model-001/fits/{fit_id}.json"
            record = json.loads(p.read_text())
            if digest({"source": record["source_hash"], "fit": record}) != fit_id:
                raise ValueError("XV fit identifier mismatch")
            shared = SharedExpert.restore(record)
            if (
                shared.fit.max_maturity >= shared.fit.cutoff
                or shared.fit.cutoff > group.origin.min()
            ):
                raise ValueError("future shared fit")
            equal(shared.predict(group), group[model], model + ":" + fit_id)
    for kind in ("B4", "B5", "MR-S"):
        for seed in (3701, 3702, 3703):
            column = f"{kind}_{seed}"
            for fit_id, group in frame.groupby(column + "_fit"):
                p = root / f".evidence/mr-market-001/fits/{fit_id}.json.xz"
                record = json.loads(lzma.decompress(p.read_bytes()))
                state, receipt = record["state"], record["receipt"]
                model = SharedSpecialistSystem.restore(state)
                if model.fingerprint != digest(state):
                    raise ValueError("checkpoint state changed")
                if (
                    receipt["seed"] != seed
                    or receipt["model"] != kind
                    or receipt["max_maturity"] >= receipt["cutoff"]
                    or state["max_maturity"] != receipt["max_maturity"]
                    or state["cutoff"] != receipt["cutoff"]
                    or state["train_hash"] != receipt["train_hash"]
                ):
                    raise ValueError("checkpoint receipt identity/clock mismatch")
                equal(model.shared.predict(group), group.B2, fit_id + ":shared")
                predicted = model.predict_dense(group)[0]
                equal(predicted, group[column], fit_id)
                # Future outcomes are evaluator-only, even when in the same frame.
                mutated = group.copy()
                mutated["target"] = mutated.target * 1000 + 17
                equal(
                    model.predict_dense(mutated)[0],
                    predicted,
                    fit_id + ":future_mutation",
                )
        equal(
            frame[[f"{kind}_{s}" for s in (3701, 3702, 3703)]].mean(axis=1),
            frame[kind],
            kind + ":seed_mean",
        )
    return frame, dict(
        input_files=len(manifest),
        input_bytes=sum(v["bytes"] for v in manifest.values()),
        raw_rows=len(frame),
        distinct_dates=int(frame.origin.nunique()),
        max_abs_error=max_error,
        checks=comparisons,
        training_calls=0,
        ewma_basis="loaded causal archived EWMA feature state; no raw-history reconstruction",
    )


def risk_panel(root):
    trades = pd.read_parquet(Path(root) / ".evidence/ef-inputs-001/trades.parquet")
    frame = trades.copy()
    frame["close"] = frame.close.astype(float)
    # These are validity indicators copied from the previously verified normalization,
    # not synthetic volume measurements or a replacement liquidity estimate.
    frame["volume"] = frame.valid.astype(int)
    frame["trades"] = frame.valid.astype(int)
    instruments = json.loads(
        (Path(root) / "artifacts/v2/xv-data-001/instruments.json").read_text()
    )
    return NativeRiskPanel(frame, instruments)
