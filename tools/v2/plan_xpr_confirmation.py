"""Development-only V3 planning arithmetic; never accesses reserved outcomes."""

import json
import math
from pathlib import Path
from statistics import NormalDist
import subprocess

import numpy as np
import pandas as pd

from trading_agents.v2.cross_asset.panel import DAY
from trading_agents.v2.cross_asset.xpr.risk import file_hash


def required_blocks(sd, alternative, boundary=0.0):
    if sd <= 0 or alternative <= boundary:
        return None
    z = NormalDist().inv_cdf(0.975) + NormalDist().inv_cdf(0.8)
    return math.ceil((z * sd / (alternative - boundary)) ** 2)


def block_summary(frame, block):
    series = frame.groupby("origin").difference.mean().sort_index()
    if series.empty:
        return {"blocks": 0, "sd": None}
    grid = np.arange(series.index.min(), series.index.max() + DAY, DAY)
    values = series.reindex(grid).to_numpy()
    means = []
    for i in range(0, (len(values) // block) * block, block):
        chunk = values[i : i + block]
        if np.isfinite(chunk).any():
            means.append(float(np.nanmean(chunk)))
    if len(means) < 2:
        return {"blocks": len(means), "sd": None}
    rng = np.random.default_rng(20261201)
    bootstrap = np.std(
        rng.choice(means, size=(2000, len(means)), replace=True), axis=1, ddof=1
    )
    return {
        "blocks": len(means),
        "sd": float(np.std(means, ddof=1)),
        "sd_resample_range": np.quantile(bootstrap, [0.025, 0.975]).tolist(),
        "block_means": means,
        "observed_dates": len(series),
        "calendar_days": len(grid),
        "limitation": "few presumed independent blocks; SD resampling range is descriptive, not validated dependence-robust coverage",
    }


def main():
    root = Path("artifacts/v2/xpr-planning-001-r2")
    root.mkdir(parents=True, exist_ok=False)
    source = Path(".evidence/xv-model-001/losses_cross.parquet")
    frame = pd.read_parquet(source)
    frame = frame[frame.primary_triple & (frame.age_bucket == "60-120")].copy()
    frame["difference"] = frame.V3_L - frame.V1_L
    instruments = json.loads(
        Path("artifacts/v2/xv-data-001/instruments.json").read_text()
    )
    frame["listing"] = frame.symbol.map(
        {
            s: (m["launch_ms"] // DAY * DAY if m["launch_ms"] is not None else None)
            for s, m in instruments.items()
        }
    )
    baseline = float(frame.groupby("origin").V1_Q.mean().mean())
    observed = -float(frame.groupby("origin").difference.mean().mean())
    small = 0.03 * baseline
    blocks = {str(b): block_summary(frame, b) for b in (7, 14, 28)}
    rows = []
    for block, info in blocks.items():
        for name, alternative in [
            ("small", small),
            ("moderate_half_observed", observed / 2),
            ("observed", observed),
        ]:
            for multiplier in (1, 1.5, 2):
                for boundary in (0.0, small):
                    n = required_blocks(info["sd"] * multiplier, alternative, boundary)
                    rows.append(
                        {
                            "block_days": int(block),
                            "sd_multiplier": multiplier,
                            "sd_assumption": info["sd"] * multiplier,
                            "alternative_name": name,
                            "alternative": alternative,
                            "decision_boundary": boundary,
                            "gap": alternative - boundary,
                            "blocks_required": n,
                            "calendar_days_if_independent": n * int(block)
                            if n
                            else None,
                            "fits_730_day_arithmetic_ceiling": n * int(block) <= 730
                            if n
                            else False,
                            "full_decision_power_established": False,
                        }
                    )
    exclusions = {}
    for group in ("asset_class", "listing"):
        exclusions[group] = {
            str(g): {
                "omitted_rows": len(part),
                "remaining_date_equal_difference": float(
                    frame[frame[group] != g].groupby("origin").difference.mean().mean()
                ),
                "remaining_block14": block_summary(frame[frame[group] != g], 14),
            }
            for g, part in frame.groupby(group)
        }
    per_class = frame.pivot_table(
        index="origin", columns="asset_class", values="difference", aggfunc="mean"
    )
    correlations = []
    names = list(per_class.columns)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            pair = per_class[[a, b]].dropna()
            correlations.append(
                {
                    "a": a,
                    "b": b,
                    "paired_dates": len(pair),
                    "correlation": float(pair[a].corr(pair[b]))
                    if len(pair) > 2
                    else None,
                }
            )
    result = {
        "run_id": "xpr-planning-001-r2",
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "source_sha256": file_hash(source),
        "script_sha256": file_hash(__file__),
        "source_commit_note": "base commit plus exact script hash; bounded offline worktree execution",
        "candidate": "V3",
        "control": "V1",
        "development_rows": len(frame),
        "dates": int(frame.origin.nunique()),
        "assets": int(frame.symbol.nunique()),
        "listing_dates": int(frame.listing.nunique()),
        "asset_classes": sorted(frame.asset_class.unique().tolist()),
        "baseline_Q": baseline,
        "observed_improvement": observed,
        "sesoi_3pct_baseline": small,
        "alpha_two_sided": 0.05,
        "illustrative_power": 0.8,
        "blocks": blocks,
        "sensitivity": rows,
        "leave_group_out": exclusions,
        "class_correlations": correlations,
        "legacy_reference_sd": 0.39236732332147034,
        "legacy_sd_V3_observed_blocks": required_blocks(0.39236732332147034, observed),
        "decision": "DEFER: no80percent full-decision power established, no approved prospective sample/horizon",
        "reserved_outcomes_opened": False,
        "new_market_requests": 0,
        "usd": 0,
        "dependence": "one venue only; shared-underlying cross-venue rows would be clustered, not independent listings; class correlations are descriptive pairwise diagnostics, not risk covariance",
    }
    (root / "planning.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k
                not in (
                    "blocks",
                    "sensitivity",
                    "leave_group_out",
                    "class_correlations",
                )
            },
            indent=2,
        )
    )
    print("SD and blocks", [(b, x["blocks"], x["sd"]) for b, x in blocks.items()])
    print(
        "14-day planning",
        [
            (
                r["alternative_name"],
                r["sd_multiplier"],
                r["decision_boundary"],
                r["blocks_required"],
                r["calendar_days_if_independent"],
            )
            for r in rows
            if r["block_days"] == 14
        ],
    )


if __name__ == "__main__":
    main()
