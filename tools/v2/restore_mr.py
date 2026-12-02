"""Complete verified streaming restore and saved-state reproduction, offline only."""

import argparse
from decimal import Decimal
import io
import json
import lzma
from pathlib import Path
import sys
import tarfile
import time
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from tools.v2.evidence_archive import verify  # noqa: E402
from trading_agents.v2.cross_asset.runner import offline  # noqa: E402
from trading_agents.v2.moe_research.features import context, mature_training  # noqa: E402
from trading_agents.v2.moe_research.integration import offline_demo  # noqa: E402
from trading_agents.v2.moe_research.model import CorrectionModel  # noqa: E402
from trading_agents.v2.moe_research.study import (  # noqa: E402
    batch_predictions,
    residual_prefix,
    write_json,
)
from trading_agents.v2.moe_research.synthetic import generate  # noqa: E402
from trading_agents.v2.moe_research.system import SharedSpecialistSystem  # noqa: E402
from trading_agents.v2.provenance import canonical, digest, file_digest  # noqa: E402


def restore_source(archive, manifest, destination):
    result = verify(archive, manifest, max_bytes=100_000_000)
    if destination.exists() or any(
        p.is_symlink() for p in (destination, *destination.parents)
    ):
        raise ValueError("exclusive ordinary restore directory required")
    destination.mkdir(parents=True)
    size = count = 0
    with tarfile.open(archive, "r:gz") as bundle:
        for member in bundle:
            if member.name.startswith(("trading_agents/", "tools/", "configs/")):
                size += member.size
                if size > 3_000_000:
                    raise BufferError("persisted source restore cap")
                p = destination / member.name
                p.parent.mkdir(parents=True, exist_ok=True)
                with p.open("xb") as target:
                    target.write(bundle.extractfile(member).read())
                count += 1
    return dict(
        **result,
        persisted_source_files=count,
        persisted_source_bytes=size,
        mode="all members verified and restored in memory; source/config freshly persisted",
    )


def without_timing(value):
    if isinstance(value, dict):
        return {
            k: without_timing(v)
            for k, v in value.items()
            if k not in {"seconds", "inference_seconds"}
        }
    if isinstance(value, list):
        return [without_timing(v) for v in value]
    return value


def reproduce(archive, manifest):
    offline()
    start = time.monotonic()
    verification = verify(archive, manifest, max_bytes=100_000_000)
    with tarfile.open(archive, "r:gz") as bundle:
        members = {m.name: bundle.extractfile(m).read() for m in bundle}
    # Imported implementation must be the fresh source restored from this bundle.
    import trading_agents.v2.moe_research.system as implementation

    relative = Path(implementation.__file__).relative_to(ROOT).as_posix()
    assert Path(implementation.__file__).read_bytes() == members[relative]
    config = json.loads(members["configs/v2/mr_frozen.json"])
    count = prediction_count = sparse_rows = failed_attempt_states = 0
    maximum_error = 0.0
    retrained = []
    covered = set()
    datasets = []
    for name in sorted(members):
        if name.startswith(".evidence/mr-synthetic-002/") and name.endswith(
            "-predictions.parquet"
        ):
            datasets.append((name, "synthetic"))
        elif name in {
            f".evidence/mr-market-001/{s}-predictions.parquet"
            for s in ["cross", "legacy"]
        }:
            datasets.append((name, Path(name).name.split("-")[0]))
    for name, scope in datasets:
        frame = pd.read_parquet(io.BytesIO(members[name]))
        stem = name.removesuffix("-predictions.parquet")
        oof = pd.read_parquet(io.BytesIO(members[stem + "-oof.parquet"]))
        if scope == "synthetic":
            family, seed = Path(stem).name.rsplit("-", 1)
            original = pd.read_parquet(io.BytesIO(members[stem + "-inputs.parquet"]))
            pd.testing.assert_frame_equal(generate(family, int(seed), config), original)
        training_cache = {}
        for kind in ["B4", "B5", "MR-S"]:
            for seed in config["fit_seeds"]:
                column = f"{kind}_{seed}"
                for identity, rows in frame.groupby(column + "_fit", sort=True):
                    if not identity:
                        assert rows[column].isna().all()
                        continue
                    key = str(Path(name).parent / "fits" / (identity + ".json.xz"))
                    saved = json.loads(lzma.decompress(members[key]))
                    state, receipt = saved["state"], saved["receipt"]
                    system = SharedSpecialistSystem.restore(state)
                    assert canonical(system.state()) == canonical(state)
                    assert (
                        system.correction.fingerprint
                        == receipt["optimizer"]["checkpoint"]
                    )
                    cutoff = receipt["cutoff"]
                    if cutoff not in training_cache:
                        training = residual_prefix(oof, cutoff, config)
                        training_cache[cutoff] = (
                            training,
                            mature_training(training, cutoff),
                        )
                    training, lineage = training_cache[cutoff]
                    for k, v in lineage.items():
                        assert v == receipt[k], (identity, k)
                    assert (
                        digest(context(training, config).tolist())
                        == receipt["context_hash"]
                    )
                    assert (
                        digest(
                            training[config["feature_columns"]].to_numpy(float).tolist()
                        )
                        == receipt["raw_features_hash"]
                    )
                    base = system.shared.predict(rows)
                    np.testing.assert_allclose(base, rows.B2, rtol=1e-14, atol=0)
                    values, details = batch_predictions(system, rows, base)
                    np.testing.assert_allclose(values, rows[column], rtol=2e-14, atol=0)
                    maximum_error = max(
                        maximum_error,
                        float(np.max(np.abs(values - rows[column].to_numpy()))),
                    )
                    if kind == "MR-S":
                        for h in range(3):
                            np.testing.assert_allclose(
                                details["gate"][:, h],
                                rows[f"gate{h}_{seed}"],
                                rtol=2e-14,
                                atol=0,
                                equal_nan=True,
                            )
                            standalone = np.clip(
                                base * np.exp(details["heads"][:, h]),
                                *config["variance_bounds"],
                            )
                            np.testing.assert_allclose(
                                standalone,
                                rows[f"head{h}_{seed}"],
                                rtol=2e-14,
                                atol=0,
                                equal_nan=True,
                            )
                        if scope == "synthetic":
                            x, c = system.scaling.transform(
                                rows[config["feature_columns"]].to_numpy(),
                                context(rows, config),
                            )
                            sparse = []
                            for j in range(len(rows)):
                                result = system.correction.infer_one(
                                    lambda j=j: float(base[j]),
                                    c[j],
                                    lambda h, j=j: x[j],
                                    mode="top1",
                                )
                                assert (
                                    len(result["actual"])
                                    == rows[f"top1_actual_{seed}"].iloc[j]
                                )
                                sparse.append(result["variance"])
                            np.testing.assert_allclose(
                                sparse, rows[f"top1_{seed}"], rtol=2e-14, atol=0
                            )
                            sparse_rows += len(rows)
                    # Fixed first fit for each model in each of three scopes, not a selected winner.
                    if (scope, kind) not in covered:
                        fresh = CorrectionModel(kind, config, seed)
                        x, c = system.scaling.transform(
                            training[config["feature_columns"]].to_numpy(),
                            context(training, config),
                        )
                        fresh.fit(
                            x,
                            c,
                            training.oof_base.to_numpy(),
                            training.target.to_numpy(),
                            deadline=start + 2700,
                        )
                        assert canonical(fresh.state()) == canonical(
                            system.correction.state()
                        )
                        retrained.append(
                            dict(
                                scope=scope,
                                model=kind,
                                fit=identity,
                                exact_parameter_and_optimizer_state=True,
                            )
                        )
                        covered.add((scope, kind))
                    count += 1
                    prediction_count += len(rows)
        print(json.dumps(dict(reproduced=Path(stem).name, fits=count)), flush=True)
        if time.monotonic() - start > 2700:
            raise TimeoutError("restore reproduction phase")
    # Preserve/verify even completed fits from the failed first attempt.
    for name in sorted(members):
        if name.startswith(".evidence/mr-synthetic-001/fits/"):
            saved = json.loads(lzma.decompress(members[name]))
            assert canonical(
                SharedSpecialistSystem.restore(saved["state"]).state()
            ) == canonical(saved["state"])
            failed_attempt_states += 1
    demo_key = ".evidence/mr-synthetic-002/fits/separable-7300-128-MR-S-3701.json.xz"
    demo_system = SharedSpecialistSystem.restore(
        json.loads(lzma.decompress(members[demo_key]))["state"]
    )
    rows = pd.read_parquet(
        io.BytesIO(members[".evidence/mr-synthetic-002/separable-7300-inputs.parquet"])
    )
    origin = rows.loc[rows.origin.gt(demo_system.receipt["cutoff"]), "origin"].min()
    demo = offline_demo(demo_system, rows[rows.origin.eq(origin)])
    prior = json.loads(
        lzma.decompress(members[".evidence/mr-synthetic-002/integrated-demo.json.xz"])
    )
    for key in ["metrics", "decision", "mature_feedback"]:
        assert canonical(without_timing(demo[key])) == canonical(
            without_timing(prior[key])
        )
    assert (
        demo["pipeline_checkpoint"]["engine"]["account"]
        == prior["pipeline_checkpoint"]["engine"]["account"]
    )
    assert Decimal(str(demo["independent_cashbook_error"])) == 0
    return dict(
        verification=verification,
        datasets=len(datasets),
        fits=count,
        failed_attempt_states=failed_attempt_states,
        dense_prediction_rows=prediction_count,
        sparse_prediction_rows=sparse_rows,
        maximum_absolute_prediction_difference=maximum_error,
        exact_retrains=retrained,
        demo_metrics=demo["metrics"],
        demo_cashbook_error=demo["independent_cashbook_error"],
        restored_source=str(ROOT),
        reproducer_sha256=file_digest(__file__),
        seconds=time.monotonic() - start,
        live_or_test_transport=False,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["source", "reproduce"])
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    start = time.monotonic()
    try:
        result = (
            restore_source(args.archive, args.manifest, args.destination)
            if args.mode == "source"
            else reproduce(args.archive, args.manifest)
        )
    except Exception:
        write_json(
            args.output,
            dict(
                status="failed",
                seconds=time.monotonic() - start,
                traceback=traceback.format_exc(),
            ),
        )
        raise
    write_json(args.output, result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
