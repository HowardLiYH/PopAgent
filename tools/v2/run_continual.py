"""Execute predeclared M5 studies offline; never overwrite earlier artifacts."""

import argparse
import gzip
import json
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from trading_agents.v2.continual_study import routing_case  # noqa: E402
from trading_agents.v2.retention import (  # noqa: E402
    parameter_case,
    transfer_case,
    PARAMETER_FAMILIES,
)
from trading_agents.v2.synthetic import FAMILIES  # noqa: E402
from trading_agents.v2.structural_study import relative_interval  # noqa: E402
from trading_agents.v2.provenance import canonical, publish, file_digest, digest  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402

STUDIES = {
    "routing": (routing_case, FAMILIES, range(6100, 6112)),
    "parameters": (parameter_case, PARAMETER_FAMILIES, range(7100, 7112)),
    "transfer": (transfer_case, PARAMETER_FAMILIES, range(7100, 7112)),
}


def cpu_value(value):
    return sum(value.values()) if isinstance(value, dict) else value


def contrast(rows, families, endpoint, method, baseline, rng):
    selected = [r for r in rows if r["family"] in families]
    seeds = sorted({r["seed"] for r in selected})
    a, b, included = [], [], []
    for seed in seeds:
        group = [r for r in selected if r["seed"] == seed]
        if len(group) != len(families) or any(
            r["metrics"][name][endpoint] is None
            for r in group
            for name in (method, baseline)
        ):
            continue
        a.append(np.mean([r["metrics"][method][endpoint] for r in group]))
        b.append(np.mean([r["metrics"][baseline][endpoint] for r in group]))
        included.append(seed)
    return {
        "families": families,
        "endpoint": endpoint,
        "method": method,
        "baseline": baseline,
        "expected_seed_count": len(seeds),
        "included_seeds": included,
        "complete_pairs": len(included) == len(seeds),
        **(
            relative_interval(a, b, rng)
            if len(a) >= 2
            else {"relative_mse_difference": None, "paired_95_percent_interval": None}
        ),
    }


def analysis(study, rows):
    rng = np.random.default_rng(20261203)
    if study == "routing":
        primary = tuple(f for f in FAMILIES if f != "stationary")
        endpoint = "recurrence_mse"
        components = {
            "memory": ("fixed_share", "discounted"),
            "archive": ("random", "round_robin"),
            "memory_archive": ("random", "round_robin", "archive", "memory"),
        }
    elif study == "parameters":
        primary, endpoint, components = (
            ("aba", "no_context"),
            "post_return_mse",
            {"bank": ("rolling", "replay")},
        )
    else:
        primary, endpoint, components = (
            ("aba", "no_context"),
            "recurrence_mse",
            {"gated": ("none", "pool")},
        )
    comparisons, decisions = [], []
    for method, baselines in components.items():
        required, protected, resources = [], [], []
        for baseline in baselines:
            row = contrast(rows, primary, endpoint, method, baseline, rng)
            required.append(row)
            comparisons.append(row)
            row = contrast(rows, ("stationary",), "mse", method, baseline, rng)
            protected.append(row)
            comparisons.append(row)
            base_cpu = sum(
                cpu_value(r["metrics"][baseline]["cpu_seconds"]) for r in rows
            )
            candidate_cpu = sum(
                cpu_value(r["metrics"][method]["cpu_seconds"]) for r in rows
            )
            resources.append(
                {
                    "baseline": baseline,
                    "ratio": candidate_cpu / base_cpu if base_cpu else None,
                }
            )
        full_registry = None
        if study == "routing" and "archive" in method:
            full_registry = contrast(
                rows, tuple(FAMILIES), "mse", method, "fixed_share", rng
            )
            comparisons.append(full_registry)

        def below(row, bound):
            interval = row["paired_95_percent_interval"]
            return (
                row["complete_pairs"] and interval is not None and interval[1] < bound
            )

        passed = (
            all(below(r, -0.01) for r in required)
            and all(below(r, 0.01) for r in protected)
            and all(r["ratio"] is not None and r["ratio"] <= 2 for r in resources)
            and (full_registry is None or below(full_registry, 0.01))
        )
        worsened = any(
            r["paired_95_percent_interval"] is not None
            and r["paired_95_percent_interval"][0] > bound
            for r, bound in (
                [(r, 0.0) for r in required]
                + [(r, 0.01) for r in protected]
                + ([(full_registry, 0.01)] if full_registry is not None else [])
            )
        )
        decisions.append(
            {
                "component": method,
                "promotion": passed,
                "classification": "supported"
                if passed
                else (
                    "not supported"
                    if worsened
                    or any(r["ratio"] is not None and r["ratio"] > 2 for r in resources)
                    else "inconclusive"
                ),
                "required_primary": required,
                "stationary": protected,
                "cpu_ratios": resources,
                "full_registry_noninferiority": full_registry,
                "synthetic_only": True,
                "default_changed": False,
            }
        )
    # Every family/method is retained; these contrasts are descriptive, not new
    # selection rules or additional opportunities to tune the candidate.
    reference = {"routing": "fixed_share", "parameters": "rolling", "transfer": "none"}[
        study
    ]
    for family in STUDIES[study][1]:
        # Preserve the declared order across canonical JSON (which sorts keys).
        methods = {
            "routing": (
                "fixed_share",
                "rolling",
                "discounted",
                "contextual",
                "memory",
                "fixed",
                "pruned",
                "random",
                "round_robin",
                "archive",
                "memory_archive",
            ),
            "parameters": ("frozen", "rolling", "replay", "bank"),
            "transfer": ("none", "copy", "pool", "gated"),
        }[study]
        for method in methods:
            comparisons.append(contrast(rows, (family,), "mse", method, reference, rng))
    return comparisons, decisions


def deterministic(value):
    if isinstance(value, dict):
        return {k: deterministic(v) for k, v in value.items() if k != "cpu_seconds"}
    if isinstance(value, list):
        return [deterministic(v) for v in value]
    if isinstance(value, tuple):
        return [deterministic(v) for v in value]
    return value


def run(study, output):
    if output.exists():
        raise ValueError("new output directory required")
    output.mkdir(parents=True)
    case, families, seeds = STUDIES[study]
    started = time.perf_counter()
    sources = {
        str(p.relative_to(ROOT)): p.read_text()
        for d in ("trading_agents/v2", "tools/v2")
        for p in sorted((ROOT / d).glob("*.py"))
    }
    publish(
        output,
        "config.json",
        {
            "run_id": "m5-" + study + "-001",
            "study": study,
            "families": families,
            "seeds": list(seeds),
            "length": 512,
            "protocol_sha256": file_digest(ROOT / "docs/v2/M5_CONTINUAL_PROTOCOL.md"),
            "source_sha256": {p: file_digest(ROOT / p) for p in sources},
            "python": platform.python_version(),
            "numpy": np.__version__,
            "bootstrap_seed": 20261203,
            "bootstrap_resamples": 2000,
        },
    )
    publish(output, "source_snapshot.json", sources)
    (output / "M5_CONTINUAL_PROTOCOL.md").write_bytes(
        (ROOT / "docs/v2/M5_CONTINUAL_PROTOCOL.md").read_bytes()
    )
    rows, repeats = [], []
    for family in families:
        records = []
        for seed in seeds:
            row = case(seed, family, trace=True)
            records.append(row)
            compact = {k: v for k, v in row.items() if k not in ("trace", "attempts")}
            if study == "transfer":
                compact["attempt_summary"] = [
                    {
                        k: v
                        for k, v in a.items()
                        if k
                        not in (
                            "validation",
                            "protected_validation",
                            "evaluation_predictions",
                            "evaluation_outcomes",
                        )
                    }
                    for a in row["attempts"]
                ]
            rows.append(compact)
            if seed == seeds.start:
                repeated = case(seed, family, trace=True)
                same = digest(deterministic(row)) == digest(deterministic(repeated))
                if not same:
                    raise ValueError("non-deterministic experiment")
                repeats.append(
                    {
                        "family": family,
                        "seed": seed,
                        "non_timing_records_identical": same,
                        "sha256": digest(deterministic(row)),
                    }
                )
        with (output / (family + "-records.json.gz")).open("xb") as handle:
            handle.write(gzip.compress((canonical(records) + "\n").encode(), mtime=0))
        print(study + " completed " + family, flush=True)
    comparisons, decisions = analysis(study, rows)
    publish(output, "trials.json", rows)
    publish(output, "comparisons.json", comparisons)
    publish(output, "decisions.json", decisions)
    publish(output, "reproducibility.json", repeats)
    publish(
        output,
        "manifest.json",
        {
            "files": {p.name: file_digest(p) for p in sorted(output.iterdir())},
            "elapsed_seconds": time.perf_counter() - started,
            "external_cost_usd": 0,
            "network_requests": 0,
            "limitations": [
                "Synthetic-only; no market efficacy claim",
                "Forecast observation budget is not measured production inference cost",
                "CPU measured locally; timing not deterministic",
                "Raw paired intervals do not certify simultaneous familywise coverage",
            ],
        },
    )
    print(json.dumps(decisions), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        run(args.study, args.output)
