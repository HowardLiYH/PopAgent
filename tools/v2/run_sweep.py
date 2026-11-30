"""Predeclared synthetic drift/recurrence/context factorial coverage supplement."""

import argparse
from itertools import product
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.synthetic import benchmark, generate  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import digest, file_digest, publish  # noqa: E402

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    with offline_runtime(ExecutionMode()):
        config = {
            "run_id": "v2-synthetic-sweep-001",
            "drift": [0.5, 1.0, 2.0],
            "period": [32, 128],
            "context_noise": [0.6, 2.0],
            "seeds": list(range(4100, 4112)),
            "protocol_sha256": file_digest(ROOT / "docs/v2/M3_SWEEP_PROTOCOL.md"),
            "source_sha256": {
                str(f.relative_to(ROOT)): file_digest(f)
                for f in sorted((ROOT / "trading_agents/v2").glob("*.py"))
            },
        }
        if args.output.exists():
            raise ValueError("new output directory required")
        publish(args.output, "config.json", config)
        rows = []
        started = time.perf_counter()
        for drift, period, noise in product(
            config["drift"], config["period"], config["context_noise"]
        ):
            for seed in config["seeds"]:
                s = generate(
                    seed,
                    "abrupt",
                    drift_strength=drift,
                    recurrence_period=period,
                    context_noise=noise,
                )
                r = benchmark(seed, "abrupt", stream=s)
                r["parameters"] = {
                    "drift": drift,
                    "period": period,
                    "context_noise": noise,
                }
                rows.append(r)
            print(
                f"completed drift={drift}, period={period}, context_noise={noise}",
                flush=True,
            )
        publish(args.output, "trials.json", rows)
        publish(
            args.output,
            "manifest.json",
            {
                "config_sha256": digest(config),
                "trials": len(rows),
                "elapsed_seconds": time.perf_counter() - started,
                "files": {f.name: file_digest(f) for f in args.output.iterdir()},
                "scientific_promotion": False,
            },
        )
