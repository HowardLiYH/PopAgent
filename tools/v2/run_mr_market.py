"""One frozen, exploratory market study; no market requests or portfolio efficacy."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from trading_agents.v2.provenance import digest, file_digest  # noqa: E402
from trading_agents.v2.cross_asset.runner import offline  # noqa: E402
from trading_agents.v2.moe_research.system import SharedExpert  # noqa: E402
from trading_agents.v2.moe_research.study import (  # noqa: E402
    monthly_cutoffs,
    prequential,
    residual_prefix,
    train_attempt,
    batch_predictions,
    write_json,
    resource_receipt,
)
from trading_agents.v2.moe_research.resources import guard  # noqa: E402

ACTIVE_RUN = None


def main():
    global ACTIVE_RUN
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=".evidence/mr-market-001")
    parser.add_argument("--artifact", default="artifacts/v2/mr-market-001")
    parser.add_argument(
        "--synthetic-summary", default="artifacts/v2/mr-synthetic-002/summary.json"
    )
    args = parser.parse_args()
    if not json.loads(Path(args.synthetic_summary).read_text())[
        "positive_control_passed"
    ]:
        raise ValueError("positive-control learning gate failed; no market fitting")
    config = json.loads(Path("configs/v2/mr_frozen.json").read_text())
    inputs = json.loads(Path("artifacts/v2/mr0-freeze-001/inputs.json").read_text())
    for name, record in inputs.items():
        if file_digest(name) != record["sha256"]:
            raise ValueError("pinned input changed: " + name)
    guard(ROOT, additional=40_000_000)
    out, artifact = Path(args.output), Path(args.artifact)
    if out.exists():
        raise ValueError("new exclusive run directory required")
    out.mkdir(parents=True)
    start, cpu = time.monotonic(), time.process_time()
    ACTIVE_RUN = dict(output=str(out), start=start, cpu=cpu)
    deadline = start + 2700
    offline()
    write_json(
        out / "run.json",
        dict(
            source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"])
            .decode()
            .strip(),
            config=config,
            inputs=inputs,
            synthetic_gate=file_digest(args.synthetic_summary),
        ),
    )
    daily = pd.read_parquet(".evidence/xv-model-001/daily_examples.parquet")
    availability = []
    shared_sources = {}
    summaries = []
    for scope in ["cross", "legacy"]:
        archived = pd.read_parquet(f".evidence/xv-model-001/{scope}.parquet")
        frame = daily[daily.origin.le(archived.origin.max())].copy()
        if scope == "legacy":
            frame = frame[frame.symbol.isin(["BTCUSDT", "ETHUSDT", "SOLUSDT"])]
        oof, folds = prequential(frame, monthly_cutoffs(frame), deadline=deadline)
        oof.to_parquet(out / (scope + "-oof.parquet"), index=False)
        write_json(out / (scope + "-folds.json.xz"), folds)
        result = archived.copy()
        result["scope"] = scope
        for baseline, original in [
            ("B0", "V0ewma"),
            ("B1", "V1"),
            ("B2", "V3"),
            ("B3", "V4"),
        ]:
            result[baseline] = result[original]
        for kind in ["B4", "B5", "MR-S"]:
            for seed in config["fit_seeds"]:
                result[f"{kind}_{seed}"] = np.nan
                result[f"{kind}_{seed}_fit"] = ""
                result[f"{kind}_{seed}_clipped"] = False
        for seed in config["fit_seeds"]:
            for h in range(3):
                result[f"gate{h}_{seed}"] = np.nan
                result[f"head{h}_{seed}"] = np.nan
        fit_count = 0
        for cutoff, evaluate in result.groupby("fit_cutoff", sort=True):
            train = residual_prefix(oof, cutoff, config)
            available = evaluate.feature_valid & np.isfinite(evaluate.B2)
            eligible = evaluate[available]
            key_values = eligible.V3_fit.unique()
            for kind in ["B4", "B5", "MR-S"]:
                availability.append(
                    dict(
                        scope=scope,
                        cutoff=int(cutoff),
                        model=kind,
                        candidate_origins=len(evaluate),
                        eligible_origins=len(eligible),
                        oof_rows=len(train),
                        raw_mature_rows=int(
                            (
                                frame.feature_valid
                                & frame.target_valid
                                & frame.maturity.lt(cutoff)
                            ).sum()
                        ),
                        fitted=len(train) >= config["minimum_oof_rows"]
                        and len(eligible) > 0,
                        seeds=config["fit_seeds"],
                    )
                )
            if len(train) < config["minimum_oof_rows"] or not len(eligible):
                continue
            if len(key_values) != 1:
                raise ValueError("ambiguous shared checkpoint")
            key = str(key_values[0])
            path = Path(".evidence/xv-model-001/fits", key + ".json")
            record = json.loads(path.read_text())
            if digest(dict(source=record["source_hash"], fit=record)) != key:
                raise ValueError("shared checkpoint identity mismatch")
            shared_sources[str(path)] = file_digest(path)
            shared = SharedExpert.restore(record)
            np.testing.assert_allclose(
                shared.predict(eligible), eligible.B2.to_numpy(), rtol=1e-14, atol=0
            )
            if shared.fit.cutoff != cutoff:
                raise ValueError("shared cutoff mismatch")
            for kind in ["B4", "B5", "MR-S"]:
                for seed in config["fit_seeds"]:
                    identity = f"{scope}-{int(cutoff)}-{kind}-{seed}"
                    system = train_attempt(
                        shared,
                        train,
                        cutoff,
                        config,
                        seed,
                        kind,
                        out,
                        identity,
                        deadline,
                    )
                    before = time.perf_counter()
                    values, details = batch_predictions(
                        system, eligible, eligible.B2.to_numpy()
                    )
                    duration = time.perf_counter() - before
                    result.loc[eligible.index, f"{kind}_{seed}"] = values
                    result.loc[eligible.index, f"{kind}_{seed}_fit"] = identity
                    result.loc[eligible.index, f"{kind}_{seed}_clipped"] = details[
                        "clipped"
                    ]
                    result.loc[
                        eligible.index, f"{kind}_{seed}_inference_seconds_per_row"
                    ] = duration / len(eligible)
                    if kind == "MR-S":
                        for h in range(3):
                            result.loc[eligible.index, f"gate{h}_{seed}"] = details[
                                "gate"
                            ][:, h]
                            result.loc[eligible.index, f"head{h}_{seed}"] = np.clip(
                                eligible.B2.to_numpy() * np.exp(details["heads"][:, h]),
                                *config["variance_bounds"],
                            )
                    fit_count += 1
            print(
                json.dumps(
                    dict(
                        scope=scope,
                        cutoff=int(cutoff),
                        oof_rows=len(train),
                        predicted=len(eligible),
                        fits=fit_count,
                        seconds=time.monotonic() - start,
                    )
                ),
                flush=True,
            )
            guard(ROOT, additional=30_000_000)
        for kind in ["B4", "B5", "MR-S"]:
            cols = [f"{kind}_{seed}" for seed in config["fit_seeds"]]
            result[kind] = (
                result[cols].mean(axis=1).where(np.isfinite(result[cols]).all(axis=1))
            )
        models = ["B0", "B1", "B2", "B3", "B4", "B5", "MR-S"]
        result["common_mask"] = result.target_valid & np.isfinite(result[models]).all(
            axis=1
        )
        result.to_parquet(out / (scope + "-predictions.parquet"), index=False)
        summaries.append(
            dict(
                scope=scope,
                origins=len(result),
                common_rows=int(result.common_mask.sum()),
                common_dates=int(result.loc[result.common_mask, "origin"].nunique()),
                fits=fit_count,
                oof_folds=len(folds),
                oof_available=int(np.isfinite(oof.oof_base).sum()),
            )
        )
    write_json(out / "availability.json.xz", availability)
    write_json(out / "shared_sources.json", shared_sources)
    write_json(
        artifact / "run.json",
        dict(
            scopes=summaries,
            resources=resource_receipt(start, cpu, ROOT),
            model_seeds=config["fit_seeds"],
            model_seed_selection="none; equal variance mean",
            default_activation=False,
        ),
    )
    print(
        json.dumps(dict(completed=summaries, seconds=time.monotonic() - start)),
        flush=True,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        if ACTIVE_RUN:
            write_json(
                Path(ACTIVE_RUN["output"]) / "failure.json",
                dict(
                    traceback=traceback.format_exc(),
                    elapsed_seconds=time.monotonic() - ACTIVE_RUN["start"],
                    cpu_seconds=time.process_time() - ACTIVE_RUN["cpu"],
                    retained=True,
                ),
            )
        raise
