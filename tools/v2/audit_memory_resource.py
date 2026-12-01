"""Audit saved memory traces, resource arithmetic and frozen-source reproduction.

Reproduction timing is deliberately excluded from the original resource study.
"""

import argparse
import gzip
import json
import math
from pathlib import Path
import re
import statistics
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import digest, file_digest, publish  # noqa: E402
from trading_agents.v2.synthetic import (  # noqa: E402
    FAMILIES,
    generate,
    forecasts_at,
    outcome_at,
)
from tools.v2.run_memory_resource import (  # noqa: E402
    CONDITIONS,
    METHODS,
    SEEDS,
    REPEATS,
    analyze,
    execute,
    transform,
)

PHASES = {"construct", "warmup", "evaluation", "drain", "export_hashing"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def close(a, b, reason):
    require(math.isfinite(a) and math.isfinite(b), reason)
    require(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15), reason)


def audit_record(record, case_index):
    """Recalculate losses and CPU summaries without the experiment's reducers."""
    row = record["summary"]
    require(set(row["methods"]) == set(METHODS), "method coverage")
    require(row["all_five_repeats_identical"], "repeat declaration")
    require(row["exact_original_fast_equivalence"], "equivalence declaration")
    arrays = {
        "contexts": (512, 3),
        "expert_predictions": (512, 6),
        "outcomes": (512,),
        "mask": (512, 6),
        "regimes_evaluation_only": (512,),
    }
    for name, shape in arrays.items():
        value = np.asarray(record[name])
        require(value.shape == shape and np.isfinite(value).all(), name)
    mask = np.asarray(record["mask"])
    require(mask.dtype == bool, "boolean availability required")
    require(set(record["traces"]) == set(METHODS) - {"fast_memory"}, "traces")
    require(record["fast_memory_trace_reference"] == "memory", "trace reference")
    require(
        record["fast_memory_trace_sha256"] == digest(record["traces"]["memory"]),
        "referenced trace hash",
    )
    for method in METHODS:
        saved = row["methods"][method]
        trace = record["traces"]["memory" if method == "fast_memory" else method]
        require(np.asarray(trace).shape == (512, 7), "trace shape")
        require(np.isfinite(trace).all(), "finite trace")
        identities = saved["identities"]
        require(digest(trace) == identities["trace_sha256"], "trace hash")
        require(identities["feedback_count"] == 512, "complete feedback")
        require(identities["pending_count"] == 0, "feedback drain")
        errors, recurrence = [], []
        for t, (prediction, *weights) in enumerate(trace):
            require(all(0 <= w <= 1 for w in weights), "convex weights")
            require(
                all(w == 0 for w, present in zip(weights, mask[t]) if not present),
                "unavailable expert has weight",
            )
            close(math.fsum(weights), float(mask[t].any()), "weight normalization")
            expected = math.fsum(
                w * p for w, p in zip(weights, record["expert_predictions"][t])
            )
            close(prediction, expected, "prediction differs from weighted experts")
            if t >= 128:
                error = (prediction - record["outcomes"][t]) ** 2
                errors.append(error)
                if record["regimes_evaluation_only"][t] == 0:
                    recurrence.append(error)
        require(bool(recurrence), "recurrence observations")
        close(saved["metrics"]["mse"], math.fsum(errors) / len(errors), "MSE")
        close(
            saved["metrics"]["recurrence_mse"],
            math.fsum(recurrence) / len(recurrence),
            "recurrence MSE",
        )
        timings = saved["timings"]
        require(len(timings) == REPEATS, "five CPU repeats required")
        for repeat, timing in enumerate(timings):
            require(timing["repeat"] == repeat, "repeat order")
            require(
                timing["position_in_order"]
                == (METHODS.index(method) - case_index - repeat) % len(METHODS),
                "cyclic method order",
            )
            require(set(timing["cpu_phases"]) == PHASES, "all CPU phases included")
            require(
                all(math.isfinite(v) and v >= 0 for v in timing["cpu_phases"].values()),
                "nonnegative finite phase CPU",
            )
            close(
                timing["total_cpu_seconds"],
                math.fsum(timing["cpu_phases"].values()),
                "total CPU",
            )
            require(timing["total_cpu_seconds"] > 0, "positive CPU reference")
        close(
            saved["median_cpu_seconds"],
            statistics.median(t["total_cpu_seconds"] for t in timings),
            "median CPU",
        )
    for key in ("identities", "metrics"):
        require(
            row["methods"]["memory"][key] == row["methods"]["fast_memory"][key], key
        )


def audit(directory, output):
    require(not output.exists(), "new audit output required")
    manifest = json.loads((directory / "manifest.json").read_text())
    expected_files = set(manifest["files"]) | {"manifest.json"}
    require({p.name for p in directory.iterdir()} == expected_files, "file coverage")
    receipts = []
    secret_pattern = re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
        r"\b(?:ghp_|github_pat_|sk-proj-)[A-Za-z0-9_]{16,}"
    )
    for name in sorted(expected_files):
        path = directory / name
        require(path.is_file() and not path.is_symlink(), "ordinary public file")
        sha = file_digest(path)
        if name != "manifest.json":
            require(sha == manifest["files"][name], f"hash mismatch: {name}")
        raw = path.read_bytes()
        decoded = gzip.decompress(raw) if name.endswith(".gz") else raw
        text = decoded.decode()
        require(not secret_pattern.search(text), "credential pattern requires review")
        if name.endswith((".json", ".json.gz")):
            json.loads(text)
        receipts.append(
            {
                "file": name,
                "bytes": len(raw),
                "decoded_bytes": len(decoded),
                "sha256": sha,
            }
        )
    config = json.loads((directory / "config.json").read_text())
    for key, value in (
        ("families", list(FAMILIES)),
        ("seeds", list(SEEDS)),
        ("methods", list(METHODS)),
        ("conditions", list(CONDITIONS)),
        ("repeats", REPEATS),
    ):
        require(config[key] == value, f"frozen {key}")
    protocol = ROOT / "docs/v2/M5_MEMORY_RESOURCE_PROTOCOL.md"
    require(file_digest(protocol) == config["protocol_sha256"], "frozen protocol")
    require(
        file_digest(directory / "protocol.md") == file_digest(protocol), "protocol copy"
    )
    source = json.loads((directory / "source_snapshot.json").read_text())
    for name, text in source.items():
        require(name.startswith(("tools/v2/", "trading_agents/v2/")), "source path")
        require(".." not in Path(name).parts, "source traversal")
        require((ROOT / name).read_text() == text, f"frozen source: {name}")
    rows = json.loads((directory / "summary.json").read_text())
    expected = [(f, s, c) for f in FAMILIES for s in SEEDS for c in CONDITIONS]
    require(len(rows) == len(expected) == manifest["cases"] == 384, "case count")
    require(manifest["complete_repeats"] == 7680, "repeat count")
    require(
        manifest["network_requests"] == manifest["external_cost_usd"] == 0,
        "offline cost",
    )
    for index, (row, key) in enumerate(zip(rows, expected)):
        family, seed, condition = key
        require((row["family"], row["seed"], row["condition"]) == key, "case order")
        path = directory / f"{family}-{seed}-{condition}.json.gz"
        record = json.loads(gzip.decompress(path.read_bytes()))
        require(record["summary"] == row, "summary/export equality")
        audit_record(record, index)
        stream = transform(generate(seed, family), condition, seed)
        for name, values in (
            ("contexts", stream.contexts),
            ("expert_predictions", stream.predictions),
            ("outcomes", stream.outcomes),
            ("mask", stream.mask),
            ("regimes_evaluation_only", stream.regimes),
        ):
            require(
                np.array_equal(record[name], values), f"source reproduction: {name}"
            )
        forecasts = tuple(forecasts_at(stream, t) for t in range(512))
        outcomes = tuple(outcome_at(stream, t) for t in range(512))
        for method in METHODS:
            replay = execute(stream, forecasts, outcomes, method)
            for key in ("identities", "metrics"):
                require(replay[key] == row["methods"][method][key], f"replay {key}")
        print(
            f"{index + 1}/384: source, trace, feedback and arithmetic verified",
            flush=True,
        )
    analysis = json.loads((directory / "analysis.json").read_text())
    require(analyze(rows) == analysis, "all 31 paired comparisons reproduced")
    required = analysis["accuracy"] + [
        r for r in analysis["resources"] if r["condition"] == "all"
    ]
    require(
        len(analysis["accuracy"]) == 16 and len(analysis["resources"]) == 15,
        "contrasts",
    )
    for result in analysis["accuracy"] + analysis["resources"]:
        upper = result["paired_95_percent_interval"][1]
        ceiling = result["upper_ratio_threshold"]
        expected_pass = upper <= ceiling if ceiling == 2 else upper < ceiling
        require(result["passes"] == expected_pass, "threshold decision")
    require(
        analysis["decision"]["worth_separately_frozen_real_data_test"]
        == all(r["passes"] for r in required),
        "conjunctive decision",
    )
    publish(
        output,
        "audit.json",
        {
            "study_manifest_sha256": file_digest(directory / "manifest.json"),
            "auditor_sha256": file_digest(Path(__file__)),
            "cases_fully_decoded": len(rows),
            "original_method_episodes": 7680,
            "fresh_reproduction_episodes": len(rows) * len(METHODS),
            "fresh_reproduction_used_for_resource_gate": False,
            "unique_saved_traces": len(rows) * 3,
            "stored_trace_rows": len(rows) * 3 * 512,
            "all_sources_inputs_identities_and_metrics_reproduced": True,
            "independent_loss_and_cpu_arithmetic": True,
            "all_31_bootstrap_comparisons_reproduced": True,
            "independent_human_replication": False,
            "publication_files": receipts,
            "publication_bytes": sum(r["bytes"] for r in receipts),
            "publication_scope": "synthetic contexts, experts, targets, weights, resource timings and public source only",
            "decision": analysis["decision"],
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        audit(args.directory, args.output)
