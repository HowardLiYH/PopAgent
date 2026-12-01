"""Hash-locked cached readiness audit; never refits or changes efficacy decisions."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

import pandas as pd
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.source_clarification.readiness import (
    paired_daily_differences,
    dependence_diagnostic,
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    config = Path("configs/v2/free_readiness_numerical.json")
    if (
        subprocess.check_output(["git", "show", "HEAD:" + str(config)])
        != config.read_bytes()
    ):
        raise ValueError("commit full diagnostic definition first")
    cfg = json.loads(config.read_text())
    for path, value in cfg["inputs"].items():
        if sha(path) != value:
            raise ValueError("changed cached input: " + path)
    if shutil.disk_usage(".").free < 6000000000:
        raise BufferError("disk reserve")
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    with offline_runtime(ExecutionMode()):
        matrix = json.loads(
            Path("artifacts/v2/full-c6-001/dataset_readiness.json").read_text()
        )["datasets"]
        diagnostics = []
        for study, path in [
            ("options", ".evidence/full-o1-001/predictions.parquet"),
            ("flow", ".evidence/full-flow-001/predictions.parquet"),
        ]:
            frame = pd.read_parquet(path)
            for scope in cfg["dependence"]["scopes"]:
                for variant in cfg["dependence"]["variants"][study]:
                    dates, diffs = paired_daily_differences(frame, scope, variant)
                    row = dependence_diagnostic(
                        diffs,
                        cfg["dependence"]["lag"],
                        cfg["dependence"]["numerical_zero_tolerance"],
                    )
                    row.update(
                        study=study,
                        scope=scope,
                        variant=variant,
                        baseline="price",
                        loss="Q",
                        first_origin_ms=int(dates.min()),
                        last_origin_ms=int(dates.max()),
                        paired_asset_dates=2 * len(dates),
                        full_14day_blocks=len(dates) // 14,
                    )
                    diagnostics.append(row)
        bars = pd.read_parquet(".evidence/xv-model-001/normalized.parquet")
        daily = pd.read_parquet(".evidence/xv-model-001/daily_examples.parquet")
        eligible = (
            daily.feature_valid
            & daily.target_valid
            & (daily.maturity <= cfg["as_of_ms"])
        )
        per_asset, supports = {}, []
        for symbol, group in daily.groupby("symbol"):
            raw = bars[bars.symbol == symbol]
            usable = daily[(daily.symbol == symbol) & eligible]
            supports.append(set(usable.origin))
            per_asset[symbol] = dict(
                raw_hourly_rows=len(raw),
                daily_candidate_rows=len(group),
                feature_valid_rows=int(group.feature_valid.sum()),
                target_valid_rows=int(group.target_valid.sum()),
                mature_target_rows=int(
                    (group.target_valid & (group.maturity <= cfg["as_of_ms"])).sum()
                ),
                usable_feature_and_mature_target_rows=len(usable),
                excluded_rows=len(group) - len(usable),
                first_usable_origin_ms=int(usable.origin.min()),
                last_usable_origin_ms=int(usable.origin.max()),
                source_versions=int(raw.source_hash.nunique()),
                earliest_actual_receipt=str(raw.received_at.min()),
                latest_actual_receipt=str(raw.received_at.max()),
                observed_event_clock=True,
                historical_available_clock="modeled +5min; not actual observed receipt",
                price_unit="USDT per " + str(raw.quantity_unit.iloc[0]),
                forecast_target="sum of squared native hourly log returns; not direction or mark variance",
            )
        shared = sorted(set.intersection(*supports))
        options = json.loads(
            Path("artifacts/v2/free-options-001/results.json").read_text()
        )
        settlement = json.loads(
            Path("artifacts/v2/free-settlement-001/results.json").read_text()
        )
        for row in matrix:
            name = row["dataset"]
            row["readiness_as_of"] = "2026-12-01; SF3 descriptive audit"
            if name in ("options_index", "native_taker_flow"):
                study = "options" if name == "options_index" else "flow"
                row["dependence_diagnostics"] = [
                    d for d in diagnostics if d["study"] == study
                ]
                row["effective_count_reason"] = (
                    "contrast-specific HAC diagnostics supplied; no universal exact IID count"
                )
            elif name == "XV_native_prices_existing":
                row.update(
                    per_asset=per_asset,
                    usable_rows=int(eligible.sum()),
                    mature_labels=int(
                        (daily.target_valid & (daily.maturity <= cfg["as_of_ms"])).sum()
                    ),
                    common_window=dict(
                        assets=len(supports),
                        dates=len(shared),
                        first_ms=shared[0],
                        last_ms=shared[-1],
                    ),
                    effective_count_reason="no new XV loss contrast selected; shared dates and date blocks, not asset-row IID count",
                )
            elif name == "BTC_ETH_option_chains_20231023":
                row.update(
                    quality_flags=options["quality_flag_counts"],
                    union_rectangles=options["asset_audit"],
                    units="native OI and Greeks: historical scale/multiplier/derivative basis unresolved",
                    effective_count_reason="one descriptive day, zero eligible exposure labels",
                )
            elif name == "XP_funding_existing":
                row.update(
                    fresh_archive_check=settlement["revision"],
                    unresolved_rule_conflicts=True,
                    effective_count_reason="accounting events have no forecast-loss ESS; exact TradFi rows remain0",
                )
            else:
                row["effective_count_reason"] = (
                    "not applicable without eligible matched predictive labels"
                )
        result = dict(
            config_sha256=sha(config),
            input_hashes=cfg["inputs"],
            datasets=matrix,
            diagnostics=diagnostics,
            new_fits=0,
            new_backtests=0,
            external_usd=0,
            market_requests=0,
            D05="partial: current branch lineage and diagnostics improved; older pilot lineage and source-specific clocks/rights remain incomplete",
            seconds=time.monotonic() - start,
        )
    (args.output / "readiness.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                diagnostics=len(diagnostics),
                datasets=len(matrix),
                xv_usable_rows=int(eligible.sum()),
                all13_common_dates=len(shared),
                seconds=result["seconds"],
                external_usd=0,
            )
        )
    )


if __name__ == "__main__":
    main()
