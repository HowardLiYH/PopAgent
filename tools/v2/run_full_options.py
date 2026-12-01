"""Audit actual native options samples and execute only the frozen O1 comparison."""

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import time

import pandas as pd

from trading_agents.v2.options_intelligence.data import (
    archive_rows,
    index_snapshot,
    normalize_chain,
    DAY,
)
from trading_agents.v2.options_intelligence.study import rolling_study, score_study


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(output, artifact, ledger):
    started = time.monotonic()
    output.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    protocol = json.loads(Path("configs/v2/full_o1_frozen.json").read_text())
    source_ledger = json.loads(ledger.read_text())
    (output / "source_requests.json").write_bytes(ledger.read_bytes())
    index_rows, chains, sources = [], [], []
    for source in source_ledger:
        name = source["name"]
        if not name.endswith(".zip") or source["status"] != "success":
            continue
        if source["batch"] not in {
            "full-options-sample-001",
            "full-options-history-001",
        }:
            continue
        path = Path(".evidence/full-market-001") / source["batch"] / name
        sources.append(
            {
                "path": str(path),
                "sha256": source["sha256"],
                "received_at": source["received_at"],
                "bytes": source["received_bytes"],
            }
        )
        rows = archive_rows(path, source["sha256"])
        if "BVOLIndex" in name:
            date = name.removesuffix(".zip")[-10:]
            origin = int(pd.Timestamp(date, tz="UTC").timestamp() * 1000) + DAY
            row = index_snapshot(rows, origin)
            row.update(
                source_hash=source["sha256"],
                actual_archive_received_at=source["received_at"],
            )
            index_rows.append(row)
        else:
            received = int(
                dt.datetime.fromisoformat(source["received_at"]).timestamp() * 1000
            )
            chains.extend(
                normalize_chain(row, source["sha256"], received) for row in rows
            )
        if time.monotonic() - started > 2700:
            raise RuntimeError("phase time budget")
    index = pd.DataFrame(index_rows).sort_values("origin")
    if len(index) != 160 or index.origin.duplicated().any():
        raise ValueError("fixed160day source window not complete")
    index.to_parquet(output / "index.parquet", index=False)
    chain = pd.DataFrame(chains)
    chain.to_parquet(output / "chains.parquet", index=False)
    chain_audit = []
    for underlying, g in chain.groupby("underlying"):
        flags = {
            f: sum(f in values for values in g.quality_flags)
            for f in sorted({f for values in g.quality_flags for f in values})
        }
        chain_audit.append(
            {
                "underlying": underlying,
                "rows": len(g),
                "instruments": int(g.native_id.nunique()),
                "expiries": sorted(g.expiry_date.unique().tolist()),
                "strikes": int(g.strike.nunique()),
                "hours": int(g.hour_start_ms.nunique()),
                "missing_OI": int(g.openinterest_contracts.isna().sum()),
                "missing_mark_iv": int(g.mark_iv.isna().sum()),
                "flags": flags,
                "historical_multiplier_verified": False,
                "historical_OI_availability_verified": False,
                "GEX_eligible": False,
                "not_O1_history": True,
            }
        )
    prices = Path(protocol["price_input"])
    canonical = json.loads(Path("artifacts/v2/xv-model-001/archive.json").read_text())
    expected = next(r["sha256"] for r in canonical["files"] if r["path"] == str(prices))
    if file_hash(prices) != expected:
        raise ValueError("changed canonical price inputs")
    base = pd.read_parquet(prices)
    base = base[base.symbol.isin(protocol["symbols"])]
    eligible = index[index.eligible].rename(
        columns={"index_available_ms": "info_available_ms"}
    )
    panel = base.merge(
        eligible[["origin", "iv_feature", "info_available_ms"]],
        on="origin",
        how="inner",
        validate="many_to_one",
    )
    panel.to_parquet(output / "panel.parquet", index=False)
    predictions, fits, exclusions = rolling_study(
        panel, protocol["symbols"], "iv_feature", minimum_days=60, maximum_days=365
    )
    if predictions.empty or predictions.origin.nunique() < 56:
        raise ValueError("inadequate frozenO1support; preserve inputs, do not tune")
    scored, results = score_study(predictions)
    scored.to_parquet(output / "predictions.parquet", index=False)
    with (output / "fits.jsonl").open("x") as f:
        for fit in fits:
            f.write(json.dumps(fit, sort_keys=True, allow_nan=False) + "\n")
    (output / "exclusions.json").write_text(json.dumps(exclusions, indent=2) + "\n")
    results.update(
        {
            "run_id": output.name,
            "fits": len(fits),
            "source_days": len(index),
            "source_events": int(index.rows.sum()),
            "eligible_index_days": int(index.eligible.sum()),
            "chain_audit": chain_audit,
            "heldout": "chronological development only, already inspected native outcomes",
            "information": "sharedBTCoption-index factor forBTC/ETH; notETHIV orchain/OI",
            "first_origin": int(predictions.origin.min()),
            "last_origin": int(predictions.origin.max()),
            "new_market_requests_in_runner": 0,
            "external_usd": 0,
            "model_promotion": False,
        }
    )
    (artifact / "results.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    receipt = {
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "protocol_sha256": file_hash("configs/v2/full_o1_frozen.json"),
        "price_input_sha256": expected,
        "sources": sources,
        "seconds": time.monotonic() - started,
        "files": [
            {"path": str(p), "bytes": p.stat().st_size, "sha256": file_hash(p)}
            for p in sorted(output.iterdir())
            if p.is_file()
        ],
    }
    if sum(r["bytes"] for r in receipt["files"]) > 2000000000:
        raise RuntimeError("evidence size cap")
    (artifact / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in results.items() if k not in {"chain_audit"}}, indent=2
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument(
        "--ledger", type=Path, default=Path(".evidence/full-market-001/requests.json")
    )
    args = parser.parse_args()
    main(args.output, args.artifact, args.ledger)
