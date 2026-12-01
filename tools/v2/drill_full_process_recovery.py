"""Bounded outer supervisor for a self-killed synthetic writer; no services/collectors."""

import argparse
import json
from pathlib import Path
import signal
import subprocess
import sys
import time

from trading_agents.v2.full_pipeline.runtime import Pipeline
from trading_agents.v2.full_pipeline.durable import AtomicStore
from trading_agents.v2.provenance import canonical, digest


def main(output):
    output.mkdir(parents=True, exist_ok=False)
    store = AtomicStore(output / "state.json")
    p = Pipeline(["BTCUSDT"])
    p.apply(
        dict(namespace="test", id="first", kind="decision", known_ms=1, payload={}),
        store,
    )
    before = canonical(p.checkpoint())
    script = """import os,signal,sys
from trading_agents.v2.full_pipeline.runtime import Pipeline
from trading_agents.v2.full_pipeline.durable import AtomicStore
from trading_agents.v2.guards import ExecutionMode,offline_runtime
with offline_runtime(ExecutionMode()):
 s=AtomicStore(sys.argv[1]);p=Pipeline.from_store(s)
 try:p.apply(dict(namespace="test",id="next",kind="decision",known_ms=2,payload={}),s,interrupt=True)
 except InterruptedError:os.kill(os.getpid(),signal.SIGKILL)
"""
    root = Path(__file__).resolve().parents[2]
    started = time.monotonic()
    result = subprocess.run(
        [sys.executable, "-c", script, str(store.path.resolve())],
        cwd=root,
        env={
            "PYTHONPATH": str(root),
            "OPENBLAS_NUM_THREADS": "1",
            "OMP_NUM_THREADS": "1",
        },
        capture_output=True,
        timeout=20,
    )
    if result.returncode != -signal.SIGKILL:
        raise RuntimeError(
            "synthetic writer did not exit by injected SIGKILL: "
            + result.stderr.decode(errors="replace")[:1000]
        )
    recovered = Pipeline.from_store(store)
    assert canonical(recovered.checkpoint()) == before
    assert len(list(output.glob("*.pending-*"))) == 1
    receipt = {
        "synthetic_child_returncode": result.returncode,
        "committed_events_lost": 0,
        "checkpoint_exact": True,
        "pending_partial_files_retained": 1,
        "recovery_seconds": time.monotonic() - started,
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "checkpoint_hash": digest(recovered.checkpoint()),
        "child_network_guard": True,
        "parent_role": "bounded test supervisor only; no daemon or collector action",
        "external_usd": 0,
    }
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    main(parser.parse_args().output)
