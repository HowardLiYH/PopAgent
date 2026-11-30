"""Run the predeclared 96 paired synthetic cases; no market data needed."""

import argparse
import json
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from trading_agents.v2.synthetic import FAMILIES, benchmark  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import digest, file_digest, publish  # noqa: E402


def run(output):
    if output.exists():
        raise ValueError("new output directory required")
    output.mkdir(parents=True)
    config = {
        "run_id": "v2-synthetic-controls-001",
        "seeds": list(range(3100, 3112)),
        "families": list(FAMILIES),
        "length": 512,
        "train": [0, 96],
        "validation": [96, 128],
        "test": [128, 512],
        "label_delay": 4,
        "protocol_sha256": file_digest(ROOT / "docs/v2/M3_SYNTHETIC_PROTOCOL.md"),
        "source_sha256": {
            str(p.relative_to(ROOT)): file_digest(p)
            for p in sorted((ROOT / "trading_agents/v2").glob("*.py"))
        },
        "python": platform.python_version(),
        "numpy": np.__version__,
    }
    publish(output, "config.json", config)
    rows = []
    start = time.perf_counter()
    for family in FAMILIES:
        for seed in config["seeds"]:
            result = benchmark(seed, family, trace=seed == 3100 and family == "abrupt")
            trace = result.pop("trace", None)
            if trace:
                publish(output, "abrupt-seed-3100-trace.json", trace)
            rows.append(result)
        print("completed " + family, flush=True)
    publish(output, "trials.json", rows)
    rng = np.random.default_rng(991)
    comparisons = []
    for family in FAMILIES:
        trials = [r for r in rows if r["family"] == family]
        for method in trials[0]["metrics"]:
            delta = np.array(
                [
                    r["metrics"][method]["mse"] - r["metrics"]["equal"]["mse"]
                    for r in trials
                ]
            )
            boot = delta[rng.integers(0, len(delta), (2000, len(delta)))].mean(axis=1)
            comparisons.append(
                {
                    "family": family,
                    "method": method,
                    "mse": float(
                        np.mean([r["metrics"][method]["mse"] for r in trials])
                    ),
                    "paired_mse_minus_equal": float(delta.mean()),
                    "descriptive_95_percent_seed_bootstrap": np.quantile(
                        boot, [0.025, 0.975]
                    ).tolist(),
                }
            )
    publish(output, "comparisons.json", comparisons)
    publish(
        output,
        "manifest.json",
        {
            "config_sha256": digest(config),
            "trial_count": len(rows),
            "elapsed_seconds": time.perf_counter() - start,
            "financial_claims": False,
            "files": {
                p.name: file_digest(p) for p in sorted(output.iterdir()) if p.is_file()
            },
            "cost_usd": 0,
            "limitations": [
                "Synthetic only",
                "12 paired seeds per family",
                "Descriptive multiple comparisons; no scientific promotion",
                "Context/delay and fixed hypotheses only; no tuned search",
            ],
        },
    )
    return {
        "trials": len(rows),
        "output": str(output),
        "elapsed_seconds": time.perf_counter() - start,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        print(json.dumps(run(args.output)))
