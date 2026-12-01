"""Fresh fixed-budget semantic-equivalence, context and resource study."""

import argparse
import gzip
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from trading_agents.v2.competence import MemoryAggregator  # noqa: E402
from trading_agents.v2.fast_memory import FastMemoryAggregator  # noqa: E402
from trading_agents.v2.learning import OnlineAggregator  # noqa: E402
from trading_agents.v2.continual_study import REGISTRY  # noqa: E402
from trading_agents.v2.synthetic import (  # noqa: E402
    FAMILIES,
    Stream,
    INSTRUMENT,
    HOUR,
    generate,
    forecasts_at,
    outcome_at,
)
from trading_agents.v2.provenance import canonical, digest, file_digest, publish  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402

METHODS = ("fixed_share", "discounted", "memory", "fast_memory")
CONDITIONS = ("clean", "noisy", "irrelevant", "remapped")
SEEDS = tuple(range(8200, 8212))
REPEATS = 5


def transform(stream, condition, seed):
    context = stream.contexts.copy()
    rng = np.random.default_rng(seed + 100000)
    if condition == "noisy":
        context[:, 1:] += rng.normal(size=context[:, 1:].shape)
    elif condition == "irrelevant":
        context[:, 1:] = rng.normal(size=context[:, 1:].shape)
    elif condition == "remapped":
        context[256:, 1:] *= -1
    elif condition != "clean":
        raise ValueError("unknown context condition")
    return Stream(
        context, stream.predictions, stream.outcomes, stream.mask, stream.regimes
    )


def execute(stream, forecasts, outcomes, method):
    start = time.process_time_ns()
    if method in ("memory", "fast_memory"):
        cls = MemoryAggregator if method == "memory" else FastMemoryAggregator
        gate = cls(REGISTRY, INSTRUMENT)
    else:
        gate = OnlineAggregator(6, method)
    phases = {"construct": (time.process_time_ns() - start) / 1e9}
    trace = []
    for phase, begin, end in (("warmup", 0, 128), ("evaluation", 128, 512)):
        start = time.process_time_ns()
        for t in range(begin, end):
            now = t * HOUR + 2
            if t >= 4:
                gate.update(str(t - 4), outcomes[t - 4], now)
            value, weights = gate.predict(str(t), forecasts[t], stream.contexts[t], now)
            trace.append([value, *weights.tolist()])
        phases[phase] = (time.process_time_ns() - start) / 1e9
    start = time.process_time_ns()
    for t in range(512, 516):
        gate.update(str(t - 4), outcomes[t - 4], t * HOUR + 2)
    phases["drain"] = (time.process_time_ns() - start) / 1e9
    start = time.process_time_ns()
    snapshot = gate.memory.snapshot() if method in ("memory", "fast_memory") else None
    identities = {
        "trace_sha256": digest(trace),
        "memory_snapshot_sha256": digest(snapshot),
        "evidence_sha256": snapshot["evidence_sha256"] if snapshot else None,
        "feedback_count": len(gate.scored),
        "pending_count": len(gate.pending),
    }
    phases["export_hashing"] = (time.process_time_ns() - start) / 1e9
    if len(gate.scored) != 512 or gate.pending:
        raise ValueError("feedback count")
    values = np.asarray(trace)[:, 0]
    error = (values[128:] - stream.outcomes[128:]) ** 2
    metrics = {
        "mse": float(error.mean()),
        "recurrence_mse": float(error[stream.regimes[128:] == 0].mean()),
    }
    return {
        "trace": trace,
        "identities": identities,
        "metrics": metrics,
        "cpu_phases": phases,
        "total_cpu_seconds": sum(phases.values()),
    }


def ratio_interval(candidate, baseline, rng):
    a, b = np.asarray(candidate), np.asarray(baseline)
    if a.shape != b.shape or a.ndim != 1 or len(a) < 2 or np.any(b <= 0):
        raise ValueError("complete paired positive references required")
    ix = rng.integers(0, len(a), (2000, len(a)))
    samples = a[ix].mean(axis=1) / b[ix].mean(axis=1)
    return {
        "ratio": float(a.mean() / b.mean()),
        "paired_95_percent_interval": np.quantile(samples, [0.025, 0.975]).tolist(),
    }


def analyze(rows):
    rng = np.random.default_rng(20261205)
    results = []
    for condition in CONDITIONS:
        for baseline in ("fixed_share", "discounted"):
            for endpoint, stationary in (("recurrence_mse", False), ("mse", True)):
                subset = [
                    r
                    for r in rows
                    if r["condition"] == condition
                    and (r["family"] == "stationary") == stationary
                ]
                candidate, control = [], []
                for seed in SEEDS:
                    group = [r for r in subset if r["seed"] == seed]
                    if len(group) != (1 if stationary else 7):
                        raise ValueError("incomplete family/seed pairing")
                    candidate.append(
                        np.mean(
                            [
                                r["methods"]["fast_memory"]["metrics"][endpoint]
                                for r in group
                            ]
                        )
                    )
                    control.append(
                        np.mean(
                            [r["methods"][baseline]["metrics"][endpoint] for r in group]
                        )
                    )
                comparison = ratio_interval(candidate, control, rng)
                ceiling = 0.99 if condition == "clean" and not stationary else 1.01
                results.append(
                    {
                        "condition": condition,
                        "baseline": baseline,
                        "endpoint": endpoint,
                        "stationary": stationary,
                        **comparison,
                        "upper_ratio_threshold": ceiling,
                        "passes": comparison["paired_95_percent_interval"][1] < ceiling,
                    }
                )
    resources = []
    for condition in ("all", *CONDITIONS):
        for baseline in ("fixed_share", "discounted", "memory"):
            a, b = [], []
            for seed in SEEDS:
                group = [
                    r
                    for r in rows
                    if r["seed"] == seed
                    and (condition == "all" or r["condition"] == condition)
                ]
                if len(group) != (32 if condition == "all" else 8):
                    raise ValueError("incomplete resource pairing")
                a.append(
                    np.mean(
                        [
                            r["methods"]["fast_memory"]["median_cpu_seconds"]
                            for r in group
                        ]
                    )
                )
                b.append(
                    np.mean(
                        [r["methods"][baseline]["median_cpu_seconds"] for r in group]
                    )
                )
            result = ratio_interval(a, b, rng)
            ceiling = 1 if baseline == "memory" else 2
            passes = (
                result["paired_95_percent_interval"][1] < ceiling
                if baseline == "memory"
                else result["paired_95_percent_interval"][1] <= ceiling
            )
            resources.append(
                {
                    "condition": condition,
                    "baseline": baseline,
                    **result,
                    "upper_ratio_threshold": ceiling,
                    "passes": passes,
                }
            )
    decision = {
        "worth_separately_frozen_real_data_test": all(r["passes"] for r in results)
        and all(r["passes"] for r in resources if r["condition"] == "all"),
        "pilot_or_deployment_promotion": False,
        "original_M5_decision_unchanged": True,
        "real_market_confirmation": False,
    }
    return {"accuracy": results, "resources": resources, "decision": decision}


def run(output):
    if output.exists():
        raise ValueError("new output directory required")
    output.mkdir(parents=True)
    started = time.perf_counter()
    publish(
        output,
        "config.json",
        {
            "run_id": "m5-memory-resource-002",
            "families": FAMILIES,
            "seeds": SEEDS,
            "conditions": CONDITIONS,
            "methods": METHODS,
            "repeats": REPEATS,
            "protocol_sha256": file_digest(
                ROOT / "docs/v2/M5_MEMORY_RESOURCE_PROTOCOL.md"
            ),
            "python": platform.python_version(),
            "numpy": np.__version__,
        },
    )
    publish(
        output,
        "source_snapshot.json",
        {
            str(p.relative_to(ROOT)): p.read_text()
            for directory in ("trading_agents/v2", "tools/v2")
            for p in sorted((ROOT / directory).glob("*.py"))
        },
    )
    (output / "protocol.md").write_bytes(
        (ROOT / "docs/v2/M5_MEMORY_RESOURCE_PROTOCOL.md").read_bytes()
    )
    rows = []
    for family in FAMILIES:
        for seed in SEEDS:
            original = generate(seed, family)
            for condition in CONDITIONS:
                stream = transform(original, condition, seed)
                forecasts = tuple(forecasts_at(stream, t) for t in range(512))
                outcomes = tuple(outcome_at(stream, t) for t in range(512))
                saved, times = {}, {m: [] for m in METHODS}
                for repeat in range(REPEATS):
                    offset = (len(rows) + repeat) % len(METHODS)
                    order = METHODS[offset:] + METHODS[:offset]
                    for method in order:
                        result = execute(stream, forecasts, outcomes, method)
                        if method in saved and (
                            result["identities"] != saved[method]["identities"]
                            or result["metrics"] != saved[method]["metrics"]
                        ):
                            raise ValueError("non-identical repeated run")
                        saved[method] = result
                        times[method].append(
                            {
                                "repeat": repeat,
                                "position_in_order": order.index(method),
                                "total_cpu_seconds": result["total_cpu_seconds"],
                                "cpu_phases": result["cpu_phases"],
                            }
                        )
                    if (
                        saved["memory"]["identities"]
                        != saved["fast_memory"]["identities"]
                        or saved["memory"]["metrics"] != saved["fast_memory"]["metrics"]
                    ):
                        raise ValueError("memory semantic divergence")
                row = {
                    "family": family,
                    "seed": seed,
                    "condition": condition,
                    "methods": {
                        m: {
                            "metrics": saved[m]["metrics"],
                            "identities": saved[m]["identities"],
                            "timings": times[m],
                            "median_cpu_seconds": float(
                                np.median([r["total_cpu_seconds"] for r in times[m]])
                            ),
                        }
                        for m in METHODS
                    },
                    "exact_original_fast_equivalence": True,
                    "all_five_repeats_identical": True,
                }
                name = f"{family}-{seed}-{condition}"
                record = {
                    "summary": row,
                    "contexts": stream.contexts.tolist(),
                    "expert_predictions": stream.predictions.tolist(),
                    "outcomes": stream.outcomes.tolist(),
                    "mask": stream.mask.tolist(),
                    "regimes_evaluation_only": stream.regimes.tolist(),
                    "traces": {
                        m: saved[m]["trace"] for m in METHODS if m != "fast_memory"
                    },
                    "fast_memory_trace_reference": "memory",
                    "fast_memory_trace_sha256": saved["fast_memory"]["identities"][
                        "trace_sha256"
                    ],
                }
                with (output / (name + ".json.gz")).open("xb") as handle:
                    handle.write(gzip.compress(canonical(record).encode(), mtime=0))
                rows.append(row)
                print(name + ": equivalent and repeated", flush=True)
    publish(output, "summary.json", rows)
    publish(output, "analysis.json", analyze(rows))
    publish(
        output,
        "manifest.json",
        {
            "files": {
                p.name: file_digest(p) for p in sorted(output.iterdir()) if p.is_file()
            },
            "cases": len(rows),
            "complete_repeats": len(rows) * len(METHODS) * REPEATS,
            "elapsed_seconds": time.perf_counter() - started,
            "external_cost_usd": 0,
            "network_requests": 0,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        run(args.output)
