"""Render every frozen ER case and conditional limits without selecting a winner."""

import hashlib
import json
from pathlib import Path


def report():
    er = json.loads(Path("configs/v2/er_frozen.json").read_text())
    old = Path("artifacts/v2/ef3-replay-001/results.json")
    if hashlib.sha256(old.read_bytes()).hexdigest() != er["reference_results_sha256"]:
        raise ValueError("changed EF reference")
    groups = {"A": json.loads(old.read_text())}
    for scenario in ["B", "C"]:
        groups[scenario] = json.loads(
            Path(f"artifacts/v2/er2-{scenario}-001/results.json").read_text()
        )

    def key(r):
        return r["policy"], r["risk_policy"], r["cost_multiplier"]

    indexed = {s: {key(r): r for r in rows} for s, rows in groups.items()}
    expected = [key(r) for r in er["run_family"]]
    if any(len(v) != 13 or set(v) != set(expected) for v in indexed.values()):
        raise ValueError("incomplete family")
    text = [
        "# ER rule-aware results — frozen BTC/ETH/SOL 2025 comparison",
        "",
        "**All 13 original cases are retained under both B and C.** A is the unchanged",
        "EF reference. B uses dated minimum rules plus explicitly inherited unknown-field",
        "assumptions; C applies December 2026 metadata counterfactually to 2025. None is",
        "complete historical exchange certification. Models, weights, initial 10,000 USDT,",
        "daily decisions, 5/10 bps fees and 1/2 bps slippage are unchanged.",
        "",
        "| Case | A return % | B return % | C return % | B fills | C fills |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for k in expected:
        a, b, c = (indexed[s][k] for s in ["A", "B", "C"])
        text.append(
            f"| {k[0]}/{k[1]}/c{k[2]} | {a['return_pct']:+.4f} | {b['return_pct']:+.4f} | {c['return_pct']:+.4f} | {b['fills']} | {c['fills']} |"
        )
    text += [
        "",
        "Cash remains zero; every long-only case loses money. Directional cases remain",
        "positive under these scenarios, but unchanged historical data cannot supply an",
        "independent efficacy test. R1 and R2 remain duplicate mature-crypto controls.",
        "Changing an order rule changes later holdings, funding, costs and sizing; these",
        "are newly evolved accounts, not old fills filtered after the fact.",
        "",
        "## Execution and tracking",
        "",
        "| Scenario | Attempted adjustments | Rounded attempts | Rule rejected | Risk rejected | Admitted orders | Fills | Expired |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for scenario in ["B", "C"]:
        rows = groups[scenario]

        def total(f):
            return sum(r[f] for r in rows)

        def statuses(x):
            return sum(r["order_status_counts"].get(x, 0) for r in rows)

        text.append(
            f"| {scenario} | {total('order_attempts')} | {total('rounded_attempts')} | {statuses('rule_rejected')} | {statuses('risk_rejected')} | {total('admitted_orders')} | {total('fills')} | {total('expired_orders')} |"
        )
    text += [
        "",
        "Attempts count nonzero desired deltas where rule and mark are assessable. Rounded",
        "attempts can also be rejected; these are overlapping diagnostics, not a partition.",
        "No-op, rejection reasons, desired/rounded/admitted/filled/residual quantities,",
        "per-decision tracking errors and all hourly gross/net/cash observations are in",
        "the complete archived case tables. Public result JSON includes every aggregate,",
        "fees, slippage, funding, terminal positions, drawdown, daily volatility and per-asset PnL.",
        "Tracking notional uses the original decision mark and actual inventory after expiry;",
        "it is a target-following diagnostic, not a risk-adjusted utility statistic.",
        "",
        "## Full cost and risk components",
        "",
        "| Scenario/case | Fees USDT | Slippage USDT | Funding USDT | Max drawdown % | Daily-vol annualized | Mean gross | Mean tracking notional USDT |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for scenario in ["B", "C"]:
        for k in expected:
            r = indexed[scenario][k]
            text.append(
                f"| {scenario}/{k[0]}/{k[1]}/c{k[2]} | {float(r['fees']):.4f} | {float(r['slippage_cost']):.4f} | {float(r['funding']):.4f} | {r['max_hourly_drawdown_pct']:.4f} | {r['annualized_daily_vol']:.6f} | {r['mean_gross']:.6f} | {float(r['mean_absolute_tracking_notional']):.4f} |"
            )
    text += [
        "",
        "## Fixed-fill fee sensitivity, separate from re-admission",
        "",
        "This diagnostic doubles only fees on c1 fills; quantities, prices and funding",
        "stay fixed. Full c2 also doubles slippage and evolves its own inventory.",
        "",
        "| Scenario/case | c1 return % | Same fills, double fees only % | Full c2 return % |",
        "|---|---:|---:|---:|",
    ]
    for scenario in ["B", "C"]:
        for k in expected:
            if k[2] != 1 or k[0] == "P0":
                continue
            r = indexed[scenario][k]
            other = indexed[scenario][(k[0], k[1], 2)]
            fee_only = 100 * (float(r["fixed_fill_fee_only_double_equity"]) / 10000 - 1)
            text.append(
                f"| {scenario}/{k[0]}/{k[1]} | {r['return_pct']:+.4f} | {fee_only:+.4f} | {other['return_pct']:+.4f} |"
            )
    text += [
        "",
        "## Asset attribution for every directional case",
        "",
        "| Scenario/case | BTC net USDT | ETH net USDT | SOL net USDT |",
        "|---|---:|---:|---:|",
    ]
    for scenario in ["B", "C"]:
        for k in expected:
            if k[0] != "P2":
                continue
            r = indexed[scenario][k]
            values = [
                float(r["per_asset"][s]["net_pnl"])
                for s in ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
            ]
            text.append(
                f"| {scenario}/{k[0]}/{k[1]}/c{k[2]} | {values[0]:+.4f} | {values[1]:+.4f} | {values[2]:+.4f} |"
            )
    text += [
        "",
        "Positive portfolio returns do not imply a positive contribution from each asset.",
        "Attribution is the independent inventory cashbook including fees and funding;",
        "terminal holdings remain marked rather than artificially liquidated.",
        "",
        "## Claims and remaining gates",
        "",
        "The positive directional result survives the tested order-minimum scenarios.",
        "This is useful execution-sensitivity evidence. It does not demonstrate alpha,",
        "causal incremental HAR skill, capacity, or actual historical eligibility.",
        "Fees/slippage are assumptions; B has unknown historical filters, C is current-only,",
        "hourly admission marks are modeled proxies and fills assume full quantity at the",
        "later native open plus slippage. Intrahour depth, impact, maintenance and liquidation",
        "remain unverified. Do not select a rule or model from these inspected returns.",
        "P70/P86/S16 remain incomplete; no schedule, account or trading is enabled.",
        "",
        "[B results](../../artifacts/v2/er2-B-001/results.json) · [C results](../../artifacts/v2/er2-C-001/results.json) ·",
        "[Frozen protocol](ER_EXECUTION_PLAN.md) · [Archive/backup procedure](ER_BACKUP_AND_REPRODUCTION.md)",
        "",
    ]
    Path("docs/v2/ER_RULE_AWARE_RESULTS.md").write_text("\n".join(text))
    return groups


def chart(groups):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    rows = groups["A"]
    keys = [(r["policy"], r["risk_policy"], r["cost_multiplier"]) for r in rows]
    x = np.arange(len(keys))
    fig, ax = plt.subplots(figsize=(13, 5.8))
    styles = [
        ("A", "#9aa6b2", "A · unchanged EF"),
        ("B", "#227a92", "B · dated-rule scenario"),
        ("C", "#cb7d32", "C · current rules applied to 2025"),
    ]
    for i, (scenario, color, label) in enumerate(styles):
        values = {
            (r["policy"], r["risk_policy"], r["cost_multiplier"]): r["return_pct"]
            for r in groups[scenario]
        }
        ax.bar(
            x + (i - 1) * 0.25,
            [values[k] for k in keys],
            0.24,
            label=label,
            color=color,
        )
    ax.axhline(0, color="#45505b", linewidth=0.8)
    ax.set_xticks(x, [f"{p}/{r}\nc{c}" for p, r, c in keys], fontsize=9)
    ax.set_ylabel("2025 portfolio return (%)")
    ax.set_title("Frozen BTC/ETH/SOL comparison · all 13 cases", loc="left", pad=18)
    ax.grid(axis="y", alpha=0.18)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    fig.text(
        0.075,
        0.035,
        "Research scenarios on inspected history; no alpha or venue-certification claim. R1/R2 duplicate controls retained.",
        fontsize=9,
        color="#45505b",
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    out = Path("artifacts/v2/er3-final-001")
    fig.savefig(out / "returns.svg", metadata={"Date": None})
    fig.savefig(out / "returns.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    chart(report())
