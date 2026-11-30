"""Audit every M5 compressed record, causal row selection and recomputed metric."""

import argparse
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from trading_agents.v2.contracts import Forecast, Outcome  # noqa: E402
from trading_agents.v2.provenance import digest, file_digest, publish  # noqa: E402
from trading_agents.v2.retention import eligible_rows  # noqa: E402
from trading_agents.v2.synthetic import HOUR  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402


def finite(value):
    if isinstance(value, float) and not np.isfinite(value):
        raise ValueError("nonfinite artifact")
    if isinstance(value, dict):
        for item in value.values():
            finite(item)
    if isinstance(value, list):
        for item in value:
            finite(item)


def routing(row):
    trace = row["trace"]
    y, expert, ctx = (
        np.asarray(trace["outcomes"]),
        np.asarray(trace["expert_predictions"]),
        np.asarray(trace["contexts"]),
    )
    source = np.asarray(trace["source_mask"])
    for name, metric in row["metrics"].items():
        pred = np.asarray(trace["predictions"][name])
        w, obs, active = (
            np.asarray(trace[k][name]) for k in ("weights", "observed", "active")
        )
        assert w.shape == obs.shape == active.shape == (512, 6)
        assert (
            np.all(w[~active] == 0)
            and not np.any(active & ~obs)
            and not np.any(obs & ~source)
        )
        np.testing.assert_allclose(
            w.sum(axis=1), active.any(axis=1).astype(float), atol=1e-12, rtol=0
        )
        np.testing.assert_allclose(pred, np.sum(w * expert, axis=1), atol=1e-15, rtol=0)
        assert np.isclose(
            metric["mse"], np.mean((pred[128:] - y[128:]) ** 2), atol=1e-15, rtol=0
        )
        assert metric["observed_feedback_count"] == int(obs.sum())
        assert metric["trace_sha256"] == digest(
            (pred.tolist(), w.tolist(), obs.tolist(), active.tolist())
        )
        if name in trace["details"]:
            evidence = []
            for t in range(512):
                bucket = int(ctx[t, 1] > 0) + 2 * int(ctx[t, 2] > 0.5)
                for j in np.flatnonzero(obs[t]):
                    forecast_id, outcome_id = f"synthetic-{t}-{j}", f"outcome-{t}"
                    error = float(np.clip((expert[t, j] - y[t]) / 0.02, -1, 1))
                    evidence.append(
                        {
                            "evidence_id": digest(
                                (forecast_id, outcome_id, "two-thresholds-v1")
                            ),
                            "forecast_id": forecast_id,
                            "outcome_id": outcome_id,
                            "expert_id": f"specialist-{j}",
                            "expert_version": "generator-v1",
                            "context_bin": bucket,
                            "scaled_clipped_loss": error * error,
                            "scored_ms": (t + 4) * HOUR + 2,
                            "outcome_available_ms": (t + 4) * HOUR + 1,
                        }
                    )
            snapshot = trace["details"][name]["memory"]
            assert snapshot["evidence_count"] == len(evidence)
            assert snapshot["evidence_sha256"] == digest(evidence)
            assert metric["memory_snapshot_sha256"] == digest(snapshot)
        if name in (
            "fixed",
            "pruned",
            "random",
            "round_robin",
            "archive",
            "memory_archive",
        ):
            assert np.all(active[128:].sum(axis=1) <= 3) and np.all(
                obs[128:].sum(axis=1) <= 4
            )
            assert metric["archive_transition_sha256"] == digest(
                trace["details"][name]["transitions"]
            )
    return {
        "cases": 1,
        "aggregate_predictions": 512 * len(row["metrics"]),
        "source_expert_values": int(source.sum()),
    }


def parameters(row):
    trace = row["trace"]
    outcomes = [Outcome.model_validate_json(json.dumps(r)) for r in trace["outcomes"]]
    total = 0
    for name, metric in row["metrics"].items():
        forecasts = [
            Forecast.model_validate_json(json.dumps(r))
            for r in trace["forecasts"][name]
        ]
        assert len(forecasts) == len(outcomes) == 384
        assert len({r.forecast_id for r in forecasts}) == 384
        values = [f.distribution.mean for f in forecasts]
        assert metric["prediction_sha256"] == digest(values)
        np.testing.assert_array_equal(values, trace["predictions"][name])
        assert np.isclose(
            metric["mse"],
            np.mean(
                [
                    (f.distribution.mean - o.value) ** 2
                    for f, o in zip(forecasts, outcomes)
                ]
            ),
            atol=1e-15,
            rtol=0,
        )
        fits = trace["fit_logs"][name]
        assert metric["fit_log_sha256"] == digest(fits)
        for r in fits:
            assert len(r["rows"]) == len(set(r["rows"])) == 32
            assert set(r["rows"]) <= set(eligible_rows(r["decision_origin"]))
            assert r["version"] == digest(r["parameters"])
        assert len(fits) == (0 if name == "frozen" else 95)
        total += len(forecasts)
    return {"cases": 1, "typed_forecasts": total, "typed_outcomes": len(outcomes)}


def transfer(row):
    assert len(row["attempts"]) == 2
    eligible = 0
    for trial in row["attempts"]:
        if not trial["eligible"]:
            assert trial["reason"] == "fewer than 16 rows in a context bin"
            continue
        eligible += 1
        assert trial["decision_ms"] == (trial["origin"] + 35) * HOUR + 2
        assert trial["evaluation_start"] == trial["origin"] + 36
        assert trial["evaluation_end_exclusive"] == trial["origin"] + 68
        for rows in trial["rows"].values():
            assert 16 <= len(rows) <= 32 and len(rows) == len(set(rows))
            assert set(rows) <= set(eligible_rows(trial["origin"]))
        assert (
            len(trial["validation"]) == 32 and len(trial["protected_validation"]) == 28
        )
        measured = {}
        for key, rows in (
            ("validation_mse", trial["validation"]),
            ("protected_mse", trial["protected_validation"]),
        ):
            assert all(r["available_ms"] < trial["decision_ms"] for r in rows)
            measured[key] = {
                name: float(np.mean([(r[name] - r["outcome"]) ** 2 for r in rows]))
                for name in ("recipient", "candidate")
            }
            assert measured[key] == trial[key]
        expected = (
            measured["validation_mse"]["candidate"]
            <= 0.99 * measured["validation_mse"]["recipient"]
            and measured["protected_mse"]["candidate"]
            <= 1.01 * measured["protected_mse"]["recipient"]
        )
        assert expected == trial["accepted"]
        if not expected:
            assert (
                trial["rollback_exact"]
                and trial["checkpoint_sha256"] == trial["selected_sha256"]
            )
        for name, pred in trial["evaluation_predictions"].items():
            error = float(
                np.mean((np.asarray(pred) - trial["evaluation_outcomes"]) ** 2)
            )
            assert error == trial["evaluation_mse"][name]
        np.testing.assert_array_equal(
            trial["evaluation_predictions"]["gated"],
            trial["evaluation_predictions"]["pool" if expected else "none"],
        )
    return {"cases": 1, "attempts": 2, "eligible_attempts": eligible}


def audit(directories):
    files = []
    for directory in directories:
        directory = directory.resolve()
        manifest = json.loads((directory / "manifest.json").read_text())
        config = json.loads((directory / "config.json").read_text())
        for name, sha in manifest["files"].items():
            assert file_digest(directory / name) == sha
        for path in sorted(directory.glob("*-records.json.gz")):
            raw = gzip.decompress(path.read_bytes())
            records = json.loads(raw)
            finite(records)
            assert len(records) == 12
            assert [r["seed"] for r in records] == config["seeds"]
            counts = {}
            for row in records:
                for key, value in {
                    "routing": routing,
                    "parameters": parameters,
                    "transfer": transfer,
                }[config["study"]](row).items():
                    counts[key] = counts.get(key, 0) + value
            files.append(
                {
                    "path": str(path.relative_to(ROOT)),
                    "sha256": file_digest(path),
                    "compressed_bytes": path.stat().st_size,
                    "decoded_bytes": len(raw),
                    "content": "synthetic forecasts, coefficients, routing weights, outcomes and simulated learning evidence only",
                    "fully_parsed": True,
                    "checks": counts,
                }
            )
    return {
        "files": files,
        "all_checks_passed": True,
        "compressed_bytes": sum(r["compressed_bytes"] for r in files),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        result = audit(args.directories)
        publish(args.output.parent, args.output.name, result)
        print(
            json.dumps(
                {
                    "files": len(result["files"]),
                    "bytes": result["compressed_bytes"],
                    "passed": True,
                }
            )
        )
