"""Foreground serial/2-process comparison of fixed archived parameters and traces."""

import argparse
import hashlib
import json
import multiprocessing as mp
from pathlib import Path
import shutil
import subprocess
import time

import numpy as np
from trading_agents.v2.execution_audit.frozen_capacity import (
    job,
    initialize_worker,
    worker_ready,
)
from trading_agents.v2.full_pipeline.benchmark import percentiles
from trading_agents.v2.full_pipeline.runtime import Pipeline
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import digest, canonical


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output", type=Path, default=Path(".evidence/ra-capacity-001-r2")
    )
    args = parser.parse_args()
    config_path = Path("configs/v2/ra_capacity_frozen_v2.json")
    config = json.loads(config_path.read_text())
    if (
        subprocess.check_output(["git", "show", "HEAD:" + str(config_path)])
        != config_path.read_bytes()
    ):
        raise ValueError("commit workload before measurement")
    env = json.loads(Path("configs/v2/ra_envelope.json").read_text())
    if (
        shutil.disk_usage(".").free - config["output_bytes_max"]
        < env["minimum_free_disk_bytes"]
    ):
        raise BufferError("capacity output reservation exceeds free reserve")
    for p, sha in config["inputs"].items():
        if hashlib.sha256(Path(p).read_bytes()).hexdigest() != sha:
            raise ValueError("frozen workload input changed")
    report = compare(
        config, args.output, hashlib.sha256(config_path.read_bytes()).hexdigest()
    )
    print(json.dumps(report, indent=2))


def compare(config, output, config_sha256):
    output.mkdir(parents=True, exist_ok=False)
    results = []
    pool_started = time.perf_counter()
    shared_pool = mp.get_context("spawn").Pool(2, initializer=initialize_worker)
    try:
        shared_pool.map_async(worker_ready, [0, 1]).get(config["task_timeout_seconds"])
        pool_startup_seconds = time.perf_counter() - pool_started
        # Exactly one offline guard for this process, one in each child initializer.
        with offline_runtime(ExecutionMode()):
            for n in config["assets"]:
                symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT"][:n]
                models = {
                    s: json.loads(
                        Path(f"artifacts/v2/m2-cached-001/{s}-models.json").read_text()
                    )["models"]
                    for s in symbols
                }
                rng = np.random.default_rng(config["seed"])
                features = rng.normal(size=(n, config["cycles"], 7))
                trace = json.loads(
                    Path(
                        f".evidence/full-capacity-001-r2/{n}-assets-5-experts-trace.json"
                    ).read_text()
                )
                baseline = None
                for workers in config["worker_counts"]:
                    started = time.perf_counter()
                    pool = shared_pool if workers > 1 else None
                    rows, metrics, clocks = [], [], []
                    for cycle in range(config["cycles"]):
                        before = time.perf_counter()
                        batch = [
                            dict(
                                id=f"{cycle}:{s}:{m['expert_id']}",
                                snapshot=m,
                                features=features[i, cycle : cycle + 1].tolist(),
                            )
                            for i, s in enumerate(symbols)
                            for m in models[s]
                        ]
                        answers = (
                            pool.map_async(job, batch).get(
                                config["task_timeout_seconds"]
                            )
                            if pool
                            else [job(p) for p in batch]
                        )
                        rows.extend(a[0] for a in answers)
                        metrics.extend(a[1] for a in answers)
                        clocks.append(time.perf_counter() - before)
                        if time.perf_counter() - started > config["phase_seconds_max"]:
                            raise TimeoutError("phase cap")
                    elapsed = time.perf_counter() - started
                    # Joint-account ordering stays serial/authoritative in both modes.
                    pipeline = Pipeline(symbols, policy="fixed_reference", fixture=True)
                    event_times, pipeline_cycles = [], []
                    cycle_started = None
                    for event in trace:
                        if event["id"].startswith("valuation"):
                            if cycle_started is not None:
                                pipeline_cycles.append(
                                    time.perf_counter() - cycle_started
                                )
                            cycle_started = time.perf_counter()
                        before = time.perf_counter()
                        pipeline.apply(event)
                        event_times.append(time.perf_counter() - before)
                    pipeline_cycles.append(time.perf_counter() - cycle_started)
                    if len(pipeline_cycles) != config["cycles"]:
                        raise ValueError("pipeline clock grouping mismatch")
                    end_to_end = [a + b for a, b in zip(clocks, pipeline_cycles)]
                    checkpoint = pipeline.checkpoint()
                    restore_started = time.perf_counter()
                    restored = Pipeline.restore(checkpoint)
                    if canonical(restored.checkpoint()) != canonical(checkpoint):
                        raise ValueError("joint checkpoint restore mismatch")
                    restore_seconds = time.perf_counter() - restore_started
                    stable = dict(
                        forecasts=rows,
                        checkpoint_hash=digest(checkpoint),
                        trace_hash=digest(trace),
                    )
                    if baseline is None:
                        baseline = stable
                    elif stable != baseline:
                        raise ValueError(
                            "serial/parallel deterministic outputs disagree"
                        )
                    (output / f"{n}-assets-{workers}-workers.json").write_text(
                        json.dumps(stable, sort_keys=True) + "\n"
                    )
                    results.append(
                        dict(
                            assets=n,
                            workers=workers,
                            cycles=config["cycles"],
                            auxiliary_return_forecasts=len(rows),
                            risk_forecasts=len(pipeline.forecasts),
                            model_refits=0,
                            deterministic_hash=digest(stable),
                            inference_elapsed_seconds=elapsed,
                            pipeline_cycle_seconds=percentiles(pipeline_cycles),
                            full_cycle_seconds=percentiles(end_to_end),
                            restore_seconds=restore_seconds,
                            first_cycle_seconds=clocks[0],
                            steady_cycle_seconds=percentiles(clocks[1:]),
                            inference_cycle_seconds=percentiles(clocks),
                            event_seconds=percentiles(event_times),
                            worker_cpu_seconds=sum(m["cpu_seconds"] for m in metrics),
                            max_process_rss_bytes=max(m["rss_bytes"] for m in metrics),
                            resource_pass=(
                                max(m["rss_bytes"] for m in metrics)
                                <= config["process_rss_bytes_max"]
                            ),
                            decision_latency_pass=percentiles(end_to_end)["p99"]
                            <= config["decision_p99_seconds_max"],
                            checkpoint_bytes=len(canonical(checkpoint)),
                            account_replay_events=len(trace),
                            independent_accounting="Existing joint ledger/cashbook replay guards retained",
                            ordered_account_commit=True,
                            live_transport=False,
                            source="fixed synthetic computational fixture",
                            startup_included=False,
                            output_hash=digest(rows),
                        )
                    )
    except BaseException:
        shared_pool.terminate()
        raise
    finally:
        shared_pool.close()
        shared_pool.join()
    report = dict(
        config_sha256=config_sha256,
        inputs=config["inputs"],
        pool_startup_seconds=pool_startup_seconds,
        guard_policy="one per process lifetime; first invalid timing run retained",
        results=results,
        serial_parallel_exact=True,
        model_refits=0,
        deployment_enabled=False,
        usd=0,
        interpretation="Compute-only auxiliary returns remain separate from24h variance; no statistical or strategy promotion",
    )
    (output / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    if sum(p.stat().st_size for p in output.iterdir()) > config["output_bytes_max"]:
        raise BufferError("output cap exceeded; evidence retained")
    return report


if __name__ == "__main__":
    main()
