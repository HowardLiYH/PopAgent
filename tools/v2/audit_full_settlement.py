"""Read existing XP receipts only. No new market queries or financial replay."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time

import pandas as pd

from trading_agents.v2.full_pipeline.readiness import (
    audit_settlements,
    exact_accounting_blockers,
)


def main(out):
    started = time.monotonic()
    out.mkdir(exist_ok=False)
    source = Path(".evidence/xpr-funding-001/events.parquet")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    archive = json.loads(
        Path("artifacts/v2/xpr-funding-001-r2/archive.json").read_text()
    )
    assert (
        next(r["sha256"] for r in archive["files"] if r["path"] == str(source))
        == digest
    )
    records = pd.read_parquet(source).to_dict("records")
    report = audit_settlements(records)
    for symbol, value in report.items():
        value["rate_unit"] = "dimensionless signed fraction per settlement event"
        value["exact_mode_blockers"] = exact_accounting_blockers(
            coverage=value,
            rights=symbol in {"BTCUSDT", "ETHUSDT", "SOLUSDT"},
            dated_rules=False,
            exceptional_inventory=False,
        )
        value["original_XP_scope_unchanged"] = True
    result = {
        "source_sha256": digest,
        "source_rows": len(records),
        "symbols": report,
        "market_requests": 0,
        "external_usd": 0,
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "seconds": time.monotonic() - started,
        "new_exact_reference_reconciliation": "not run: no new eligible reference input; preserve39 prior trials",
        "source_gate": "TradFi reference rights unresolved; no mark-bearing API payload requested",
    }
    (out / "readiness.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(
        json.dumps(
            {
                "rows": len(records),
                "gaps": {
                    s: r["gap_slots_between_equal_documented_intervals"]
                    for s, r in report.items()
                    if r["gap_slots_between_equal_documented_intervals"]
                },
                "pairs": sum(len(r["same_hour_pairs"]) for r in report.values()),
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    main(parser.parse_args().output)
