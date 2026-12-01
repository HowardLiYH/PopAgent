"""Run the frozen B/C family offline with bounded, lossless case bundles."""

import argparse
import hashlib
import json
import lzma
from pathlib import Path
import resource
import subprocess
import sys
import time
import traceback

import pandas as pd

from trading_agents.v2.execution_fidelity.marks import MarkBook
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import canonical, digest
from trading_agents.v2.rule_execution.replay import run_case
from trading_agents.v2.rule_execution.resources import guard


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1_000_000), b""):
            h.update(b)
    return h.hexdigest()


def pinned_inputs(root):
    er = json.loads((root / "configs/v2/er_frozen.json").read_text())
    cfgpath = root / er["reference_config"]
    if sha(cfgpath) != er["reference_config_sha256"]:
        raise ValueError("changed EF config")
    cfg = json.loads(cfgpath.read_text())
    source = root / ".evidence/ef-inputs-001"
    if sha(source / "manifest.json") != er["input_manifest_sha256"]:
        raise ValueError("changed input manifest")
    manifest = json.loads((source / "manifest.json").read_text())
    for name, row in manifest["files"].items():
        if sha(source / name) != row["sha256"]:
            raise ValueError("changed normalized input " + name)
    return er, cfg, source


def execute(scenario, output, artifact):
    root = Path(".")
    er, cfg, source = pinned_inputs(root)
    env = json.loads(Path("configs/v2/er_envelope.json").read_text())
    for name in ["configs/v2/er_frozen.json", "configs/v2/er_envelope.json"]:
        if (
            subprocess.check_output(["git", "show", "HEAD:" + name])
            != Path(name).read_bytes()
        ):
            raise ValueError("commit protocol before execution")
    subprocess.run(
        [
            "git",
            "diff",
            "--exit-code",
            "HEAD",
            "--",
            "trading_agents/v2/rule_execution",
            "tools/v2/run_er_benchmark.py",
        ],
        check=True,
        capture_output=True,
    )
    protected = json.loads(
        Path("artifacts/v2/er0-freeze-001/protected.json").read_text()
    )
    if any(sha(p) != h for p, h in protected["files"].items()):
        raise ValueError("changed protected input")
    for p, h in cfg["original_inputs"].items():
        if sha(p) != h:
            raise ValueError("changed original input " + p)
    before = guard(root, env)
    output.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    rows = []
    sizes = {}
    phase = start
    try:
        with offline_runtime(ExecutionMode()):
            marks = MarkBook(
                pd.read_parquet(source / "marks.parquet").to_dict("records")
            )
            trades = pd.read_parquet(source / "trades.parquet").to_dict("records")
            fund = pd.read_parquet(source / "funding.parquet").to_dict("records")
            for case in er["run_family"]:
                phase = time.monotonic()
                tape = pd.read_parquet(
                    source / (case["run_id"] + "-decisions.parquet")
                ).to_dict("records")
                result, bundle = run_case(
                    case,
                    cfg,
                    (marks, trades, fund, tape),
                    er["scenarios"][scenario],
                    scenario,
                    start + env["phase_seconds_max"],
                )
                expected = [
                    None
                    if case["policy"] == "P0"
                    or not hasattr(r.get("weights"), "__len__")
                    else digest(
                        dict(
                            origin=int(r["origin"]),
                            symbols=list(r["symbols"]),
                            weights=[float(w) for w in r["weights"]],
                        )
                    )
                    for r in tape
                ]
                if (
                    result["frozen_weight_sequence_hash"] != digest(expected)
                    or result["days"] != 365
                    or len(bundle["decisions"]) != 365
                ):
                    raise ValueError("changed frozen decision tape or dates")
                data = lzma.compress((canonical(bundle) + "\n").encode(), preset=6)
                # Reserve archive, fresh extraction and source-driven reproduction of every case.
                existing = sum(
                    p.stat().st_size
                    for p in Path(".evidence").glob("er-replay-*/*.json.xz")
                )
                guard(root, env, additional=3 * existing + 4 * len(data))
                target = output / (result["run_id"] + ".json.xz")
                with target.open("xb") as f:
                    f.write(data)
                sizes[target.name] = dict(
                    bytes=len(data), sha256=hashlib.sha256(data).hexdigest()
                )
                rows.append(result)
                # A progress receipt is separate from immutable case evidence.
                (artifact / "progress.json").write_text(
                    json.dumps(
                        dict(completed=len(rows), last_run=result["run_id"]), indent=2
                    )
                    + "\n"
                )
                print(
                    json.dumps(
                        {
                            k: result[k]
                            for k in [
                                "run_id",
                                "return_pct",
                                "fills",
                                "admitted_orders",
                                "max_external_error",
                            ]
                        }
                        | {
                            "compressed_bytes": len(data),
                            "seconds": round(time.monotonic() - phase, 3),
                        }
                    ),
                    flush=True,
                )
                del bundle, data
    except Exception as exc:
        (artifact / "failure.json").write_text(
            json.dumps(
                dict(
                    error=repr(exc),
                    traceback=traceback.format_exc(),
                    completed=len(rows),
                ),
                indent=2,
            )
            + "\n"
        )
        raise
    receipt = dict(
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        scenario=scenario,
        runs=len(rows),
        seconds=time.monotonic() - start,
        peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        * (1 if sys.platform == "darwin" else 1024),
        before_stored_bytes=before["stored_bytes"],
        files=sizes,
        config_sha256=sha("configs/v2/er_frozen.json"),
        input_manifest_sha256=er["input_manifest_sha256"],
        market_requests=0,
        new_fits=0,
        usd=0,
        storage=guard(root, env),
    )
    for name, value in [("results.json", rows), ("receipt.json", receipt)]:
        with (artifact / name).open("x") as f:
            f.write(json.dumps(value, indent=2, allow_nan=False) + "\n")
    print(
        json.dumps(
            {k: v for k, v in receipt.items() if k not in ("files", "storage")},
            indent=2,
        ),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--scenario", choices=["B", "C"], required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--artifact", type=Path, required=True)
    args = p.parse_args()
    execute(args.scenario, args.output, args.artifact)
