"""Frozen design/primary MPP comparison, with a fail-closed precision gate."""

import argparse
import gc
import gzip
import json
import math
from pathlib import Path
import shutil
from statistics import NormalDist
import sys
import time
import tracemalloc

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.continual_study import REGISTRY  # noqa: E402
from trading_agents.v2.fast_memory import FastMemoryAggregator  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.learning import OnlineAggregator  # noqa: E402
from trading_agents.v2.mpp import MPPAggregator  # noqa: E402
from trading_agents.v2.provenance import canonical, digest, file_digest, publish  # noqa: E402
from trading_agents.v2.synthetic import (  # noqa: E402
    FAMILIES,
    HOUR,
    INSTRUMENT,
    forecasts_at,
    generate,
    outcome_at,
)
from tools.v2.run_memory_resource import CONDITIONS, transform  # noqa: E402

METHODS = (
    "fixed_share",
    "discounted",
    "uniform_past",
    "decaying_past",
    "fast_memory",
    "contextual",
)
CONFIG = ROOT / "configs/v2/experiments/mpp_control.json"
PROTOCOL = ROOT / "docs/v2/M5_MPP_PROTOCOL.md"
REPEATS = 3


def new_gate(method):
    if method == "fast_memory":
        return FastMemoryAggregator(REGISTRY, INSTRUMENT)
    if method in MPPAggregator.VARIANTS:
        return MPPAggregator(6, method)
    return OnlineAggregator(6, method)


def inputs(seed, family, condition):
    cpu, wall = time.process_time(), time.perf_counter()
    stream = transform(generate(seed, family), condition, seed)
    forecasts = [forecasts_at(stream, t) for t in range(512)]
    outcomes = [outcome_at(stream, t) for t in range(512)]
    return (
        stream,
        forecasts,
        outcomes,
        {
            "common_input_cpu": time.process_time() - cpu,
            "common_input_wall": time.perf_counter() - wall,
        },
    )


def retained_size(value, seen=None):
    """Reachable Python/NumPy storage estimate, not process RSS."""
    seen = set() if seen is None else seen
    if id(value) in seen:
        return 0
    seen.add(id(value))
    total = sys.getsizeof(value)
    if isinstance(value, dict):
        return total + sum(
            retained_size(k, seen) + retained_size(v, seen) for k, v in value.items()
        )
    if isinstance(value, (list, tuple, set)):
        return total + sum(retained_size(x, seen) for x in value)
    if hasattr(value, "__dict__"):
        return total + retained_size(vars(value), seen)
    return total


def execute(stream, forecasts, outcomes, method):
    start_cpu, start_wall = time.process_time(), time.perf_counter()
    gate = new_gate(method)
    construction = time.process_time() - start_cpu
    predict_cpu = update_cpu = 0.0
    trace = []
    for t in range(512):
        now = t * HOUR + 2
        if t >= 4:
            begin = time.process_time()
            gate.update(str(t - 4), outcomes[t - 4], now)
            update_cpu += time.process_time() - begin
        begin = time.process_time()
        value, weights = gate.predict(str(t), forecasts[t], stream.contexts[t], now)
        predict_cpu += time.process_time() - begin
        trace.append([value, *weights.tolist()])
    begin = time.process_time()
    for t in range(512, 516):
        gate.update(str(t - 4), outcomes[t - 4], t * HOUR + 2)
    update_cpu += time.process_time() - begin
    if gate.pending or len(gate.scored) != 512:
        raise ValueError("incomplete feedback")
    begin = time.process_time()
    snapshot = (
        gate.checkpoint()
        if isinstance(gate, MPPAggregator)
        else gate.memory.snapshot()
        if method == "fast_memory"
        else {
            "log_weights": gate.log_weights.tolist(),
            "coefficients": gate.coefficients.tolist(),
        }
    )
    identities = {
        "trace_sha256": digest(trace),
        "snapshot_sha256": digest(snapshot),
        "feedback_count": len(gate.scored),
    }
    hash_cpu = time.process_time() - begin
    component_cpu, component_wall = (
        time.process_time() - start_cpu,
        time.perf_counter() - start_wall,
    )
    begin_cpu, begin_wall = time.process_time(), time.perf_counter()
    predicted = np.asarray(trace)[:, 0]
    error = (predicted[128:] - stream.outcomes[128:]) ** 2
    metrics = {
        "mse": float(error.mean()),
        "recurrence_mse": float(error[stream.regimes[128:] == 0].mean()),
        "fully_available_mse": float(error[stream.mask[128:].all(axis=1)].mean()),
        "fully_available_rows": int(stream.mask[128:].all(axis=1).sum()),
        "evaluation_rows": len(error),
        "recurrence_rows": int((stream.regimes[128:] == 0).sum()),
    }
    memory = {
        "reachable_gate_bytes": retained_size(gate),
        "posterior_count": len(gate.posteriors)
        if isinstance(gate, MPPAggregator)
        else 0,
        "posterior_numeric_bytes": len(gate.posteriors) * 6 * 8
        if isinstance(gate, MPPAggregator)
        else 0,
        "posterior_python_bytes": retained_size(gate._posteriors)
        if isinstance(gate, MPPAggregator)
        else 0,
        "memory_evidence_rows": len(gate.memory.evidence)
        if method == "fast_memory"
        else 0,
    }
    scoring_cpu, scoring_wall = (
        time.process_time() - begin_cpu,
        time.perf_counter() - begin_wall,
    )
    return {
        "trace": trace,
        "snapshot": snapshot,
        "identities": identities,
        "metrics": metrics,
        "storage": memory,
        "timing": {
            "component_cpu": component_cpu,
            "component_wall": component_wall,
            "construction_cpu": construction,
            "prediction_cpu": predict_cpu,
            "update_and_drain_cpu": update_cpu,
            "snapshot_hash_cpu": hash_cpu,
            "scoring_storage_inspection_cpu": scoring_cpu,
            "scoring_storage_inspection_wall": scoring_wall,
        },
    }


def ratio(a, b, indices):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape or len(a) != 12 or np.any(b <= 0):
        raise ValueError("twelve complete positive paired seed values required")
    samples = a[indices].mean(axis=1) / b[indices].mean(axis=1)
    return {
        "ratio": float(a.mean() / b.mean()),
        "ci95": np.quantile(samples, [0.025, 0.975]).tolist(),
        "relative_pct": 100 * (float(a.mean() / b.mean()) - 1),
        "relative_ci95_pct": (
            100 * (np.quantile(samples, [0.025, 0.975]) - 1)
        ).tolist(),
    }


def vectors(rows, condition, stationary, method, field="recurrence_mse"):
    seeds = sorted({r["seed"] for r in rows})
    result = []
    for seed in seeds:
        group = [
            r
            for r in rows
            if r["seed"] == seed
            and (condition == "all" or r["condition"] == condition)
            and (stationary is None or (r["family"] == "stationary") == stationary)
        ]
        expected = (8 if stationary is None else 1 if stationary else 7) * (
            4 if condition == "all" else 1
        )
        if len(group) != expected:
            raise ValueError("incomplete seed/family/condition cluster")
        section = "metrics" if field in ("mse", "recurrence_mse") else "median_timing"
        result.append(np.mean([r["methods"][method][section][field] for r in group]))
    return np.asarray(result)


def analyze(rows, phase):
    rng = np.random.default_rng(2026120102)
    indices = rng.integers(0, 12, (2000, 12))
    contrasts = []
    for condition in CONDITIONS:
        for stationary in (False, True):
            field = "mse" if stationary else "recurrence_mse"
            a = vectors(rows, condition, stationary, "fast_memory", field)
            for control in (
                "fixed_share",
                "discounted",
                "uniform_past",
                "decaying_past",
                "contextual",
            ):
                b = vectors(rows, condition, stationary, control, field)
                result = ratio(a, b, indices)
                threshold = 0.99 if not stationary and condition == "clean" else 1.01
                contrasts.append(
                    {
                        "condition": condition,
                        "stationary": stationary,
                        "endpoint": field,
                        "control": control,
                        **result,
                        "upper_ratio_threshold": threshold,
                        "passes_threshold": result["ci95"][1] < threshold,
                        "descriptive_only": control == "contextual",
                    }
                )
    resources = []
    for field in ("component_cpu", "charged_end_to_end_cpu", "charged_end_to_end_wall"):
        for control in (
            "fixed_share",
            "discounted",
            "uniform_past",
            "decaying_past",
            "contextual",
        ):
            result = ratio(
                vectors(rows, "all", None, "fast_memory", field),
                vectors(rows, "all", None, control, field),
                indices,
            )
            resources.append(
                {
                    "field": field,
                    "control": control,
                    **result,
                    "original_cap_applicable": field == "component_cpu"
                    and control in ("fixed_share", "discounted"),
                    "upper_ratio_le_2": result["ci95"][1] <= 2,
                }
            )
    primary = [
        x
        for x in contrasts
        if x["condition"] == "clean"
        and not x["stationary"]
        and x["control"] in ("uniform_past", "decaying_past")
    ]
    protected = [x for x in contrasts if x["control"] in ("fixed_share", "discounted")]
    return {
        "phase": phase,
        "accuracy": contrasts,
        "resources": resources,
        "primary_mpp_both_pass": all(x["passes_threshold"] for x in primary),
        "legacy_accuracy_gates_pass": all(x["passes_threshold"] for x in protected),
        "legacy_component_cost_gates_pass": all(
            x["upper_ratio_le_2"] for x in resources if x["original_cap_applicable"]
        ),
        "stage21_rejection_unchanged": True,
        "promotion": False,
        "decision": "DESIGN_ONLY"
        if phase == "design"
        else "STOP_REVIEW_ONLY_NO_PROMOTION"
        if all(x["passes_threshold"] for x in primary)
        else "CLOSE_COMPETENCE_MEMORY_CURRENT_CYCLE_NO_MEANINGFUL_SUPERIORITY_ESTABLISHED",
    }


def planning(rows):
    normal = NormalDist()
    results = []
    for control in ("uniform_past", "decaying_past"):
        a, b = (
            vectors(rows, "clean", False, "fast_memory"),
            vectors(rows, "clean", False, control),
        )
        r = a.mean() / b.mean()
        influence = (a - r * b) / b.mean()
        sd = float(influence.std(ddof=1))
        se = sd / math.sqrt(12)
        inflated = 1.5 * se
        power = normal.cdf(0.01 / inflated - normal.inv_cdf(0.975)) if inflated else 1.0
        required = math.ceil(
            (1.5 * sd * (normal.inv_cdf(0.975) + normal.inv_cdf(0.9)) / 0.01) ** 2
        )
        results.append(
            {
                "control": control,
                "design_ratio": float(r),
                "design_influence_sd": sd,
                "se_at_12": se,
                "inflated_se_at_12": inflated,
                "assumed_true_ratio": 0.98,
                "decision_boundary": 0.99,
                "uninflated_power": normal.cdf(0.01 / se - normal.inv_cdf(0.975))
                if se
                else 1,
                "inflated_power": power,
                "required_marginal_power": 0.9,
                "required_seed_count_approx": required,
                "inflated_mde_distance_from_boundary_pct": 100
                * inflated
                * (normal.inv_cdf(0.975) + normal.inv_cdf(0.9)),
                "pass": power >= 0.9,
            }
        )
    return {
        "gate": "PASS" if all(x["pass"] for x in results) else "UNDERPOWERED",
        "primary_permitted_by_design": all(x["pass"] for x in results),
        "comparisons": results,
        "planned_seed_count": 12,
        "joint_power_lower_bound_at_planning_alternative": max(
            0, 1 - sum(1 - x["inflated_power"] for x in results)
        ),
        "normal_delta_method_approximation": True,
        "variance_inflation_is_not_a_confidence_bound": True,
        "primary_results_inspected": False,
        "automatic_expansion": False,
    }


def identities():
    config = json.loads(CONFIG.read_text())
    for name, expected in config["frozen_existing_source_sha256"].items():
        if file_digest(ROOT / name) != expected:
            raise ValueError("frozen existing source changed: " + name)
    paths = [
        Path(__file__),
        ROOT / "trading_agents/v2/mpp.py",
        ROOT / "tests/v2/test_mpp.py",
        ROOT / "tests/v2/test_mpp_runner.py",
        CONFIG,
        PROTOCOL,
    ]
    return {str(p.relative_to(ROOT)): file_digest(p) for p in paths}


def authorize_primary(design, publication, source):
    gate = json.loads((design / "planning.json").read_text())
    manifest = json.loads((design / "manifest.json").read_text())
    receipt = json.loads(publication.read_text())
    if (
        gate.get("gate") != "PASS"
        or not gate.get("primary_permitted_by_design")
        or manifest["source_sha256"] != source
        or receipt.get("published_source_sha256") != source
        or receipt.get("design_manifest_sha256")
        != file_digest(design / "manifest.json")
        or receipt.get("planning_sha256") != file_digest(design / "planning.json")
        or len(receipt.get("github_commit", "")) != 40
        or receipt.get("run_id") != "m5-mpp-control-001"
    ):
        raise PermissionError("primary requires a passing published matching design")
    for name, expected in manifest["files"].items():
        if file_digest(design / name) != expected:
            raise ValueError("design evidence changed")


def run(phase, output, local, publication=None, design=None):
    source = identities()
    if phase == "primary":
        if publication is None or design is None:
            raise PermissionError("primary publication/design receipt required")
        authorize_primary(design, publication, source)
    if output.exists() or local.exists():
        raise ValueError("exclusive new output and local evidence directories required")
    if shutil.disk_usage(ROOT).free < 5_000_000_000:
        raise RuntimeError("minimum 5 GB free disk required")
    config = json.loads(CONFIG.read_text())
    seeds = config["design_seeds"] if phase == "design" else config["primary_seeds"]
    output.mkdir(parents=True)
    local.mkdir(parents=True)
    started_cpu, started_wall = time.process_time(), time.perf_counter()
    rows, full_inventory = [], []
    size = 0
    for family_number, family in enumerate(FAMILIES):
        family_rows = []
        for seed in seeds:
            for condition_number, condition in enumerate(CONDITIONS):
                if time.perf_counter() - started_wall > 2700:
                    raise RuntimeError("45-minute phase cap; preserve partial evidence")
                stream, forecasts, outcomes, common = inputs(seed, family, condition)
                record = {
                    "family": family,
                    "seed": seed,
                    "condition": condition,
                    "methods": {},
                }
                full = {
                    "contexts": stream.contexts.tolist(),
                    "predictions": stream.predictions.tolist(),
                    "outcomes": stream.outcomes.tolist(),
                    "mask": stream.mask.tolist(),
                    "regimes": stream.regimes.tolist(),
                    "methods": {},
                }
                repetitions = {m: [] for m in METHODS}
                expected = {}
                for repeat in range(REPEATS):
                    offset = (family_number + seed + condition_number + repeat) % len(
                        METHODS
                    )
                    order = METHODS[offset:] + METHODS[:offset]
                    for method in order:
                        result = execute(stream, forecasts, outcomes, method)
                        if repeat and result["identities"] != expected[method]:
                            raise ValueError("repeat identity mismatch")
                        if not repeat:
                            expected[method] = result["identities"]
                            full["methods"][method] = {
                                k: result[k]
                                for k in ("trace", "snapshot", "identities")
                            }
                            record["methods"][method] = {
                                k: result[k]
                                for k in ("identities", "metrics", "storage")
                            }
                        # Same serialization/compression/write path and payload on every repeat.
                        begin_cpu, begin_wall = time.process_time(), time.perf_counter()
                        encoded = canonical(
                            {"trace": result["trace"], "snapshot": result["snapshot"]}
                        ).encode()
                        compressed = gzip.compress(encoded, mtime=0)
                        transient = local / "timing-buffer.json.gz"
                        with transient.open("wb") as handle:
                            handle.write(compressed)
                        io_cpu, io_wall = (
                            time.process_time() - begin_cpu,
                            time.perf_counter() - begin_wall,
                        )
                        timing = {
                            **result["timing"],
                            **common,
                            "serialization_write_cpu": io_cpu,
                            "serialization_write_wall": io_wall,
                            "encoded_bytes": len(encoded),
                            "compressed_bytes": len(compressed),
                        }
                        timing["charged_end_to_end_cpu"] = sum(
                            timing[k]
                            for k in (
                                "common_input_cpu",
                                "component_cpu",
                                "scoring_storage_inspection_cpu",
                                "serialization_write_cpu",
                            )
                        )
                        timing["charged_end_to_end_wall"] = sum(
                            timing[k]
                            for k in (
                                "common_input_wall",
                                "component_wall",
                                "scoring_storage_inspection_wall",
                                "serialization_write_wall",
                            )
                        )
                        repetitions[method].append(timing)
                for method in METHODS:
                    full["methods"][method]["timing_repeats"] = repetitions[method]
                    record["methods"][method]["median_timing"] = {
                        k: float(np.median([x[k] for x in repetitions[method]]))
                        for k in repetitions[method][0]
                    }
                name = f"{family}-{seed}-{condition}.json.gz"
                encoded = gzip.compress(canonical(full).encode(), mtime=0)
                with (local / name).open("xb") as handle:
                    handle.write(encoded)
                size += len(encoded)
                if size > 2_000_000_000 or shutil.disk_usage(ROOT).free < 5_000_000_000:
                    raise RuntimeError(
                        "local size/free-disk cap exceeded; partial evidence retained"
                    )
                full_inventory.append(
                    {
                        "path": name,
                        "bytes": len(encoded),
                        "sha256": file_digest(local / name),
                    }
                )
                record["full_evidence"] = full_inventory[-1]
                rows.append(record)
                family_rows.append(record)
        publish(output, family + ".json", family_rows)
        print(f"{phase}: {family} complete", flush=True)
    (local / "timing-buffer.json.gz").unlink()
    analysis = analyze(rows, phase)
    publish(output, "analysis.json", analysis)
    if phase == "design":
        publish(output, "planning.json", planning(rows))
        peaks = []
        for method in METHODS:
            gc.collect()
            tracemalloc.start()
            stream, forecasts, outcomes, _ = inputs(seeds[0], "abrupt", "clean")
            execute(stream, forecasts, outcomes, method)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            peaks.append(
                {
                    "method": method,
                    "peak_traced_bytes": peak,
                    "includes_input_construction": True,
                }
            )
        publish(output, "instrumented_memory.json", peaks)
    publish(output, "full_inventory.json", full_inventory)
    manifest = {
        "run_id": "m5-mpp-design-001" if phase == "design" else "m5-mpp-control-001",
        "phase": phase,
        "seeds": seeds,
        "families": FAMILIES,
        "conditions": CONDITIONS,
        "methods": METHODS,
        "cases": len(rows),
        "timing_repeats": REPEATS,
        "source_sha256": source,
        "existing_frozen_source_sha256": config["frozen_existing_source_sha256"],
        "cpu_seconds": time.process_time() - started_cpu,
        "wall_seconds": time.perf_counter() - started_wall,
        "local_evidence_bytes": size,
        "external_requests": 0,
        "new_external_cost_usd": 0,
        "files": {p.name: file_digest(p) for p in output.iterdir()},
        "primary_inspected": phase == "primary",
        "independently_replicated": False,
        "no_neural_training_or_inference_savings_claim": True,
    }
    publish(output, "manifest.json", manifest)
    print(
        canonical(
            {
                "phase": phase,
                "case_count": len(rows),
                "wall_seconds": manifest["wall_seconds"],
                "local_evidence_bytes": size,
                "published_bytes": sum(p.stat().st_size for p in output.iterdir()),
                "planning": planning(rows) if phase == "design" else None,
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("design", "primary"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--local", type=Path, required=True)
    parser.add_argument("--design", type=Path)
    parser.add_argument("--publication", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        run(args.phase, args.output, args.local, args.publication, args.design)
