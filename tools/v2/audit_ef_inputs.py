"""Pin complete crypto mark/trade/funding inputs and existing weight tapes offline."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

import pandas as pd
from trading_agents.v2.cross_asset.xpr.data import NativePrices
from trading_agents.v2.execution_fidelity.marks import HOUR, MarkBook, parse_mark_zip
from trading_agents.v2.guards import ExecutionMode, offline_runtime


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    cfg_path = Path("configs/v2/ef_benchmark_frozen.json")
    if (
        subprocess.check_output(["git", "show", "HEAD:" + str(cfg_path)])
        != cfg_path.read_bytes()
    ):
        raise ValueError("commit protocol first")
    cfg = json.loads(cfg_path.read_text())
    for p, h in cfg["original_inputs"].items():
        if sha(p) != h:
            raise ValueError("changed frozen input: " + p)
    if shutil.disk_usage(".").free < 6000000000:
        raise BufferError("disk reserve")
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    root = Path(".evidence/ef-marks-001")
    ledger = json.loads((root / "requests.json").read_text())
    if len(ledger["requests"]) != 78 or any(
        r["status"] != "success" for r in ledger["requests"]
    ):
        raise ValueError("complete successful fixed batch required")
    rows = []
    with offline_runtime(ExecutionMode()):
        for r in ledger["requests"]:
            p = root / r["name"]
            if sha(p) != r["sha256"]:
                raise ValueError("changed acquisition")
            if r["name"].endswith(".zip"):
                if (root / (r["name"] + ".CHECKSUM")).read_text().split()[0] != r[
                    "sha256"
                ]:
                    raise ValueError("checksum mismatch")
                rows += parse_mark_zip(
                    p.read_bytes(),
                    r["symbol"],
                    r["month"],
                    r["sha256"],
                    r["received_at"],
                )
        marks = MarkBook(rows)
        pd.DataFrame(rows).to_parquet(args.output / "marks.parquet", index=False)
        sources = json.loads(Path("artifacts/v2/xv-data-001/sources.json").read_text())
        needed = [
            r
            for r in sources
            if r["symbol"] in cfg["symbols"]
            and (
                r["original_file"].endswith("2024-12.zip")
                or "-2025-" in r["original_file"]
            )
        ]
        if len(needed) != 39:
            raise ValueError("exact matched trade source months")
        instruments = json.loads(
            Path("artifacts/v2/xv-data-001/instruments.json").read_text()
        )
        prices = NativePrices(needed, {s: instruments[s] for s in cfg["symbols"]})
        prices.frame.to_parquet(args.output / "trades.parquet", index=False)
        fund = pd.read_parquet(".evidence/xpr-funding-001/events.parquet")
        fund = fund[
            fund.symbol.isin(cfg["symbols"])
            & fund.effective_ms.ge(cfg["start_ms"])
            & fund.effective_ms.lt(cfg["end_ms"])
        ].copy()
        if (
            fund.duplicated(["symbol", "source_event_id"]).any()
            or fund.reference.isna().any()
            or not fund.classification.eq("Regular").all()
        ):
            raise ValueError("ineligible funding source")
        funding_counts = fund.groupby("symbol").size().to_dict()
        if funding_counts != {s: 1095 for s in cfg["symbols"]}:
            raise ValueError("incomplete funding")
        fund.to_parquet(args.output / "funding.parquet", index=False)
        per_asset = {}
        for s in cfg["symbols"]:
            boundaries = list(range(cfg["start_ms"] - HOUR, cfg["end_ms"] + HOUR, HOUR))
            for t in boundaries:
                marks.at(s, t, t + 300000)
                if prices.close(s, t) is None:
                    raise ValueError("unmatched native trade valuation")
            per_asset[s] = dict(
                raw_mark_rows=sum(r["symbol"] == s for r in rows),
                required_valuation_rows=len(boundaries),
                missing_marks=0,
                missing_native_closes=0,
                funding_events=funding_counts[s],
                first_boundary=boundaries[0],
                last_boundary=boundaries[-1],
            )
        tapes = []
        for case in cfg["run_family"]:
            old = Path(".evidence/xpr-replay-001-r2") / (
                case["run_id"] + "-decisions.parquet"
            )
            frame = pd.read_parquet(old)
            if len(frame) != 365 or frame.origin.duplicated().any():
                raise ValueError("wrong frozen decision tape")
            dest = args.output / old.name
            dest.write_bytes(old.read_bytes())
            tapes.append(dict(run_id=case["run_id"], rows=len(frame), sha256=sha(dest)))
    (args.output / "trade_sources.json").write_text(json.dumps(needed, indent=2) + "\n")
    result = dict(
        config_sha256=sha(cfg_path),
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        per_asset=per_asset,
        raw_mark_rows=len(rows),
        mark_source_objects=39,
        funding_rows=len(fund),
        frozen_weight_tapes=tapes,
        files={
            p.name: dict(sha256=sha(p), bytes=p.stat().st_size)
            for p in sorted(args.output.iterdir())
            if p.is_file()
        },
        requests=78,
        received_bytes=sum(r["received_bytes"] for r in ledger["requests"]),
        usd=0,
        seconds=time.monotonic() - start,
        historical_available_time="modeled boundary+5min; actual receipt retained separately",
        result="PASS for frozen hourly research use; no historical exchange-filter or intrahour liquidity certification",
    )
    (args.output / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in ("files", "frozen_weight_tapes")
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
