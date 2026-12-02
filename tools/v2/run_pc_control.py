"""Bounded offline PC analysis. Commit before --run; --reproduce never trains."""

import argparse
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import time
import traceback

import numpy as np
import pandas as pd

from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import canonical, digest
from trading_agents.v2.execution_fidelity.marks import MarkBook
from trading_agents.v2.rule_execution.replay import run_case
from trading_agents.v2.paper_control.archive import (
    restored_forecasts,
    risk_panel,
    SYMBOLS,
    sha,
)
from trading_agents.v2.paper_control.diagnostic import MODELS
from trading_agents.v2.paper_control.study import eligible_origins, analyze, tracking
from trading_agents.v2.paper_control.resources import guard


def encoded(value):
    return (canonical(value) + "\n").encode()


def output(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(value))


def preparations(root):
    frame, identity = restored_forecasts(root)
    panel = risk_panel(root)
    eligibility = eligible_origins(frame, panel)
    counts = dict(
        calendar_days=len(eligibility),
        raw_rows=len(frame),
        operational_dates=sum(e["operational_eligible"] for e in eligibility),
        diagnostic_dates=sum(e["diagnostic_eligible"] for e in eligibility),
        suppressed_dates=[
            e["origin"] for e in eligibility if not e["operational_eligible"]
        ],
    )
    marks = pd.read_parquet(root / ".evidence/ef-inputs-001/marks.parquet")
    fund = pd.read_parquet(root / ".evidence/ef-inputs-001/funding.parquet")
    identity["actual_mark_retrieval_times"] = sorted(
        marks.actual_received_at.unique().tolist()
    )
    identity["actual_funding_receipt_ms"] = sorted(fund.receipt_ms.unique().tolist())
    identity["historical_availability"] = (
        "modeled boundaries+5min; not observed historical receipts"
    )
    return frame, panel, eligibility, identity, counts


def execute(root, *, reproduce=False):
    root = Path(root)
    public, local = (
        root / "artifacts/v2/pc-control-001",
        root / ".evidence/pc-control-001",
    )
    if not reproduce:
        for path in (
            "tools/v2/run_pc_control.py",
            "trading_agents/v2/paper_control",
            "docs/v2/paper_completion/PROTOCOL.md",
        ):
            subprocess.run(
                ["git", "diff", "--exit-code", "HEAD", "--", path],
                cwd=root,
                check=True,
                capture_output=True,
            )
            tracked = subprocess.check_output(
                ["git", "ls-files", path], cwd=root, text=True
            )
            if not tracked.strip():
                raise ValueError("commit analysis before scoring")
        if local.exists() or public.exists():
            raise FileExistsError("never overwrite a PC attempt")
        before = guard(root, 110_000_000)
        local.mkdir(parents=True)
        public.mkdir(parents=True)
    else:
        before = None
    source_commit = (
        None
        if reproduce
        else subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip()
    )
    started = time.monotonic()
    try:
        with offline_runtime(ExecutionMode()):
            f, panel, eligibility, identity, counts = preparations(root)
            if not reproduce:
                output(public / "sample.json", counts)
                output(public / "identity.json", identity)
                output(local / "eligibility.json", eligibility)
            tapes, daily, summary = analyze(f, panel, eligibility)
            scores = daily.to_csv(index=False, float_format="%.17g").encode()
            if not reproduce:
                (public / "diagnostic.csv").write_bytes(scores)
                output(public / "diagnostic_summary.json", summary)
                output(local / "tapes.json", tapes)
            else:
                if (public / "diagnostic.csv").read_bytes() != scores or json.loads(
                    (public / "diagnostic_summary.json").read_text()
                ) != summary:
                    raise ValueError("nonidentical restored diagnostic")
                if json.loads((public / "identity.json").read_text()) != identity:
                    raise ValueError("nonidentical restored forecast receipt")
            source = root / ".evidence/ef-inputs-001"
            marks = MarkBook(
                pd.read_parquet(source / "marks.parquet").to_dict("records")
            )
            trades = pd.read_parquet(source / "trades.parquet").to_dict("records")
            funding = pd.read_parquet(source / "funding.parquet").to_dict("records")
            er = json.loads((root / "configs/v2/er_frozen.json").read_text())
            cfg = json.loads((root / "configs/v2/ef_benchmark_frozen.json").read_text())
            rows, receipts = [], []
            family = [(m, c) for c in (1, 2) for m in MODELS] + [("cash", 1)]
            for model, cost in family:
                phase = time.monotonic()
                case = dict(
                    run_id=f"pc-{model}-c{cost}",
                    policy="P0" if model == "cash" else "P1",
                    risk_policy=model,
                    cost_multiplier=cost,
                )
                tape = tapes["B0"] if model == "cash" else tapes[model]
                if model == "cash":
                    tape = [
                        dict(
                            origin=r["origin"],
                            symbols=SYMBOLS,
                            weights=[0.0, 0.0, 0.0],
                            reason="cash_control",
                        )
                        for r in tape
                    ]
                result, bundle = run_case(
                    case,
                    cfg,
                    (marks, trades, funding, tape),
                    er["scenarios"]["B"],
                    "B",
                    phase + 2700,
                )
                if result["days"] != 365 or len(bundle["decisions"]) != 365:
                    raise ValueError("calendar missing/reset")
                expected = [
                    None
                    if model == "cash" or r["weights"] is None
                    else digest(
                        dict(origin=r["origin"], symbols=SYMBOLS, weights=r["weights"])
                    )
                    for r in tape
                ]
                if digest(expected) != result["frozen_weight_sequence_hash"]:
                    raise ValueError("model weight tape changed")
                track = tracking(bundle, tape, marks)
                bundle["pc_tracking"] = track
                errors = [
                    r["tracking_l1"] for r in track if r["tracking_l1"] is not None
                ]
                result.update(
                    model=model,
                    mean_tracking_l1=float(np.mean(errors)) if errors else None,
                    max_tracking_l1=max(errors) if errors else None,
                )
                # Keep complete accepted journals locally; public summaries have no weights.
                data = lzma.compress(encoded(bundle), preset=6)
                name = f"{model}-c{cost}.json.xz"
                row = dict(
                    file=name,
                    bytes=len(data),
                    sha256=hashlib.sha256(data).hexdigest(),
                    canonical_sha256=digest(bundle),
                    weight_hash=result["frozen_weight_sequence_hash"],
                )
                if reproduce:
                    if sha(local / name) != row["sha256"]:
                        raise ValueError("non-byte-identical restored journal " + name)
                else:
                    guard(root, len(data) * 3 + 35_000_000)
                    (local / name).write_bytes(data)
                rows.append(result)
                receipts.append(row)
                print(
                    json.dumps(
                        dict(
                            case=name,
                            status="reproduced" if reproduce else "complete",
                            bytes=len(data),
                            seconds=round(time.monotonic() - phase, 2),
                        )
                    ),
                    flush=True,
                )
            if reproduce:
                if json.loads((public / "operational.json").read_text()) != rows:
                    raise ValueError("nonidentical restored operational summaries")
                return dict(
                    cases=len(rows),
                    forecasts="restored states/seed aggregation identical",
                    diagnostic="byte-identical CSV",
                    journals="all compressed bytes identical",
                    fits=0,
                    seconds=time.monotonic() - started,
                )
            output(public / "operational.json", rows)
            output(public / "journals.json", receipts)
            output(
                public / "receipt.json",
                dict(
                    source_commit=source_commit,
                    resource_before=before,
                    resource_after=guard(root),
                    seconds=time.monotonic() - started,
                    models=list(MODELS),
                    cases=len(rows),
                    fits=0,
                    seeds=[3701, 3702, 3703],
                    received_new_market_bytes=0,
                    live_or_scheduled_actions=0,
                ),
            )
    except Exception:
        if not reproduce:
            (local / "failure.txt").write_text(traceback.format_exc())
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--reproduce", action="store_true")
    args = parser.parse_args()
    if not (args.run ^ args.reproduce):
        parser.error("select exactly one of --run and --reproduce")
    result = execute(Path("."), reproduce=args.reproduce)
    if result:
        print(json.dumps(result))
