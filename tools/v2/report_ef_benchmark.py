"""Render every frozen case; comparisons are diagnostics, not model selection."""

import argparse
from decimal import Decimal, localcontext
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402


def audit_results(rows, evidence, artifact):
    D = Decimal
    cfg = json.loads(Path("configs/v2/ef_benchmark_frozen.json").read_text())
    marks = pd.read_parquet(".evidence/ef-inputs-001/marks.parquet")
    final_marks = dict(
        zip(
            marks[marks.boundary_ms.eq(cfg["end_ms"])].symbol,
            marks[marks.boundary_ms.eq(cfg["end_ms"])].close,
        )
    )
    per_asset = []
    with localcontext() as ctx:
        ctx.prec = 40
        for r in rows:
            assert r["days"] == 365 and r["funding_events"] == 3285
            assert r["weights_verified"] and D(r["max_external_error"]) <= D("1e-18")
            fills = pd.read_parquet(evidence / (r["run_id"] + "-fills.parquet"))
            settlements = pd.read_parquet(evidence / (r["run_id"] + "-funding.parquet"))
            if len(fills):
                assert (fills.effective_ms > fills.created_ms).all()
                assert (fills.effective_ms > fills.mark_boundary_ms + 300000).all()
            net = D(0)
            for s in cfg["symbols"]:
                cash, quantity, fee, slip = D(0), D(0), D(0), D(0)
                selected = (
                    fills[fills.symbol.eq(s)].to_dict("records") if len(fills) else []
                )
                for f in selected:
                    q, price, charge = D(f["quantity"]), D(f["price"]), D(f["fee"])
                    cash -= q * price + charge
                    quantity += q
                    fee += charge
                    slip += D(f["slippage_cost"])
                funding = sum(
                    (
                        D(f["cashflow"])
                        for f in settlements[settlements.symbol.eq(s)].to_dict(
                            "records"
                        )
                    ),
                    D(0),
                )
                contribution = cash + funding + quantity * D(final_marks[s])
                assert quantity == D(r["final_positions"][s]["q"])
                net += contribution
                per_asset.append(
                    dict(
                        run_id=r["run_id"],
                        symbol=s,
                        fills=len(selected),
                        net_pnl=str(contribution),
                        fees=str(fee),
                        slippage=str(slip),
                        funding=str(funding),
                        final_quantity=str(quantity),
                    )
                )
            accounting_net = (
                D(r["gross_reference_price_pnl"])
                - D(r["slippage_cost"])
                - D(r["fees"])
                + D(r["funding"])
            )
            assert abs(net - accounting_net) <= D("1e-18")
            if r["cost_multiplier"] == 1:
                assert D(r["fixed_intent_double_cost_equity"]) <= D(
                    "10000"
                ) + accounting_net + D("1e-18")
        by_case = {
            (r["policy"], r["risk_policy"], r["cost_multiplier"]): r for r in rows
        }
        for p in ("P1", "P2"):
            for cost in (1, 2):
                a, b = by_case[(p, "R1", cost)], by_case[(p, "R2", cost)]
                for key in (
                    "final_chain",
                    "return_pct",
                    "fills",
                    "frozen_weight_sequence_hash",
                ):
                    assert a[key] == b[key]
    result = dict(
        cases=len(rows),
        independently_reconciled_states=sum(r["states"] for r in rows),
        simulated_fills=sum(r["fills"] for r in rows),
        same_weight_tapes=13,
        cash_return_pct=by_case[("P0", "cash", 1)]["return_pct"],
        max_external_error=max((r["max_external_error"] for r in rows), key=D),
        all_fills_strictly_after_decision=True,
        all_components_reconciled=True,
        R1_R2_duplicate_controls="identical journals and weights in each policy/cost pair",
        max_abs_terminal_change_usdt=max(
            abs(r["adaptive_minus_original_equity"]) for r in rows
        ),
        max_abs_terminal_return_change_percentage_points=max(
            abs(r["return_pct"] - r["original_return_pct"]) for r in rows
        ),
        max_fixed_fill_hourly_valuation_difference_usdt=max(
            r["fixed_fill"]["max_abs_hourly_valuation_difference"] for r in rows
        ),
        per_asset=per_asset,
    )
    (artifact / "diagnostics.json").write_text(json.dumps(result, indent=2) + "\n")


def report(evidence, artifact):
    rows = json.loads((artifact / "results.json").read_text())
    assert len(rows) == 13
    audit_results(rows, evidence, artifact)
    by_case = {(r["policy"], r["risk_policy"], r["cost_multiplier"]): r for r in rows}
    fig, axes = plt.subplots(3, 2, figsize=(13, 10), sharex=True)
    for j, risk in enumerate(("R0", "R1", "R2")):
        for i, policy in enumerate(("P1", "P2")):
            ax = axes[j, i]
            r = by_case[(policy, risk, 1)]
            old = pd.read_parquet(
                Path(".evidence/xpr-replay-001-r2")
                / (r["original_run_id"] + "-daily.parquet")
            )
            fixed = pd.read_parquet(
                evidence / (r["run_id"] + "-fixed-fill-daily.parquet")
            )
            adaptive = pd.read_parquet(evidence / (r["run_id"] + "-daily.parquet"))
            doubled = pd.read_parquet(
                evidence / (by_case[(policy, risk, 2)]["run_id"] + "-daily.parquet")
            )
            for frame, label, color, style in (
                (old, "Original: trade valuation", "#697386", "-"),
                (fixed, "Same original fills: mark valuation", "#d97706", ":"),
                (adaptive, "Fixed weights: mark sizing, base cost", "#087f8c", "-"),
                (doubled, "Fixed weights: mark sizing, double cost", "#9333a8", "--"),
            ):
                dates = pd.to_datetime(frame.origin + 86400000, unit="ms", utc=True)
                ax.plot(
                    dates,
                    100 * (frame.equity.map(float) / 10000 - 1),
                    label=label,
                    color=color,
                    linestyle=style,
                    linewidth=1.3,
                )
            ax.axhline(0, color="#9ca3af", linewidth=0.7)
            ax.set_title(
                f"{policy} {'long' if policy == 'P1' else '60-day direction'} / {risk}"
            )
            ax.set_ylabel("Cumulative return (%)")
            ax.grid(alpha=0.2)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False)
    fig.suptitle(
        "Frozen 2025 BTC / ETH / SOL — execution and valuation sensitivity\n"
        "All models retained; R2 equals R1 for mature crypto. Cash control: 0%.",
        fontsize=14,
    )
    fig.tight_layout(rect=(0, 0.065, 1, 0.94))
    fig.savefig(artifact / "equity.png", dpi=140)
    plt.close(fig)
    lines = [
        "# Frozen 2025 crypto execution-fidelity results",
        "",
        "All 13 preregistered rows; existing model weights reused without fitting. Returns are exploratory and conditional on research execution assumptions.",
        "",
        "![All equity comparisons](equity.png)",
        "",
        "| Policy | Risk | Cost | Original trade return | Same fills, marks | Mark-sized return | Hourly drawdown | Fills |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['policy']} | {r['risk_policy']} | {r['cost_multiplier']}× | "
            f"{r['original_return_pct']:.4f}% | {r['fixed_fill']['return_pct']:.4f}% | "
            f"{r['return_pct']:.4f}% | {r['max_hourly_drawdown_pct']:.4f}% | {r['fills']} |"
        )
    lines += [
        "",
        "Cost and accounting components (USDT; initial cash 10,000). Gross price P&L is a mechanical same-fill reference-price decomposition, not a no-cost trading strategy.",
        "",
        "| Policy / risk / cost | Gross price P&L | Slippage | Fees | Funding | Final equity |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['policy']} / {r['risk_policy']} / {r['cost_multiplier']}× | "
            + " | ".join(
                f"{float(r[k]):.4f}"
                for k in (
                    "gross_reference_price_pnl",
                    "slippage_cost",
                    "fees",
                    "funding",
                    "final_equity",
                )
            )
            + " |"
        )
    lines += [
        "",
        "Final equity = 10,000 + gross price P&L − slippage − fees + funding. Open inventory remains marked at the end; no terminal liquidation is assumed.",
        "",
        "The original-fill comparison isolates valuation. The mark-sized comparison reuses the same daily model weights but allows changed quantities, admission and funding. Double-cost strategy paths may also differ; the JSON retains an additional identical-fill cost stress.",
        "",
        "Full decision, funding, fill CSV, state and command traces are retained in the local evidence bundle. Public JSON includes every case, cost component, rejection count, reconciliation error and terminal position. [Interpretation and limitations](../../../docs/v2/EXECUTION_FIDELITY_RESULTS.md).",
    ]
    (artifact / "RESULTS.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", type=Path, required=True)
    ap.add_argument("--artifact", type=Path, required=True)
    args = ap.parse_args()
    report(args.evidence, args.artifact)
