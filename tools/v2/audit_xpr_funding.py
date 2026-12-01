"""Validate the prelisted funding batch and preserve every raw event identity."""

from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import time

import pandas as pd

from trading_agents.v2.cross_asset.xpr.data import funding_records, funding_coverage
from trading_agents.v2.cross_asset.xpr.risk import file_hash


def main():
    started = time.monotonic()
    root = Path("artifacts/v2/xpr-funding-001-r2")
    root.mkdir(parents=True, exist_ok=False)
    plan = json.loads(Path("artifacts/v2/xpr-scope-001/funding_plan.json").read_text())
    ledger = json.loads(Path(".evidence/xpr-funding-001/requests.json").read_text())
    if ledger["plan_sha256"] != file_hash(
        "artifacts/v2/xpr-scope-001/funding_plan.json"
    ):
        raise ValueError("plan changed")
    records, objects = funding_records(plan, ledger)
    symbols = json.loads(Path("configs/v2/xpr_frozen.json").read_text())["symbols"]
    coverage = {}
    for sample, universe, lo, hi in [
        ("cross", symbols, "2026-04-07", "2026-11-01"),
        ("crypto2025", symbols[:3], "2025-01-01", "2026-01-01"),
    ]:
        start, end = [
            int(pd.Timestamp(s, tz="UTC").timestamp() * 1000) for s in (lo, hi)
        ]
        coverage[sample] = funding_coverage(records, universe, start, end)
    frame = pd.DataFrame([asdict(r) for r in records])
    event_path = Path(".evidence/xpr-funding-001/events.parquet")
    if event_path.exists():
        pd.testing.assert_frame_equal(frame, pd.read_parquet(event_path))
    else:
        frame.to_parquet(event_path, index=False)
    (root / "request_receipts.json").write_text(json.dumps(ledger, indent=2) + "\n")
    (root / "objects.json").write_text(json.dumps(objects, indent=2) + "\n")
    (root / "coverage.json").write_text(json.dumps(coverage, indent=2) + "\n")
    receipt = {
        "run_id": "xpr-funding-001-r2",
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "requests": len(ledger["requests"]),
        "received_bytes": sum(r["budget_bytes"] for r in ledger["requests"]),
        "usd": 0,
        "records": len(records),
        "objects": len(objects),
        "audit_seconds": time.monotonic() - started,
        "events_sha256": file_hash(".evidence/xpr-funding-001/events.parquet"),
    }
    (root / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))
    for sample, groups in coverage.items():
        print(
            sample,
            [
                (
                    s,
                    g["records"],
                    len(g["missing_nominal"]),
                    g["same_hour_extra_records"],
                    g["verified_funding_eligible"],
                )
                for s, g in groups.items()
            ],
        )


if __name__ == "__main__":
    main()
