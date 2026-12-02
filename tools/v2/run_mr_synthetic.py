"""Execute the fixed 48-case mechanism study with complete compact evidence."""

import argparse
import json
from pathlib import Path
import sys
import time
import subprocess
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from trading_agents.v2.cross_asset.models import qlike, normalized_qlike  # noqa: E402
from trading_agents.v2.cross_asset.panel import DAY  # noqa: E402
from trading_agents.v2.cross_asset.runner import offline  # noqa: E402
from trading_agents.v2.moe_research.synthetic import generate  # noqa: E402
from trading_agents.v2.moe_research.system import SharedExpert  # noqa: E402
from trading_agents.v2.moe_research.study import (  # noqa: E402
    prequential,
    residual_prefix,
    train_attempt,
    batch_predictions,
    write_json,
    resource_receipt,
)  # noqa: E402
from trading_agents.v2.moe_research.features import context  # noqa: E402
from trading_agents.v2.moe_research.integration import offline_demo  # noqa: E402
from trading_agents.v2.moe_research.resources import guard  # noqa: E402

ACTIVE_RUN = None


def main():
    global ACTIVE_RUN
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=".evidence/mr-synthetic-001")
    parser.add_argument("--artifact", default="artifacts/v2/mr-synthetic-001")
    args = parser.parse_args()
    out, artifact = Path(args.output), Path(args.artifact)
    if out.exists():
        raise ValueError("new exclusive run directory required")
    config = json.loads(Path("configs/v2/mr_frozen.json").read_text())
    guard(ROOT, additional=70_000_000)
    offline()
    start, cpu = time.monotonic(), time.process_time()
    deadline = start + 2700
    out.mkdir(parents=True)
    ACTIVE_RUN = dict(output=str(out), start=start, cpu=cpu)
    write_json(
        out / "run.json",
        dict(
            source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"])
            .decode()
            .strip(),
            protocol=config["version"],
            phase="synthetic",
            source="committed generator and fixed seed list",
        ),
    )
    summaries = []
    demonstration = None
    spec = config["synthetic"]
    write_json(out / "config.json", config)
    for family in spec["families"]:
        for seed in spec["seeds"]:
            case = f"{family}-{seed}"
            rows = generate(family, seed, config)
            rows.to_parquet(out / (case + "-inputs.parquet"), index=False)
            cutoffs = [
                (t + 1) * DAY
                for t in range(0, spec["origins"] + 1, spec["refit_every"])
            ]
            oof, folds = prequential(rows, cutoffs, deadline=deadline)
            oof.to_parquet(out / (case + "-oof.parquet"), index=False)
            write_json(out / (case + "-folds.json.xz"), folds)
            outputs = []
            fit_seconds = 0.0
            sparse_seconds, dense_seconds = 0.0, 0.0
            for t in range(spec["warmup"], spec["origins"], spec["refit_every"]):
                cutoff = (t + 1) * DAY
                train = residual_prefix(oof, cutoff, config)
                shared = SharedExpert.train(rows[rows.maturity.lt(cutoff)], cutoff)
                evaluate = rows[rows.day.between(t, t + spec["refit_every"] - 1)].copy()
                base = shared.predict(evaluate)
                evaluate["B2"] = base
                evaluate["shared_parameters"] = len(shared.fit.coefficients)
                for kind in ["B4", "B5", "MR-S"]:
                    values = []
                    for fit_seed in config["fit_seeds"]:
                        identity = f"{case}-{t}-{kind}-{fit_seed}"
                        before = time.perf_counter()
                        model = train_attempt(
                            shared,
                            train,
                            cutoff,
                            config,
                            fit_seed,
                            kind,
                            out,
                            identity,
                            deadline,
                        )
                        fit_seconds += time.perf_counter() - before
                        prediction, details = batch_predictions(model, evaluate, base)
                        evaluate[f"{kind}_{fit_seed}"] = prediction
                        evaluate[f"{kind}_{fit_seed}_fit"] = identity
                        evaluate[f"{kind}_{fit_seed}_clips"] = details["clipped"]
                        evaluate[f"{kind}_{fit_seed}_fallback"] = details["fallback"]
                        values.append(prediction)
                        if kind == "MR-S":
                            for h in range(3):
                                evaluate[f"gate{h}_{fit_seed}"] = details["gate"][:, h]
                                evaluate[f"head{h}_{fit_seed}"] = np.clip(
                                    base * np.exp(details["heads"][:, h]),
                                    *config["variance_bounds"],
                                )
                            # Genuine pre-compute top-1 sensitivity; use common transformed features.
                            x, c = model.scaling.transform(
                                evaluate[config["feature_columns"]].to_numpy(),
                                context(evaluate, config),
                            )
                            sparse = []
                            requested = []
                            actual = []
                            dense = []
                            for j in range(len(evaluate)):
                                before = time.perf_counter()
                                sr = model.correction.infer_one(
                                    lambda j=j: float(base[j]),
                                    c[j],
                                    lambda h, j=j: x[j],
                                    mode="top1",
                                )
                                sparse_seconds += time.perf_counter() - before
                                before = time.perf_counter()
                                dr = model.correction.infer_one(
                                    lambda j=j: float(base[j]),
                                    c[j],
                                    lambda h, j=j: x[j],
                                    mode="soft",
                                )
                                dense_seconds += time.perf_counter() - before
                                if len(sr["actual"]) > 1:
                                    raise AssertionError("sparse execution failed")
                                sparse.append(sr["variance"])
                                dense.append(dr["variance"])
                                requested.append(len(sr["requested"]))
                                actual.append(len(sr["actual"]))
                            np.testing.assert_allclose(
                                dense, prediction, rtol=2e-14, atol=0
                            )
                            evaluate[f"top1_{fit_seed}"] = sparse
                            evaluate[f"top1_requested_{fit_seed}"] = requested
                            evaluate[f"top1_actual_{fit_seed}"] = actual
                            if demonstration is None:
                                demo_origin = evaluate.loc[
                                    evaluate.origin > cutoff, "origin"
                                ].min()
                                demonstration = offline_demo(
                                    model,
                                    evaluate[evaluate.origin.eq(demo_origin)],
                                )
                                write_json(
                                    out / "integrated-demo.json.xz", demonstration
                                )
                    evaluate[kind] = np.mean(values, axis=0)
                evaluate["top1"] = evaluate[
                    [f"top1_{s}" for s in config["fit_seeds"]]
                ].mean(axis=1)
                outputs.append(evaluate)
            predictions = pd.concat(outputs, ignore_index=True)
            predictions.to_parquet(out / (case + "-predictions.parquet"), index=False)
            result = dict(
                family=family,
                seed=seed,
                rows=len(predictions),
                dates=int(predictions.origin.nunique()),
                fit_seconds=fit_seconds,
                sparse_dispatch_seconds=sparse_seconds,
                dense_dispatch_seconds=dense_seconds,
                losses={
                    k: float(qlike(predictions[k], predictions.target).mean())
                    for k in ["B2", "B4", "B5", "MR-S", "top1", "oracle_variance"]
                },
                normalized={
                    k: float(
                        normalized_qlike(
                            predictions[k].to_numpy(), predictions.target.to_numpy()
                        ).mean()
                    )
                    for k in ["B2", "B4", "B5", "MR-S", "top1", "oracle_variance"]
                },
                top1_actual_calls=int(
                    predictions[[f"top1_actual_{s}" for s in config["fit_seeds"]]]
                    .sum()
                    .sum()
                ),
                soft_actual_calls=int(
                    sum(
                        (~predictions[f"MR-S_{s}_fallback"]).sum() * 3
                        for s in config["fit_seeds"]
                    )
                ),
                utilization={
                    str(s): [
                        float(predictions[f"gate{h}_{s}"].mean()) for h in range(3)
                    ]
                    for s in config["fit_seeds"]
                },
                conditional_head_losses={
                    str(r): {
                        str(s): [
                            float(
                                qlike(
                                    g.loc[
                                        np.isfinite(g[f"head{h}_{s}"]), f"head{h}_{s}"
                                    ],
                                    g.loc[np.isfinite(g[f"head{h}_{s}"]), "target"],
                                ).mean()
                            )
                            for h in range(3)
                        ]
                        for s in config["fit_seeds"]
                    }
                    for r, g in predictions.groupby("true_regime")
                },
            )
            summaries.append(result)
            write_json(artifact / (case + ".json"), result)
            print(
                json.dumps(
                    dict(
                        case=case,
                        MR_minus_shared=result["losses"]["MR-S"]
                        - result["losses"]["B2"],
                        seconds=time.monotonic() - start,
                    )
                ),
                flush=True,
            )
            guard(ROOT, additional=30_000_000)
    positive = [r for r in summaries if r["family"] == "separable"]
    learned = sum(r["losses"]["MR-S"] < r["losses"]["B2"] for r in positive)
    summary = dict(
        cases=summaries,
        positive_control_successes=learned,
        positive_control_required=spec["positive_success_seeds"],
        positive_control_passed=learned >= spec["positive_success_seeds"],
        model_seeds=config["fit_seeds"],
        model_seed_selection="none; equal variance mean",
        sparse_training=False,
        sparse_measurement="dispatch and residual evaluation only; shared computation and preprocessing common, full phase resource separately measured",
        integrated_demo=dict(
            metrics=demonstration["metrics"],
            cashbook_error=demonstration["independent_cashbook_error"],
            default_unchanged=demonstration["default_registry_unchanged"],
        ),
        resources=resource_receipt(start, cpu, ROOT),
    )
    write_json(artifact / "summary.json", summary)
    print(
        json.dumps(
            dict(
                completed=len(summaries),
                positive_control_passed=summary["positive_control_passed"],
                seconds=summary["resources"]["seconds"],
            )
        ),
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
