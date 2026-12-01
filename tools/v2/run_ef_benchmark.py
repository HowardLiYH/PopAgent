"""Execute the frozen crypto fidelity family offline; no fitting or new hypotheses."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import traceback

import pandas as pd

from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import digest
from trading_agents.v2.execution_fidelity.marks import MarkBook
from trading_agents.v2.execution_fidelity.replay import run_case, fixed_fill_revaluation


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def execute(output, artifact):
    cfg_path = Path("configs/v2/ef_benchmark_frozen.json")
    for p in (cfg_path, Path("configs/v2/ef_envelope.json")):
        if subprocess.check_output(["git", "show", "HEAD:" + str(p)]) != p.read_bytes():
            raise ValueError("commit protocol before execution")
    subprocess.run(
        [
            "git",
            "diff",
            "--exit-code",
            "HEAD",
            "--",
            "trading_agents/v2/execution_fidelity",
            "tools/v2/run_ef_benchmark.py",
        ],
        check=True,
        capture_output=True,
    )
    cfg = json.loads(cfg_path.read_text())
    env = json.loads(Path("configs/v2/ef_envelope.json").read_text())
    for p, h in cfg["original_inputs"].items():
        if sha(p) != h:
            raise ValueError("changed baseline input: " + p)
    source_commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip()
    original_results = {
        r["run_id"]: r
        for r in json.loads(
            Path("artifacts/v2/xpr-replay-001-r2/results.json").read_text()
        )
    }
    root = Path(".evidence/ef-inputs-001")
    manifest = json.loads((root / "manifest.json").read_text())
    if sha(root / "manifest.json") != sha(
        Path("artifacts/v2/ef1-marks-001/inputs.json")
    ):
        raise ValueError("changed normalized input manifest")
    for name, r in manifest["files"].items():
        if sha(root / name) != r["sha256"]:
            raise ValueError("changed normalized file")
    if shutil.disk_usage(".").free < env["minimum_free_disk_bytes"]:
        raise BufferError("disk reserve")
    output.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    rows = []
    with offline_runtime(ExecutionMode()):
        marks = MarkBook(pd.read_parquet(root / "marks.parquet").to_dict("records"))
        trades = pd.read_parquet(root / "trades.parquet").to_dict("records")
        fund = pd.read_parquet(root / "funding.parquet").to_dict("records")
        for case in cfg["run_family"]:
            if shutil.disk_usage(".").free < env["minimum_free_disk_bytes"]:
                raise BufferError("disk reserve")
            phase = time.monotonic()
            try:
                tape = pd.read_parquet(
                    root / (case["run_id"] + "-decisions.parquet")
                ).to_dict("records")
                result = run_case(
                    case,
                    cfg,
                    (marks, trades, fund, tape),
                    output,
                    start + env["phase_seconds_max"],
                )
                decisions = pd.read_parquet(
                    output / (result["run_id"] + "-decisions.parquet")
                ).to_dict("records")
                expected = []
                for r in tape:
                    if case["policy"] == "P0" or not hasattr(
                        r.get("weights"), "__len__"
                    ):
                        expected.append(None)
                    else:
                        expected.append(
                            digest(
                                dict(
                                    origin=int(r["origin"]),
                                    symbols=list(r["symbols"]),
                                    weights=[float(w) for w in r["weights"]],
                                )
                            )
                        )
                if (
                    digest(expected) != result["frozen_weight_sequence_hash"]
                    or len(decisions) != 365
                ):
                    raise ValueError("frozen daily weight sequence changed")
                with gzip.open(
                    ".evidence/xpr-replay-001-r2/" + case["run_id"] + ".json.gz", "rt"
                ) as f:
                    bundle = json.load(f)
                fixed, fixed_daily, fixed_stats = fixed_fill_revaluation(
                    bundle, marks, cfg
                )
                fixed.to_parquet(
                    output / (result["run_id"] + "-fixed-fill.parquet"), index=False
                )
                fixed_daily.to_parquet(
                    output / (result["run_id"] + "-fixed-fill-daily.parquet"),
                    index=False,
                )
                old = original_results[case["run_id"]]
                result.update(
                    original_return_pct=old["return_pct"],
                    original_final_equity=old["final_equity"],
                    original_fills=old["fills"],
                    original_fees=old["fees"],
                    original_funding=old["funding"],
                    fixed_fill=fixed_stats,
                    adaptive_minus_original_equity=result["final_equity"]
                    - old["final_equity"],
                    adaptive_minus_fixed_fill_equity=result["final_equity"]
                    - fixed_stats["final_equity"],
                    weights_verified=True,
                    seconds=time.monotonic() - phase,
                )
                rows.append(result)
                (artifact / "results.json").write_text(
                    json.dumps(rows, indent=2, allow_nan=False) + "\n"
                )
                print(
                    json.dumps(
                        {
                            k: result[k]
                            for k in (
                                "policy",
                                "risk_policy",
                                "cost_multiplier",
                                "return_pct",
                                "original_return_pct",
                                "fills",
                                "max_external_error",
                                "seconds",
                            )
                        }
                    ),
                    flush=True,
                )
                # Reserve enough headroom for complete archives and fresh extraction.
                generated = sum(
                    p.stat().st_size for p in output.iterdir() if p.is_file()
                )
                if generated > 90000000:
                    raise BufferError("90MB run budget before archive/restore copies")
            except Exception as exc:
                (artifact / "failure.json").write_text(
                    json.dumps(
                        dict(
                            case=case,
                            error=repr(exc),
                            traceback=traceback.format_exc(),
                            completed_runs=len(rows),
                        ),
                        indent=2,
                    )
                    + "\n"
                )
                raise
    receipt = dict(
        source_commit=source_commit,
        config_sha256=sha(cfg_path),
        input_manifest_sha256=sha(root / "manifest.json"),
        runs=len(rows),
        seconds=time.monotonic() - start,
        market_requests=0,
        new_fits=0,
        usd=0,
        files={
            p.name: dict(bytes=p.stat().st_size, sha256=sha(p))
            for p in sorted(output.iterdir())
            if p.is_file()
        },
    )
    (artifact / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: v for k, v in receipt.items() if k != "files"}, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--artifact", type=Path, required=True)
    args = ap.parse_args()
    execute(args.output, args.artifact)
