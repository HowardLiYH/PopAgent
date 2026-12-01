"""Supplement the readiness register with preserved pilot lineage; never refit."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3

import pandas as pd


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilots", type=Path, required=True)
    parser.add_argument(
        "--output", type=Path, default=Path(".evidence/ra-readiness-001")
    )
    args = parser.parse_args()
    env = json.loads(Path("configs/v2/ra_envelope.json").read_text())
    if shutil.disk_usage(".").free - 1_000_000 < env["minimum_free_disk_bytes"]:
        raise BufferError("readiness output reservation exceeds free reserve")
    receipts, matrices = {}, []
    for folder in ["free", "free/equal_robustness"]:
        root = args.pilots / folder
        manifest_path = root / "results/data_manifest.json"
        manifest = json.loads(manifest_path.read_text())
        receipts[str(manifest_path)] = sha(manifest_path)
        verified, total = 0, 0
        for item in manifest["items"]:
            raw = root / "data/raw" / item["file"]
            if sha(raw) != item["sha256"]:
                raise ValueError("pilot raw checksum mismatch: " + str(raw))
            verified += 1
            total += raw.stat().st_size
        quality_path = root / (
            "results/data_quality.json"
            if folder == "free"
            else "results/primary_data_quality.json"
        )
        quality = json.loads(quality_path.read_text())
        receipts[str(quality_path)] = sha(quality_path)
        patterns = (
            ["predictions_*.parquet"] if folder == "free" else ["*_forecasts.parquet"]
        )
        tables = []
        for pattern in patterns:
            for path in sorted((root / "artifacts").glob(pattern)):
                f = pd.read_parquet(path)
                receipts[str(path)] = sha(path)
                good = f.dropna()
                tables.append(
                    dict(
                        file=path.name,
                        rows=len(f),
                        complete_forecast_target_rows=len(good),
                        first=str(good.index.min()),
                        last=str(good.index.max()),
                        columns=list(f.columns),
                        unique_clocks=bool(f.index.is_unique),
                        excluded_rows=len(f) - len(good),
                    )
                )
        matrices.append(
            dict(
                dataset=folder,
                raw_archive_files_verified=verified,
                archive_bytes=total,
                archive_manifest_sha256=sha(manifest_path),
                raw_rows_and_gaps=quality,
                usable_saved_forecasts=tables,
                mature_labels="Saved historical target rows through Oct2026; all predate audit; not a fresh sample",
                effective_iid_sample_count=None,
                dependence="Correlated/overlapping horizons and assets; retain original block inference, no new independent-count claim",
                units="Native USDT prices; base-asset volume; funding rate per stated interval; fractional return forecasts",
                clocks="Retrospective modeled feature/label availability; actual archive acquisition2026 in source manifest, no historical receipt proof",
                license="Retained Binance personal noncommercial historical research scope; no operational rights inferred",
                cost_usd=0,
                status="Preserved exploratory results; no execution certification",
            )
        )
    hl = args.pilots / "hyperliquid"
    manifest_path = hl / "results/history_manifest.json"
    old = json.loads(manifest_path.read_text())
    cutoff = int(pd.Timestamp(old["cutoff_exclusive"]).timestamp() * 1000)
    receipts[str(manifest_path)] = sha(manifest_path)
    verified = {}
    connection = sqlite3.connect(
        (hl / "state/observations.sqlite").as_uri() + "?mode=ro", uri=True
    )
    connection.execute("PRAGMA query_only=ON")
    connection.execute("BEGIN")
    try:
        for coin, expected in old["assets"].items():
            checked = {}
            for kind, name, clock in [
                ("candle", "candles", "T"),
                ("funding", "funding", "time"),
            ]:
                rows = [
                    json.loads(row[0])
                    for row in connection.execute(
                        "select payload from records where kind=? and coin=? order by time,key",
                        (kind, coin),
                    )
                ]
                rows = [r for r in rows if int(r[clock]) < cutoff]
                digest = hashlib.sha256(
                    json.dumps(
                        rows, sort_keys=True, separators=(",", ":"), allow_nan=False
                    ).encode()
                ).hexdigest()
                if digest != expected[name + "_sha256"]:
                    raise ValueError("frozen Hyperliquid history changed")
                checked[name] = dict(rows=len(rows), sha256=digest)
            verified[coin] = checked
    finally:
        connection.rollback()
        connection.close()
    forecasts_path = hl / "results/historical_diagnostic_forecasts.csv"
    forecasts = pd.read_csv(forecasts_path)
    receipts[str(forecasts_path)] = sha(forecasts_path)
    usable = {
        coin: dict(
            rows=len(g),
            complete_rows=len(g.dropna()),
            first=g.decision_utc.min(),
            last=g.decision_utc.max(),
        )
        for coin, g in forecasts.groupby("coin")
    }
    matrices.append(
        dict(
            dataset="hyperliquid_frozen_history",
            raw=verified,
            usable=usable,
            effective_iid_sample_count=None,
            dependence="359 shared four-hour decisions per asset; correlated assets/dates, original7dayblock inference retained",
            units="Native quote prices, hourly funding fractions, four-hour fractional trade-open return",
            clocks="Frozen historical cutoff checked against read-only database; original actual receipts differ from modeled historical availability",
            gaps="Original full three-component flow/oracle gate remains missing; current collector totals are not matched usable hours",
            license="Existing frozen pilot read-only scope; new source rights unverified",
            cost_usd=0,
            mature_labels="All saved targets predate cutoff; no prospective outcomes opened",
            status="Two-component forecast diagnostic only",
        )
    )
    forward = args.pilots / "free/forward/results/status.json"
    status = json.loads(forward.read_text())
    receipts[str(forward)] = sha(forward)
    matrices.append(
        dict(
            dataset="cancelled_binance_forward",
            observations=status["audit"]["observations"],
            prediction_batches=status["prediction_batches"],
            simulated_fills=status["simulated_fills"],
            completed_decisions=status["completed_decisions"],
            missed_decisions=status["missed_decisions"],
            asof=status["generated_at"],
            effective_iid_sample_count=0,
            mature_prediction_labels=0,
            units="Public source observations and simulated USDT accounts",
            clocks="Actual receipt/event journal; cancelled, no new invocation",
            license="Original public personal research scope only",
            cost_usd=0,
            status="Disabled; zero scientific forecast sample",
        )
    )
    previous = Path("artifacts/v2/free-readiness-001/readiness.json")
    receipts[str(previous)] = sha(previous)
    prior = json.loads(previous.read_text())
    for ds in prior["datasets"]:
        if ds.get("version_manifest") and ds.get("manifest_sha256"):
            if sha(Path(ds["version_manifest"])) != ds["manifest_sha256"]:
                raise ValueError("prior readiness manifest changed")
    result = dict(
        previous_seven_groups=prior["datasets"],
        supplemental_groups=matrices,
        input_hashes=receipts,
        original_HL_history_verified=True,
        new_fits=0,
        new_backtests=0,
        new_requests=0,
        usd=0,
        scope="Readiness register maintenance; unknown clocks/rights/effective counts remain unknown, not admitted sources",
        later_crypto_execution="RA2 exact-input archive/results cover matched2025 trades/marks/funding and fee/rule/liquidity unknowns",
        prospective_collector="RA3 aggregate snapshot; not5000matchedflowhours",
    )
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                groups=len(prior["datasets"]) + len(matrices),
                verified_raw_files=sum(
                    x.get("raw_archive_files_verified", 0) for x in matrices
                ),
                hl_history="exact",
                models_refit=0,
            )
        )
    )


if __name__ == "__main__":
    main()
