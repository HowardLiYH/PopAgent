"""Development profiling or frozen serial capacity acceptance; never starts a worker/service."""

import argparse
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

from trading_agents.v2.full_pipeline.benchmark import serial_workload
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import canonical, digest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    if not args.profile and args.config is None:
        raise ValueError("frozen config required")
    config = (
        {"cycles": 5, "workloads": [(1, False), (1, True), (3, True)], "seed": 20261201}
        if args.profile
        else json.loads(args.config.read_text())
    )
    if (
        not args.profile
        and subprocess.check_output(["git", "show", "HEAD:" + str(args.config)])
        != args.config.read_bytes()
    ):
        raise ValueError("commit thresholds before acceptance")
    if shutil.disk_usage(".").free < 6000000000:
        raise BufferError("disk headroom")
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    results = []
    with offline_runtime(ExecutionMode()):
        for n, four in config["workloads"]:
            name = f"{n}-assets-{5 if four else 1}-experts"
            runtime, aux, trace, result = serial_workload(
                n,
                config["cycles"],
                four_experts=four,
                store_path=args.output / (name + "-checkpoint.json"),
                seed=config["seed"],
            )
            (args.output / (name + "-aux.json")).write_text(canonical(aux) + "\n")
            (args.output / (name + "-trace.json")).write_text(canonical(trace) + "\n")
            (args.output / (name + "-state.json")).write_text(
                canonical(runtime.checkpoint()) + "\n"
            )
            result["peak_rss_bytes"] = result["peak_rss_platform_units"] * (
                1 if sys.platform == "darwin" else 1024
            )
            if not args.profile:
                limits = config["limits"]
                result["scoped_serial_pass"] = (
                    result["latency_seconds"]["decision"]["p99"]
                    <= limits["decision_p99_seconds"]
                    and result["latency_seconds"]["decision"]["max"]
                    <= limits["decision_deadline_seconds"]
                    and result["peak_rss_bytes"] <= limits["rss_bytes"]
                    and result["restore_seconds"] <= limits["restore_seconds"]
                    and result["committed_event_loss"] == 0
                    and float(result["independent_equity_error"]) == 0
                    and result["checkpoint_bytes"] <= limits["checkpoint_bytes"]
                    and result["risk_forecasts"] == n * config["cycles"]
                )
            results.append(result)
    receipt = dict(
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        profile=args.profile,
        config=config,
        config_hash=digest(config),
        host=dict(platform=platform.platform(), processor=platform.machine()),
        results=results,
        seconds=time.monotonic() - start,
        external_usd=0,
    )
    if (
        receipt["seconds"] > 2700
        or sum(p.stat().st_size for p in args.output.iterdir()) > 2000000000
    ):
        raise RuntimeError("phase/evidence cap")
    (args.output / "results.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
