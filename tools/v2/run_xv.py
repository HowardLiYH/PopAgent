"""Run the entire frozen XV experiment offline; complete outputs stay local."""

import argparse
import datetime as dt
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from trading_agents.v2.cross_asset.panel import daily_examples, load_panel  # noqa: E402
from trading_agents.v2.cross_asset.runner import offline, run_study  # noqa: E402
from trading_agents.v2.provenance import digest, file_digest  # noqa: E402


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=".evidence/xv-model-001")
    parser.add_argument("--artifact", default="artifacts/v2/xv-model-001")
    args = parser.parse_args()
    out, artifact = Path(args.output), Path(args.artifact)
    if out.exists():
        raise SystemExit("Use a new run directory; never overwrite outcomes")
    config = json.loads(Path("configs/v2/xv_frozen.json").read_text())
    # The executable implementation is fixed too: config is provenance, not tuning.
    expected = {
        "ridge_common": 0.01,
        "ridge_deviation": 0.1,
        "eps": 1e-12,
        "ewma_decay": 0.94,
        "bar_delay_ms": 300000,
        "feature_days": [1, 7, 30],
    }
    if any(config[k] != v for k, v in expected.items()):
        raise SystemExit("Frozen executable/config mismatch")
    source = Path("artifacts/v2/xv-data-001/sources.json")
    instruments_path = Path("artifacts/v2/xv-data-001/instruments.json")
    instruments = json.loads(instruments_path.read_text())
    inputs = {
        str(p): file_digest(p)
        for p in [source, instruments_path, Path("configs/v2/xv_frozen.json")]
    }
    code = sorted(Path("trading_agents/v2/cross_asset").glob("*.py")) + [Path(__file__)]
    inputs.update(
        {
            str(p.relative_to(ROOT) if p.is_absolute() else p): file_digest(p)
            for p in code
        }
    )
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    offline()
    begin, cpu = time.monotonic(), time.process_time()
    deadline = begin + 2700
    out.mkdir(parents=True)
    artifact.mkdir(parents=True, exist_ok=True)
    write(
        out / "run_inputs.json",
        {
            "source_commit": commit,
            "inputs": inputs,
            "config": config,
            "start_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        },
    )
    panel = load_panel(source, instruments_path)
    panel.to_parquet(out / "normalized.parquet", index=False)
    examples = pd.concat(
        [daily_examples(g, instruments[s]) for s, g in panel.groupby("symbol")],
        ignore_index=True,
    )
    examples.to_parquet(out / "daily_examples.parquet", index=False)
    quality = []
    for symbol, g in examples.groupby("symbol"):
        bars = panel[panel.symbol.eq(symbol)]
        quality.append(
            {
                "symbol": symbol,
                "daily_origins": len(g),
                "complete_features": int(g.feature_valid.sum()),
                "complete_targets": int(g.target_valid.sum()),
                "pending_or_invalid_targets": int((~g.target_valid).sum()),
                "prelisting_or_ambiguous_bars": int(
                    bars.rule_flags.str.contains("prelisting_or").sum()
                ),
                "partial_launch_bars": int(
                    bars.rule_flags.str.contains("partial_launch").sum()
                ),
            }
        )
    write(artifact / "quality.json", quality)
    legacy = examples[examples.symbol.isin(["BTCUSDT", "ETHUSDT", "SOLUSDT"])].copy()
    jobs = [
        ("legacy", legacy, config["legacy_start"], config["legacy_end"], None, None),
        ("cross", examples, config["cross_start"], config["cross_end"], None, None),
    ]
    jobs += [
        (
            f"emulated_{days}_{symbol}",
            legacy,
            config["legacy_start"],
            config["legacy_end"],
            symbol,
            days,
        )
        for days in config["emulation_days"]
        for symbol in sorted(legacy.symbol.unique())
    ]
    budgets = []
    for name, frame, start, end, target, cap in jobs:
        stamp = time.monotonic()
        forecasts, fits, availability = run_study(
            frame,
            name=name,
            start=start,
            end=end,
            source_hash=digest(inputs),
            root=out,
            deadline=deadline,
            target=target,
            cap=cap,
        )
        forecasts["score_as_of"] = int(
            dt.datetime.now(dt.timezone.utc).timestamp() * 1000
        )
        if (
            forecasts.loc[forecasts.target_valid, "maturity"]
            >= forecasts.loc[forecasts.target_valid, "score_as_of"]
        ).any():
            raise ValueError("unmatured scoring target")
        forecasts.to_parquet(out / (name + ".parquet"), index=False)
        with (out / "fits.jsonl").open("a") as f:
            for record in fits:
                f.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
        with (out / "availability.jsonl").open("a") as f:
            for record in availability:
                f.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
        budget = {
            "study": name,
            "seconds": time.monotonic() - stamp,
            "forecast_rows": len(forecasts),
            "fits": len(fits),
            "train_rows_min": min(f["rows"] for f in fits),
            "train_rows_max": max(f["rows"] for f in fits),
            "max_parameters": max(len(f["coefficients"]) for f in fits),
            "smearing_residual_clips": sum(f["residual_clips"] for f in fits),
        }
        budgets.append(budget)
        print(json.dumps(budget), flush=True)
        if sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) > 2_000_000_000:
            raise RuntimeError("XV local evidence budget")
    manifest = {
        str(p.relative_to(out)): {"bytes": p.stat().st_size, "sha256": file_digest(p)}
        for p in sorted(out.rglob("*"))
        if p.is_file()
    }
    write(
        artifact / "run.json",
        {
            "source_commit": commit,
            "inputs": inputs,
            "jobs": budgets,
            "model_seconds": time.monotonic() - begin,
            "cpu_seconds": time.process_time() - cpu,
            "peak_rss_platform_units": resource.getrusage(
                resource.RUSAGE_SELF
            ).ru_maxrss,
            "rss_units": "bytes on macOS, KiB on Linux",
            "platform": sys.platform,
            "local_bytes": sum(x["bytes"] for x in manifest.values()),
            "network": "socket/create_connection denied",
            "usd": 0,
            "complete_local_root": str(out.resolve()),
        },
    )
    # Detailed membership, including every fit, is archived with the full run.
    write(out / "complete_manifest.json", manifest)
    print("Complete model run; statistical aggregation remains separate.", flush=True)


if __name__ == "__main__":
    main()
