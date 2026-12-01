"""Execute the single frozen flow-to-variance experiment from cached native data."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time

import numpy as np
import pandas as pd

from trading_agents.v2.full_pipeline.microstructure import read_flow, flow_window
from trading_agents.v2.options_intelligence.study import rolling_study, score_study


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(out, artifact):
    start = time.monotonic()
    out.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    protocol = json.loads(Path("configs/v2/full_flow_frozen.json").read_text())
    manifest = Path("artifacts/v2/xv-data-001/sources.json")
    if (
        sha(manifest) != protocol["source_manifest_sha256"]
        or sha(".evidence/xv-model-001/daily_examples.parquet")
        != protocol["price_input_sha256"]
    ):
        raise ValueError("immutable input mismatch")
    sources = [
        s
        for s in json.loads(manifest.read_text())
        if s["symbol"] in protocol["symbols"]
        and any(f"-{year}-" in s["path"] for year in ["2024", "2025"])
    ]
    (out / "sources.json").write_text(json.dumps(sources, indent=2) + "\n")
    rows = {s: {} for s in protocol["symbols"]}
    for source in sources:
        for row in read_flow(source):
            existing = rows[source["symbol"]].get(row["boundary"])
            if existing is not None and existing != row:
                raise ValueError("conflicting source bar")
            rows[source["symbol"]][row["boundary"]] = row
    base = pd.read_parquet(".evidence/xv-model-001/daily_examples.parquet")
    first = int(pd.Timestamp("2024-01-01", tz="UTC").timestamp() * 1000)
    end = int(pd.Timestamp("2026-01-01", tz="UTC").timestamp() * 1000)
    base = base[
        base.symbol.isin(protocol["symbols"])
        & (base.origin >= first)
        & (base.origin < end)
    ]
    features = []
    for r in base.itertuples():
        feature = flow_window(rows[r.symbol], r.origin)
        if feature is not None:
            features.append(dict(symbol=r.symbol, origin=r.origin, **feature))
    panel = base.merge(
        pd.DataFrame(features), on=["symbol", "origin"], validate="one_to_one"
    )
    panel.to_parquet(out / "panel.parquet", index=False)
    forecasts, fits, exclusions = rolling_study(
        panel, protocol["symbols"], "flow_feature", include_static=True
    )
    if (
        len(fits) > protocol["fits_max"]
        or time.monotonic() - start > protocol["max_seconds"]
    ):
        raise RuntimeError("frozen fit/time cap")
    forecasts.to_parquet(out / "all_predictions.parquet", index=False)
    with (out / "fits.jsonl").open("x") as f:
        for fit in fits:
            f.write(json.dumps(fit, sort_keys=True, allow_nan=False) + "\n")
    (out / "exclusions.json").write_text(json.dumps(exclusions, indent=2) + "\n")
    evaluation = forecasts[
        forecasts.origin >= int(pd.Timestamp("2025-01-01", tz="UTC").timestamp() * 1000)
    ]
    scores, result = score_study(evaluation)
    scores.to_parquet(out / "predictions.parquet", index=False)
    p = scores.pivot(
        index=["symbol", "origin", "scope"], columns="variant", values="forecast"
    )
    static_error = float(np.max(np.abs(p.price - p.static)))
    result.update(
        run_id=out.name,
        fits=len(fits),
        raw_bars={s: len(v) for s, v in rows.items()},
        panel_rows=len(panel),
        evaluation_dates=int(scores.origin.nunique()),
        evaluation_asset_dates=int(
            scores[["symbol", "origin"]].drop_duplicates().shape[0]
        ),
        static_forecast_max_error=static_error,
        seconds=time.monotonic() - start,
        external_usd=0,
        market_requests=0,
        promotion=False,
    )
    (artifact / "results.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    receipt = {
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "protocol_sha256": sha("configs/v2/full_flow_frozen.json"),
        "source_manifest_sha256": sha(manifest),
        "sources": sources,
        "files": [
            dict(path=str(p), sha256=sha(p), bytes=p.stat().st_size)
            for p in sorted(out.iterdir())
        ],
    }
    if sum(r["bytes"] for r in receipt["files"]) > 2000000000:
        raise RuntimeError("evidence cap")
    (artifact / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    args = parser.parse_args()
    main(args.output, args.artifact)
