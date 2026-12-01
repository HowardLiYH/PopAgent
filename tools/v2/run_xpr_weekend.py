"""Execute the single frozen weekend hypothesis with all rows and exclusions."""

import argparse
import json
from pathlib import Path
import subprocess
import time

import numpy as np
import pandas as pd

from trading_agents.v2.cross_asset.xpr.data import NativePrices, FundingRecord
from trading_agents.v2.cross_asset.xpr.risk import file_hash
from trading_agents.v2.cross_asset.xpr.weekend import (
    weekend_schedule,
    trade_return,
    slope,
    clustered,
)


def main(output, artifact):
    started = time.monotonic()
    output.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    config = json.loads(Path("configs/v2/xpr_frozen.json").read_text())
    instruments = json.loads(
        Path("artifacts/v2/xv-data-001/instruments.json").read_text()
    )
    sources = json.loads(Path("artifacts/v2/xv-data-001/sources.json").read_text())
    prices = NativePrices(
        [s for s in sources if s["symbol"] in config["weekend"]["symbols"]], instruments
    )
    records = [
        FundingRecord(**r)
        for r in pd.read_parquet(".evidence/xpr-funding-001/events.parquet").to_dict(
            "records"
        )
    ]
    by_symbol = {
        s: [r for r in records if r.symbol == s] for s in config["weekend"]["symbols"]
    }
    calendar = weekend_schedule(config)
    rows = []
    excluded = []
    for w in calendar:
        if w["reason"]:
            excluded.append(w)
            continue
        for symbol in config["weekend"]["symbols"]:
            endpoints = {
                k: prices.close(symbol, w[k])
                for k in ("friday", "sunday", "mon10", "mon16")
            }
            entry = prices.open(symbol, w["entry"])
            exit = prices.open(symbol, w["mon10"])
            if (
                any(p is None for p in endpoints.values())
                or entry is None
                or exit is None
            ):
                excluded.append(
                    {**w, "symbol": symbol, "reason": "missing_native_endpoint_or_open"}
                )
                continue
            W = np.log(float(endpoints["sunday"]) / float(endpoints["friday"]))
            sign = int(-np.sign(W)) if abs(W) > 0.005 else 0
            row = {
                **w,
                "symbol": symbol,
                "W": float(W),
                "sign": sign,
                "future10": float(
                    np.log(float(endpoints["mon10"]) / float(endpoints["sunday"]))
                ),
                "future16": float(
                    np.log(float(endpoints["mon16"]) / float(endpoints["sunday"]))
                ),
                "signal_available_ms": w["sunday"] + 300000,
                "order_quantity_basis": endpoints["sunday"],
            }
            for cost in (1, 2):
                trade = trade_return(
                    sign,
                    endpoints["sunday"],
                    entry,
                    exit,
                    cost,
                    by_symbol[symbol],
                    prices,
                    w["entry"],
                    w["mon10"],
                )
                row.update({f"c{cost}_{k}": v for k, v in trade.items()})
            # Gross open-to-open break-even cost per roundtrip notional, before costs/funding.
            row["gross_reversal_return"] = (
                sign * (float(exit) / float(entry) - 1) if sign else 0.0
            )
            rows.append(row)
    frame = pd.DataFrame(rows)
    frame.to_parquet(output / "weekend_rows.parquet", index=False)
    (output / "exclusions.json").write_text(json.dumps(excluded, indent=2) + "\n")
    regressions = []
    for target in ("future10", "future16"):
        for effects in (False, True):

            def statistic(g):
                return slope(g, target, effects)

            regressions.append(
                {
                    "target": target,
                    "asset_intercepts": effects,
                    "rows": len(frame),
                    "weekends": int(frame.weekend.nunique()),
                    "slope": statistic(frame),
                    "intervals": {
                        str(b): clustered(frame, statistic, b) for b in (1, 2, 4)
                    },
                    "leave_one_weekend_out": {
                        w: statistic(frame[frame.weekend != w])
                        for w in sorted(frame.weekend.unique())
                    },
                }
            )
    strategy = []
    for cost in (1, 2):
        for metric in ("price_after_cost_return", "proxy_accounted_return"):
            col = f"c{cost}_{metric}"
            usable = frame[frame[col].notna()]
            trades = usable[usable[f"c{cost}_traded"]]

            def statistic(g):
                return float(g[col].mean())

            strategy.append(
                {
                    "cost_multiplier": cost,
                    "metric": metric,
                    "opportunities": len(usable),
                    "trades": len(trades),
                    "weekends": int(usable.weekend.nunique()),
                    "unconditional_mean_bps": 10000 * statistic(usable),
                    "conditional_trade_mean_bps": 10000 * statistic(trades)
                    if len(trades)
                    else None,
                    "intervals_return": {
                        str(b): clustered(usable, statistic, b) for b in (1, 2, 4)
                    },
                    "total_turnover_per_initial_notional": float(
                        usable[f"c{cost}_roundtrip_turnover"].sum()
                    ),
                    "total_fee_per_initial_notional": float(
                        usable[f"c{cost}_fee_per_notional"].sum()
                    ),
                    "unknown_held_events": int(usable[f"c{cost}_unknown_events"].sum()),
                    "leave_one_weekend_out_mean": {
                        w: statistic(usable[usable.weekend != w])
                        for w in sorted(usable.weekend.unique())
                    },
                }
            )
    trades = frame[frame.c1_traded]
    result = {
        "run_id": output.name,
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "config_sha256": file_hash("configs/v2/xpr_frozen.json"),
        "rows": len(frame),
        "weekends": int(frame.weekend.nunique()),
        "regressions": regressions,
        "strategy": strategy,
        "exclusions": excluded,
        "gross_break_even_roundtrip_bps": float(
            10000 * trades.gross_reversal_return.mean()
        )
        if len(trades)
        else None,
        "decision": "exploratory only; stop candidate unless a separate adequately supported protocol is authorized",
        "seconds": time.monotonic() - started,
        "new_market_requests": 0,
        "usd": 0,
        "limitations": [
            "native hourly endpoints, not09:30/reference reopening",
            "proxy funding lacks verified corporate-event completeness",
            "calendar-weekend bootstrap, no asset-row independence",
            "one inspected hypothesis, no promotion",
        ],
        "files": [
            {"path": str(p), "sha256": file_hash(p), "bytes": p.stat().st_size}
            for p in output.glob("*")
        ],
    }
    (artifact / "results.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in ("files", "regressions", "strategy", "exclusions")
            },
            indent=2,
        )
    )
    print(
        "Slopes",
        [
            (
                r["target"],
                r["asset_intercepts"],
                r["slope"],
                r["intervals"]["2"]["interval"],
            )
            for r in regressions
        ],
    )
    print(
        "Strategy",
        [
            (
                r["cost_multiplier"],
                r["metric"],
                r["opportunities"],
                r["trades"],
                r["unconditional_mean_bps"],
                r["conditional_trade_mean_bps"],
                r["intervals_return"]["2"]["interval"],
            )
            for r in strategy
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output", type=Path, default=Path(".evidence/xpr-weekend-001")
    )
    parser.add_argument(
        "--artifact", type=Path, default=Path("artifacts/v2/xpr-weekend-001")
    )
    args = parser.parse_args()
    main(args.output, args.artifact)
