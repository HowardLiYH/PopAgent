"""Execute the frozen XP1 comparison using only pinned, archived native inputs."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import time

import numpy as np
import pandas as pd

from trading_agents.v2.cross_asset.panel import DAY
from trading_agents.v2.cross_asset.xpr.risk import (
    ArchivedProvider,
    NativeRiskPanel,
    covariance,
    file_hash,
)
from trading_agents.v2.cross_asset.xpr.scoring import score_group


def run(output, artifact):
    started = time.monotonic()
    output.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    config = json.loads(Path("configs/v2/xpr_frozen.json").read_text())
    root = Path(".evidence/xv-model-001")
    for entry in json.loads(Path("artifacts/v2/xv-model-001/archive.json").read_text())[
        "files"
    ]:
        if file_hash(entry["path"]) != entry["sha256"]:
            raise ValueError("changed canonical XV input: " + entry["path"])
    instruments = json.loads(
        Path("artifacts/v2/xv-data-001/instruments.json").read_text()
    )
    provider = ArchivedProvider(root, instruments)
    panel = NativeRiskPanel(pd.read_parquet(root / "normalized.parquet"), instruments)
    all_rows, forecast_rows, exclusions = [], [], []
    for sample, mapping in provider.rows.items():
        symbols = (
            config["symbols"] if sample == "cross" else config["baskets"]["crypto3"]
        )
        dates = sorted({t for s, t in mapping})
        predictions = {}
        for t in dates:
            for s in symbols:
                row = mapping.get((s, t))
                item = {
                    "sample": sample,
                    "kind": "individual",
                    "basket": s,
                    "symbol": s,
                    "origin": t,
                    "target": row["target"] if row else np.nan,
                    "age_group": row["age_bucket"] if row else "missing",
                    "asset_class": instruments[s]["asset_class"],
                    "listing_ms": instruments[s].get("launch_ms"),
                }
                for p in ("R0", "R1", "R2"):
                    f = provider.forecast(sample, s, t, p)
                    forecast_rows.append({"sample": sample, **asdict(f)})
                    predictions[s, t, p] = f.variance
                    item[p] = f.variance if f.variance is not None else np.nan
                all_rows.append(item)
        baskets = config["baskets"] if sample == "cross" else {"crypto3": symbols}
        for basket, universe in baskets.items():
            daily = panel.daily(universe)
            for t in dates:
                r, mature = panel.correlation(universe, t)
                target = daily.get(t)
                if r is None or target is None:
                    exclusions.append(
                        {
                            "sample": sample,
                            "basket": basket,
                            "origin": t,
                            "reason": "correlation_warmup"
                            if r is None
                            else "target_gap",
                            "mature_days": len(mature),
                        }
                    )
                    continue
                for direction in ("equal_long", "signed_60d"):
                    w = (
                        np.ones(len(universe))
                        if direction == "equal_long"
                        else panel.signs(universe, t)
                    ) / len(universe)
                    if not np.any(w):
                        exclusions.append(
                            {
                                "sample": sample,
                                "basket": basket,
                                "origin": t,
                                "reason": "zero_signed_basket",
                                "direction": direction,
                            }
                        )
                        continue
                    item = {
                        "sample": sample,
                        "kind": direction,
                        "basket": basket,
                        "symbol": basket,
                        "origin": t,
                        "target": float(w @ target @ w),
                        "age_group": "fixed_basket",
                        "asset_class": "mixed",
                        "listing_ms": None,
                        "mature_days": len(mature),
                        "max_covariance_maturity": mature[-1] + DAY + 300000,
                        "weights": json.dumps(w.tolist()),
                    }
                    for p in ("R0", "R1", "R2"):
                        v = [predictions.get((s, t, p)) for s in universe]
                        item[p] = (
                            float(w @ covariance(v, r) @ w)
                            if all(x is not None for x in v)
                            else np.nan
                        )
                    all_rows.append(item)
    frame = pd.DataFrame(all_rows)
    frame.to_parquet(output / "risk_rows.parquet", index=False)
    pd.DataFrame(forecast_rows).to_parquet(output / "forecasts.parquet", index=False)
    pd.DataFrame(exclusions).to_parquet(output / "exclusions.parquet", index=False)
    reports = {}
    for (sample, kind), g in frame.groupby(["sample", "kind"]):
        if kind == "individual":
            reports[f"{sample}/individual/all"] = score_group(g)
            for age, a in g.groupby("age_group"):
                reports[f"{sample}/individual/age/{age}"] = score_group(a)
            for symbol, a in g.groupby("symbol"):
                reports[f"{sample}/individual/asset/{symbol}"] = score_group(a)
        else:
            for basket, a in g.groupby("basket"):
                reports[f"{sample}/{kind}/{basket}"] = score_group(a)
    (artifact / "risk_scores.json").write_text(
        json.dumps(reports, indent=2, allow_nan=False) + "\n"
    )
    receipt = {
        "run_id": "xpr-risk-001",
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "config_sha256": file_hash("configs/v2/xpr_frozen.json"),
        "seconds": time.monotonic() - started,
        "new_fits": 0,
        "new_market_requests": 0,
        "usd": 0,
        "rows": len(frame),
        "forecast_contracts": len(forecast_rows),
        "basket_exclusions": len(exclusions),
        "files": [
            {"path": str(p), "sha256": file_hash(p), "bytes": p.stat().st_size}
            for p in sorted(output.glob("*"))
        ],
        "known_limit": "historical modeled availability; native trade proxies; inspected development, no promotion",
    }
    (artifact / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: v for k, v in receipt.items() if k != "files"}, indent=2))
    print(
        "Basket summaries",
        json.dumps(
            {
                k: {
                    "dates": v["dates"],
                    "q": {p: a["normalized_qlike"] for p, a in v["policies"].items()},
                }
                for k, v in reports.items()
                if "/equal_long/" in k
            }
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(".evidence/xpr-risk-001"))
    parser.add_argument(
        "--artifact", type=Path, default=Path("artifacts/v2/xpr-risk-001")
    )
    args = parser.parse_args()
    run(args.output, args.artifact)
