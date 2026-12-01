"""Offline revision comparison; no inferred event type/reference or new backtest."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import time
import zipfile

import pandas as pd
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.source_clarification.settlement import (
    published_expressions,
    us_schedule,
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    if shutil.disk_usage(".").free < 6000000000:
        raise BufferError("disk reserve")
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    revision = []
    with offline_runtime(ExecutionMode()):
        for symbol in ("XAUUSDT", "XAGUSDT", "CLUSDT", "BZUSDT"):
            name = f"{symbol}-fundingRate-2026-06.zip"
            fresh = Path(".evidence/free-settlement-source-001") / name
            old = Path(".evidence/xpr-funding-001") / name
            checksum = fresh.with_name(name + ".CHECKSUM").read_text().split()[0]
            if digest(fresh) != checksum:
                raise ValueError("source checksum mismatch")
            with zipfile.ZipFile(fresh) as z:
                rows = list(
                    csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode()))
                )
            revision.append(
                dict(
                    symbol=symbol,
                    sha256=digest(fresh),
                    old_sha256=digest(old),
                    identical_bytes=fresh.read_bytes() == old.read_bytes(),
                    rows=len(rows),
                    schema=list(rows[0]),
                    target_ms=1782273600000,
                    target_records=sum(
                        int(r["calc_time"]) == 1782273600000 for r in rows
                    ),
                    reference_field_present="markPrice" in rows[0],
                    classification_field_present="rateType" in rows[0],
                )
            )
        source = Path(".evidence/xpr-funding-001/events.parquet")
        events = pd.read_parquet(source)
        noncrypto = events[~events.symbol.isin(["BTCUSDT", "ETHUSDT", "SOLUSDT"])]
        missing_reference = int(noncrypto.reference.isna().sum())
        unknown_classification = int(
            (~noncrypto.classification.isin(["Regular", "Special"])).sum()
        )
        sources = ("faq_20261001", "clearing_73A_observed_20261201")
        expressions = {
            s: {
                kind: str(published_expressions(s, kind, 100, 1, "0.1"))
                for kind in ("cash", "stock", "combined")
            }
            for s in sources
        }
        schedules = {s: us_schedule(s, "2026-09-18") for s in sources}
    ledger = json.loads(
        Path(".evidence/free-settlement-source-001/requests.json").read_text()
    )
    result = dict(
        source_commit=commit,
        existing_events_sha256=digest(source),
        existing_events=len(events),
        tradfi_events=len(noncrypto),
        missing_tradfi_references=missing_reference,
        unknown_tradfi_classifications=unknown_classification,
        revision=revision,
        illustrative_input=dict(mark=100, dividend=1, additional_ratio="0.1"),
        raw_source_expressions=expressions,
        hypothetical_schedules=schedules,
        historical_source_resolution="UNRESOLVED: current expressions/schedules disagree; no dated event-specific rule selection",
        exact_tradfi_eligible=0,
        new_backtests=0,
        requests=len(ledger["requests"]),
        received_bytes=sum(r["received_bytes"] for r in ledger["requests"]),
        external_usd=0,
        seconds=time.monotonic() - start,
    )
    (args.output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
