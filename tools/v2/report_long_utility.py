"""Render every frozen long-utility policy and its declared primary contrasts."""

import argparse
from decimal import Decimal as D
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.provenance import file_digest, publish  # noqa: E402
from tools.v2.run_long_utility import POLICIES  # noqa: E402

LABELS = {
    "cash": "Cash",
    "passive_long": "Passive long",
    "static_risk": "Static risk-scaled",
    "momentum": "Momentum",
    "single_model": "Single model",
    "equal": "Equal",
    "fixed_share": "Fixed-share",
    "contextual": "Contextual",
    "hierarchical": "Frozen hierarchy",
}


def report(directory, audit_path, output):
    manifest = json.loads((directory / "manifest.json").read_text())
    audit = json.loads(audit_path.read_text())
    if (
        manifest["trial_count"] != 54
        or audit["trial_count"] != 54
        or not audit["all_comparisons_reproduced"]
    ):
        raise ValueError("complete audited study required")
    if output.exists():
        raise ValueError("new report directory required")
    output.mkdir(parents=True)
    rows = json.loads((directory / "summary.json").read_text())
    comparisons = json.loads((directory / "comparisons.json").read_text())
    decision = json.loads((directory / "decision.json").read_text())
    primary = [
        r
        for r in comparisons
        if r["method"] == "hierarchical"
        and r["baseline"] in ("fixed_share", "contextual")
        and r["profile"] in ("base", "high_cost")
    ]
    if len(primary) != 8 or len(rows) != 54:
        raise ValueError("frozen comparison budget")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as dates
    import numpy as np
    import pandas as pd

    figure, axes = plt.subplots(2, 2, figsize=(13, 8), sharey=True)
    colors = {
        "cash": "#111827",
        "passive_long": "#64748b",
        "static_risk": "#0284c7",
        "momentum": "#dc2626",
        "single_model": "#9333ea",
        "equal": "#d97706",
        "fixed_share": "#15803d",
        "contextual": "#0f766e",
        "hierarchical": "#2563eb",
    }
    index = {(r["period"], r["profile"], r["method"]): r for r in rows}
    forecast_losses = []
    for row_index, period in enumerate(("2025", "2026_to_oct")):
        for col_index, profile in enumerate(("base", "high_cost")):
            ax = axes[row_index, col_index]
            for method in POLICIES:
                name = f"{period}-{profile}-{method}"
                value = json.loads(
                    gzip.decompress((directory / (name + ".json.gz")).read_bytes())
                )
                x = pd.to_datetime(
                    [r["asof_ms"] for r in value["equity"]], unit="ms", utc=True
                )
                y = (
                    np.asarray([float(r["equity"]) for r in value["equity"]]) / 10000
                    - 1
                )
                ax.plot(
                    x,
                    y * 100,
                    label=LABELS[method],
                    color=colors[method],
                    linewidth=1.1,
                    linestyle="--" if method == "passive_long" else "-",
                )
                if profile == "base" and method in (
                    "single_model",
                    "equal",
                    "fixed_share",
                    "contextual",
                    "hierarchical",
                ):
                    for asset in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
                        records = [r for r in value["outcomes"] if r["asset"] == asset]
                        forecast_losses.append(
                            {
                                "period": period,
                                "method": method,
                                "asset": asset,
                                "mature_outcomes": len(records),
                                "mse": float(
                                    np.mean(
                                        [
                                            (r["aggregate_prediction"] - r["value"])
                                            ** 2
                                            for r in records
                                        ]
                                    )
                                ),
                                "zero_mse": float(
                                    np.mean([r["value"] ** 2 for r in records])
                                ),
                            }
                        )
            ax.set_title(
                f"{period.replace('_to_oct', ' Jan–Oct')} · {profile.replace('_', ' ')}"
            )
            ax.grid(alpha=0.2)
            ax.xaxis.set_major_locator(dates.MonthLocator(interval=3))
            ax.xaxis.set_major_formatter(dates.DateFormatter("%b"))
            if col_index == 0:
                ax.set_ylabel("Net marked return (%)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.legend(
        handles, labels, loc="lower center", ncol=5, frameon=False, fontsize=9
    )
    figure.suptitle(
        "Frozen joint BTC / ETH / SOL replay — all policies\nCommon proposal ceilings; realized exposure differs. Reused historical data.",
        fontsize=12,
    )
    figure.tight_layout(rect=(0, 0.09, 1, 0.92))
    figure.savefig(output / "equity_curves.png", dpi=170)
    plt.close(figure)
    publish(output, "forecast_loss_diagnostic.json", forecast_losses)
    lines = [
        "# Longer joint portfolio utility — frozen exploratory results",
        "",
        f"All **54 declared trials** completed, repeated identically and restored exactly. A separate cash-flow reference reconstructed every hourly equity observation. The original hierarchy passes **{sum(r['all_criteria_pass'] for r in primary)}/8** required continuation contrasts. Its earlier M4 rejection remains unchanged; no pilot or deployment is promoted.",
        "",
        "[Protocol](M7_LONG_UTILITY_PROTOCOL.md) · [runner validation](M7_LONG_RUNNER_VALIDATION.md) · [all summaries](../../artifacts/v2/m7-long-utility-001/summary.json) · [all comparisons](../../artifacts/v2/m7-long-utility-001/comparisons.json) · [manifest](../../artifacts/v2/m7-long-utility-001/manifest.json) · [independent arithmetic audit](../../artifacts/v2/long-utility-audit-001/audit.json)",
        "",
        "## Net return and drawdown",
        "",
        "Each period starts with 10,000 simulated USDT in one shared BTC/ETH/SOL account. All fees, adverse execution and exact cached funding settlements enter the account. The passive reference holds initial base quantities; active policies share proposal ceilings, not identical realized risk.",
        "",
        "| Policy | 2025 base: return / drawdown | 2025 high cost | 2026 Jan–Oct base | 2026 Jan–Oct high cost |",
        "|---|---:|---:|---:|---:|",
    ]
    for method in POLICIES:
        cells = [LABELS[method]]
        for period, profile in (
            ("2025", "base"),
            ("2025", "high_cost"),
            ("2026_to_oct", "base"),
            ("2026_to_oct", "high_cost"),
        ):
            row = index[(period, profile, method)]
            cells.append(f"{row['net_return']:+.2%} / {row['max_drawdown']:.2%}")
        lines.append("| " + " | ".join(cells) + " |")
    lines += [
        "",
        "![All policies, both periods and cost profiles](../../artifacts/v2/m7-long-utility-report-001/equity_curves.png)",
        "",
        "The 18 two-hour-latency trials have no fills because orders expire before an eligible fill under the frozen two-hour TTL. They remain explicit sensitivities, not evidence of a profitable strategy. Higher assumed execution cost also changes the optimizer’s selected trades; high-cost results are not obtained by merely subtracting a larger fee from an unchanged trade list.",
        "",
        "## Required hierarchy contrasts",
        "",
        "Differences below are paired means of complete four-hour net equity returns, in basis points per observation. Intervals are pointwise 95% moving-block bootstrap intervals (42 observations per block, 2,000 draws). The required lower bound is **greater than +0.25 bps**, alongside drawdown, turnover and CPU bounds. These are reused exploratory periods, not independent confirmation.",
        "",
        "| Period / cost | Comparator | Mean difference (bps) | 95% interval (bps) | All criteria pass |",
        "|---|---|---:|---:|---|",
    ]
    for r in primary:
        low, high = r["paired_95_percent_interval"]
        lines.append(
            f"| {r['period']} / {r['profile']} | {LABELS[r['baseline']]} | {r['mean_net_return_difference'] * 10000:+.4f} | [{low * 10000:+.4f}, {high * 10000:+.4f}] | {r['all_criteria_pass']} |"
        )
    lines += [
        "",
        "All secondary contrasts are retained in the linked comparisons file. Zero baseline turnover makes a turnover ratio unassessable; it is not treated as an automatic pass. No multiple-comparison adjustment or simultaneous-coverage claim is made.",
        "",
        "## Realized exposure, turnover and costs",
        "",
        "| Period / cost / policy | Mean gross | Mean net | BTC beta | Turnover / initial equity | Fees (USDT) | Funding (USDT) | Fills |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        if r["profile"] == "late":
            continue
        beta = (
            r["btc_daily_regression"]["btc_beta"] if r["btc_daily_regression"] else None
        )
        beta_text = f"{beta:+.3f}" if beta is not None else "n/a"
        lines.append(
            f"| {r['period']} / {r['profile']} / {LABELS[r['method']]} | {r['mean_gross_exposure']:.2%} | {r['mean_net_exposure']:+.2%} | {beta_text} | {r['turnover_initial_equity_units']:.2f} | {float(r['bridge']['fees']):.2f} | {float(r['bridge']['funding_pnl']):+.2f} | {r['fills']} |"
        )
    lines += [
        "",
        "The BTC regression intercept and beta are descriptive exposure diagnostics, not causal alpha. Monthly returns, annualized volatility/Sharpe (365-day convention), risk rejections, common forecast abstentions, margin stress and all CPU measurements are in each trial summary. Forecast MSE is separate: [per-asset mature-outcome diagnostics](../../artifacts/v2/m7-long-utility-report-001/forecast_loss_diagnostic.json) use the unchanged cached expert models and the replay’s cold-start gates. They do not replace M4’s different adaptation-prefix analysis.",
        "",
        "## Validation, scope and reproducibility",
        "",
        f"- {len(rows)} complete repeats and exact final checkpoint restores; every compact export parsed and checked. Public record archives total {audit['total_record_bytes']:,} bytes.",
        f"- {sum(r['hourly_states_reconstructed'] for r in audit['files']):,} hourly states reconstructed from cash flows without the production ledger. Maximum absolute discrepancy: {max(D(r['maximum_equity_error_usdt']) for r in audit['files'])} USDT.",
        "- Same events, common forecasts and common abstentions across policies. Aggregate learning trajectories remain invariant across execution profiles. All nonpassive proposed weights satisfy the frozen covariance/exposure/stress ceilings; realized risk and rejected transitions are reported.",
        "- Complete four-hour bins exclude the final three hourly intervals in each period; total marked return includes those hours. Pending outcomes remain pending. Missing immutable forecast rows are logged common abstentions.",
        "- Exact local checkpoints are retained and hashed; public exports include every compact aggregate/weight, target, risk rejection, fill, equity observation, optimization diagnostic and mature outcome. Shared events and immutable forecast files avoid duplication.",
        "- $0 external data/API cost and zero acquisition/network requests during replay. CPU excludes repeat/restore overhead in the per-policy comparison, while separate validation CPU and total wall duration are reported.",
        "- Historical arrivals, bar execution, liquidity participation and margin metadata are modeled. Venue liquidation tiers, isolated margin, currency conversion, new assets and untouched prospective performance are outside this study. Independent human replication remains outstanding.",
        "",
        "## Decision",
        "",
        f"The frozen continuation flag is `{decision['worth_independent_confirmation_under_frozen_rule']}`. Completing this comparison is not a promotion. Preserve the simple controls and original negative findings. The paired history cannot satisfy P76 generalization or prospective M9 acceptance; those remain open.",
    ]
    destination = ROOT / "docs/v2/M7_LONG_UTILITY_REPORT.md"
    with destination.open("x") as handle:
        handle.write("\n".join(lines) + "\n")
    publish(
        output,
        "manifest.json",
        {
            "source_sha256": file_digest(Path(__file__)),
            "study_manifest_sha256": file_digest(directory / "manifest.json"),
            "audit_sha256": file_digest(audit_path),
            "report_sha256": file_digest(destination),
            "files": {
                p.name: file_digest(p) for p in sorted(output.iterdir()) if p.is_file()
            },
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("audit", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report(args.directory, args.audit, args.output)
