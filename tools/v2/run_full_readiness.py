"""Bounded synthetic readiness receipts; never activates an actual logger."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import time

from trading_agents.v2.full_pipeline.prospective import ReadinessLog, DisabledLogger
from trading_agents.v2.full_pipeline.adapters import variance_packet
from trading_agents.v2.full_pipeline.capabilities import default_registry
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import digest

H = 3600000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    if shutil.disk_usage(".").free < 6000000000:
        raise BufferError("disk reserve")
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    packet = variance_packet(
        default_registry(),
        "BTCUSDT",
        2 * H,
        0.01,
        source_hash="a" * 64,
        feature_hash="b" * 64,
        feature_end=H,
        available_ms=2 * H - 2000,
    )
    packet["forecast"]["training_cutoff_ms"] = H
    base = dict(
        identifier="fixture",
        origin_ms=2 * H,
        packets=[packet],
        source_clocks=[
            dict(
                event_ms=H,
                published_ms=H + 300000,
                received_ms=H + 301000,
                availability_basis="observed",
                permission="synthetic only",
                source_hash="a" * 64,
            )
        ],
        process_start_ms=2 * H - 3000,
        process_end_ms=2 * H - 1000,
        now_ms=2 * H - 1,
    )
    variants = {
        "on_time": deepcopy(base),
        "late_disclosure": deepcopy(base),
        "late_processing": deepcopy(base),
        "missing_price": deepcopy(base),
        "modeled_clock": deepcopy(base),
    }
    variants["late_disclosure"]["source_clocks"][0]["received_ms"] = 2 * H + 1
    variants["late_processing"].update(
        process_start_ms=2 * H + 1, process_end_ms=2 * H + 2, now_ms=2 * H + 3
    )
    variants["missing_price"]["packets"] = []
    variants["modeled_clock"]["source_clocks"][0]["availability_basis"] = (
        "modeled_archive_lag"
    )
    decisions = {}
    with offline_runtime(ExecutionMode()):
        for name, slot in variants.items():
            path = args.output / (name + ".jsonl")
            log = ReadinessLog(path, enabled=True, synthetic=True)
            assert log.slot(**slot)
            original = path.read_bytes()
            slot["source_clocks"][0]["source_hash"] = "z" * 64
            assert path.read_bytes() == original
            first = log.log.records()[0]["record"]
            assert first["kind"] == (
                "forecast_slot" if name == "on_time" else "missed_slot"
            )
            decisions[name] = dict(
                kind=first["kind"],
                reasons=first["reasons"],
                original_prediction_hash=digest(first),
            )
            if name == "on_time":
                assert log.outcome("fixture", 0.02, 26 * H + 300000, 27 * H, "c" * 64)
                restarted = ReadinessLog(path, enabled=True, synthetic=True)
                assert not restarted.outcome(
                    "fixture", 0.02, 26 * H + 300000, 28 * H, "c" * 64
                )
                assert len(restarted.log.records()) == 2
                assert restarted.log.records()[0]["record"] == first
        try:
            ReadinessLog(args.output / "actual", enabled=True, synthetic=False)
        except DisabledLogger:
            actual_denied = True
        else:
            raise AssertionError("actual activation allowed")
        assert not (args.output / "actual").exists()
    receipt = dict(
        run_id="full-readiness-001",
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        scope="synthetic only; no collection, actual predictions or account",
        cases=decisions,
        actual_activation_denied=actual_denied,
        duplicate_score_applied=False,
        prediction_mutated=False,
        restart_exact=True,
        new_market_requests=0,
        external_usd=0,
        seconds=time.monotonic() - start,
        files=[
            dict(
                path=p.name,
                bytes=p.stat().st_size,
                sha256=__import__("hashlib").sha256(p.read_bytes()).hexdigest(),
            )
            for p in sorted(args.output.iterdir())
            if p.is_file()
        ],
    )
    assert (
        receipt["seconds"] < 2700
        and sum(r["bytes"] for r in receipt["files"]) < 1000000
    )
    (args.output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in receipt.items() if k not in ("cases", "files")}, indent=2
        )
    )


if __name__ == "__main__":
    main()
