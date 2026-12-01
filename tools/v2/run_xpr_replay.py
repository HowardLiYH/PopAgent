"""Execute every predeclared risk/direction/cost/accounting combination locally."""

import argparse
import itertools
import json
from pathlib import Path
import subprocess
import time
import traceback

import pandas as pd

from trading_agents.v2.cross_asset.xpr.historical import prepare, simulate
from trading_agents.v2.cross_asset.xpr.risk import file_hash
from trading_agents.v2.cross_asset.statistics import block_interval


def run(output, artifact):
    started = time.monotonic()
    deadline = started + 2700
    output.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    prepared = prepare()
    prepared[-1].to_parquet(output / "natural_common_coverage.parquet", index=False)
    results = []
    failures = []
    cases = prepared[1]["sample_modes"]
    for sample, mode in cases:
        settings = [("P0", "cash", 1)] + list(
            itertools.product(("P1", "P2"), ("R0", "R1", "R2"), (1, 2))
        )
        for policy, risk, cost in settings:
            phase = time.monotonic()
            try:
                row = simulate(
                    sample, mode, policy, risk, cost, prepared, output, deadline
                )
                row["elapsed_seconds"] = time.monotonic() - phase
                results.append(row)
                print(
                    json.dumps(
                        {
                            k: row[k]
                            for k in (
                                "run_id",
                                "return_pct",
                                "annualized_equity_vol",
                                "max_held_assets",
                                "fills",
                                "max_external_error",
                                "elapsed_seconds",
                            )
                        }
                    ),
                    flush=True,
                )
            except Exception as exc:
                failure = {
                    "sample": sample,
                    "mode": mode,
                    "policy": policy,
                    "risk_policy": risk,
                    "cost_multiplier": cost,
                    "error": repr(exc),
                    "traceback": traceback.format_exc(),
                }
                failures.append(failure)
                print(json.dumps(failure), flush=True)
                # A shared implementation failure is not permission to burn all remaining runs.
                (artifact / "failures.json").write_text(
                    json.dumps(failures, indent=2) + "\n"
                )
                raise
            (artifact / "results.json").write_text(
                json.dumps(results, indent=2, allow_nan=False) + "\n"
            )
            if sum(p.stat().st_size for p in output.glob("*")) > 2000000000:
                raise RuntimeError("phase evidence size cap")
    pairs = []
    for sample, mode in cases:
        for policy, cost in itertools.product(("P1", "P2"), (1, 2)):
            subset = [
                r
                for r in results
                if r["sample"] == sample
                and r["mode"] == mode
                and r["policy"] == policy
                and r["cost_multiplier"] == cost
            ]
            for control, candidate in itertools.combinations(subset, 2):
                a = pd.read_parquet(
                    output / (candidate["run_id"] + "-daily.parquet")
                ).set_index("origin")
                b = pd.read_parquet(
                    output / (control["run_id"] + "-daily.parquet")
                ).set_index("origin")
                if not a.index.equals(b.index):
                    raise ValueError("unmatched calendar returns")
                diff = (a["return"] - b["return"]) * 10000
                pairs.append(
                    {
                        "sample": sample,
                        "mode": mode,
                        "policy": policy,
                        "cost_multiplier": cost,
                        "candidate": candidate["risk_policy"],
                        "control": control["risk_policy"],
                        "days": len(diff),
                        "daily_mean_difference_bps": float(diff.mean()),
                        "intervals": {
                            str(k): block_interval(diff.index, diff, block=k)
                            for k in (7, 14, 28)
                        },
                    }
                )
    (artifact / "paired_returns.json").write_text(json.dumps(pairs, indent=2) + "\n")
    receipt = {
        "run_id": output.name,
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "config_sha256": file_hash("configs/v2/xpr_frozen.json"),
        "source_admission_sha256": file_hash("configs/v2/xpr_replay_sources.json"),
        "seconds": time.monotonic() - started,
        "runs": len(results),
        "failures": failures,
        "new_market_requests": 0,
        "usd": 0,
        "files": [
            {"path": str(p), "sha256": file_hash(p), "bytes": p.stat().st_size}
            for p in sorted(output.glob("*"))
        ],
    }
    (artifact / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: v for k, v in receipt.items() if k != "files"}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, default=Path(".evidence/xpr-replay-001"))
    p.add_argument("--artifact", type=Path, default=Path("artifacts/v2/xpr-replay-001"))
    args = p.parse_args()
    run(args.output, args.artifact)
