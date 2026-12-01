"""Describe actual band-depth/OI samples without inventing L2 or publication clocks."""

import argparse
import hashlib
import json
from pathlib import Path
import zipfile

import pandas as pd


def main(out, ledger):
    out.mkdir(parents=True, exist_ok=False)
    rows = json.loads(ledger.read_text())
    result = []
    (out / "source_requests.json").write_bytes(ledger.read_bytes())
    for r in rows:
        if r["batch"] != "full-micro-sample-001" or not r["name"].endswith(".zip"):
            continue
        path = Path(".evidence/full-market-001") / r["batch"] / r["name"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != r["sha256"]:
            raise ValueError("changed source")
        with zipfile.ZipFile(path) as z:
            if len(z.namelist()) != 1 or z.infolist()[0].file_size > 10000000:
                raise ValueError("archive cap")
            with z.open(z.namelist()[0]) as f:
                df = pd.read_csv(f)
        kind = "band_depth" if "bookDepth" in r["name"] else "OI_positioning_metrics"
        key = "timestamp" if kind == "band_depth" else "create_time"
        times = pd.to_datetime(df[key])
        gaps = times.drop_duplicates().sort_values().diff().dt.total_seconds().dropna()
        summary = {
            "file": r["name"],
            "sha256": r["sha256"],
            "rows": len(df),
            "kind": kind,
            "columns": df.columns.tolist(),
            "unique_timestamp_strings": int(times.nunique()),
            "first_source_timestamp": str(times.min()),
            "last_source_timestamp": str(times.max()),
            "median_spacing_seconds": float(gaps.median()),
            "max_spacing_seconds": float(gaps.max()),
            "source_order_chronological": bool(times.is_monotonic_increasing),
            "actual_received_at": r["received_at"],
            "historical_publication_clock": "unverified",
            "research_predictive_enabled": False,
        }
        if kind == "band_depth":
            summary.update(
                bands=sorted(df.percentage.unique().tolist()),
                duplicate_keys=int(df.duplicated([key, "percentage"]).sum()),
                missing_values=int(df.isna().sum().sum()),
                negative_depth_rows=int(((df.depth < 0) | (df.notional < 0)).sum()),
                amount_semantics="coin depth and notional bands around mid documented; cumulative/side/timezone/version and exact notional currency unverified",
                l2_levels=False,
                OFI=False,
                spread_or_microprice_available=False,
            )
        else:
            summary.update(
                duplicate_keys=int(df.duplicated([key, "symbol"]).sum()),
                missing_values=int(df.isna().sum().sum()),
                nonpositive_OI_rows=int((df.sum_open_interest <= 0).sum()),
                amount_semantics="native source OI amount/value; contract/base conversion and exact value/reference convention unverified",
                account_identity_inference=False,
            )
        df.to_parquet(out / (r["name"].removesuffix(".zip") + ".parquet"), index=False)
        result.append(summary)
    (out / "audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    args = parser.parse_args()
    main(args.output, args.ledger)
