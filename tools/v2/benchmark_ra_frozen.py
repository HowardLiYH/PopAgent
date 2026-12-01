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
from trading_agents.v2.execution_audit.frozen_capacity import job
from trading_agents.v2.full_pipeline.benchmark import percentiles
from trading_agents.v2.full_pipeline.runtime import Pipeline
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import digest, canonical


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output", type=Path, default=Path(".evidence/ra-capacity-001")
    )
    args = parser.parse_args()
    config_path = Path("configs/v2/ra_capacity_frozen.json")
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
    args.output.mkdir(parents=True, exist_ok=False)
    results = []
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
            pool = mp.get_context("spawn").Pool(workers) if workers > 1 else None
            rows, metrics, clocks = [], [], []
            try:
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
                        pool.map_async(job, batch).get(config["task_timeout_seconds"])
                        if pool
                        else [job(p) for p in batch]
                    )
                    rows.extend(a[0] for a in answers)
                    metrics.extend(a[1] for a in answers)
                    clocks.append(time.perf_counter() - before)
                    if time.perf_counter() - started > config["phase_seconds_max"]:
                        raise TimeoutError("phase cap")
            except BaseException:
                if pool:
                    pool.terminate()
                raise
            finally:
                if pool:
                    pool.close()
                    pool.join()
            elapsed = time.perf_counter() - started
            # Joint-account ordering stays serial/authoritative in both modes.
            with offline_runtime(ExecutionMode()):
                pipeline = Pipeline(symbols, policy="fixed_reference", fixture=True)
                event_times = []
                for event in trace:
                    before = time.perf_counter()
                    pipeline.apply(event)
                    event_times.append(time.perf_counter() - before)
                checkpoint = pipeline.checkpoint()
                restored = Pipeline.restore(checkpoint)
                if canonical(restored.checkpoint()) != canonical(checkpoint):
                    raise ValueError("joint checkpoint restore mismatch")
            stable = dict(
                forecasts=rows,
                checkpoint_hash=digest(checkpoint),
                trace_hash=digest(trace),
            )
            if baseline is None:
                baseline = stable
            elif stable != baseline:
                raise ValueError("serial/parallel deterministic outputs disagree")
            (args.output / f"{n}-assets-{workers}-workers.json").write_text(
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
                    elapsed_seconds=elapsed,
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
                    decision_latency_pass=percentiles(clocks)["p99"]
                    <= config["decision_p99_seconds_max"],
                    checkpoint_bytes=len(canonical(checkpoint)),
                    account_replay_events=len(trace),
                    independent_accounting="Existing joint ledger/cashbook replay guards retained",
                    ordered_account_commit=True,
                    live_transport=False,
                    source="fixed synthetic computational fixture",
                    startup_included=True,
                    output_hash=digest(rows),
                )
            )
    report = dict(
        config_sha256=hashlib.sha256(config_path.read_bytes()).hexdigest(),
        inputs=config["inputs"],
        results=results,
        serial_parallel_exact=True,
        model_refits=0,
        deployment_enabled=False,
        usd=0,
        interpretation="Compute-only auxiliary returns remain separate from24h variance; no statistical or strategy promotion",
    )
    (args.output / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    if (
        sum(p.stat().st_size for p in args.output.iterdir())
        > config["output_bytes_max"]
    ):
        raise BufferError("output cap exceeded; evidence retained")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
