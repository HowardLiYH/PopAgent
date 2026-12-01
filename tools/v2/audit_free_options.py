"""Cached-chain metadata audit, never a new efficacy study."""

import argparse
from collections import Counter
import hashlib
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import time

import pandas as pd
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.source_clarification.metadata import Fact, resolve, quote_quality


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    config_path = Path("configs/v2/free_options_facts.json")
    if (
        subprocess.check_output(["git", "show", "HEAD:" + str(config_path)])
        != config_path.read_bytes()
    ):
        raise ValueError("commit facts before audit")
    config = json.loads(config_path.read_text())
    source = Path(config["sample_path"])
    if hashlib.sha256(source.read_bytes()).hexdigest() != config["sample_hash"]:
        raise ValueError("changed historical input")
    if shutil.disk_usage(".").free < 6000000000:
        raise BufferError("disk reserve")
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    facts = [Fact(**{**row, "assets": tuple(row["assets"])}) for row in config["facts"]]
    with offline_runtime(ExecutionMode()):
        frame = pd.read_parquet(source)
        rows = frame.to_dict("records")
        flags = Counter()
        metadata = Counter()
        per_asset = {}
        details = []
        for symbol, group in frame.groupby("underlying"):
            contracts = group.native_id.nunique()
            hours = group.hour_start_ms.nunique()
            per_asset[symbol] = dict(
                rows=len(group),
                distinct_contracts=contracts,
                hours=hours,
                union_contract_hour_rectangle=contracts * hours,
                absent_union_cells=contracts * hours - len(group),
                actual_universe_complete=False,
                note="union rectangle is a diagnostic, not contemporaneous listing inventory",
                expiries=sorted(group.expiry_date.unique().tolist()),
            )
        for row in rows:
            quality = quote_quality(row)
            flags.update(quality)
            resolutions = {
                field: resolve(
                    facts,
                    field,
                    row["underlying"],
                    "unknown",
                    int(row["hour_start_ms"]),
                    int(row["conservative_summary_end_ms"]) + 1,
                    mode="retrospective_documented",
                )
                for field in (
                    "multiplier",
                    "exercise",
                    "premium_currency",
                    "settlement_currency",
                )
            }
            metadata.update({k + ":" + v["status"]: 1 for k, v in resolutions.items()})
            details.append(
                dict(
                    native_id=row["native_id"],
                    hour_start_ms=int(row["hour_start_ms"]),
                    quality_flags=quality,
                    metadata=resolutions,
                    exposure_eligible=False,
                    blocked_by=config["historical_unresolved"],
                )
            )
        assert all(d["metadata"]["multiplier"]["value"] is None for d in details)
        with gzip.open(args.output / "rows.jsonl.gz", "xt", encoding="utf-8") as f:
            for row in details:
                f.write(json.dumps(row, sort_keys=True) + "\n")
    result = dict(
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        sample_sha256=config["sample_hash"],
        fact_config_sha256=hashlib.sha256(config_path.read_bytes()).hexdigest(),
        rows=len(rows),
        asset_audit=per_asset,
        quality_flag_counts=dict(flags),
        metadata_status_counts=dict(metadata),
        oi_weighted_economic_coverage=None,
        oi_coverage_reason="historical OI unit/multiplier/clock unverified; do not invent weighted exposure",
        exposure_eligible_rows=0,
        market_requests=0,
        new_fits=0,
        external_usd=0,
        seconds=time.monotonic() - start,
        rows_sha256=hashlib.sha256(
            (args.output / "rows.jsonl.gz").read_bytes()
        ).hexdigest(),
        decision="current primary metadata verified; historical chain scope remains blocked; original O1 unchanged",
    )
    (args.output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
