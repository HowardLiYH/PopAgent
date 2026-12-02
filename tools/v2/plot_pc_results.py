"""Rebuild all PC manuscript figures/tables from public derived evidence only."""

import hashlib
import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "artifacts/v2/pc-control-001"
OUT = ROOT / "docs/v2/paper_completion/figures"
MODELS = ["B0", "B1", "B2", "B4", "B5", "MR-S"]
COLORS = ["#748094", "#00a1a3", "#2367a5", "#e38d30", "#8a6caf", "#c84f54"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summary = json.loads((SOURCE / "diagnostic_summary.json").read_text())
    operation = pd.DataFrame(json.loads((SOURCE / "operational.json").read_text()))
    daily = pd.read_csv(SOURCE / "diagnostic.csv")
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "savefig.dpi": 150,
            "pdf.fonttype": 42,
        }
    )

    def save(fig, name):
        fig.savefig(
            OUT / (name + ".pdf"),
            bbox_inches="tight",
            metadata={"CreationDate": None, "ModDate": None},
        )
        fig.savefig(OUT / (name + ".png"), bbox_inches="tight")
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 3.25))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 3.3)
    ax.axis("off")
    nodes = [
        (0.1, 1.4, "Native archived inputs\nstrict availability"),
        (2.65, 1.4, "Shared HAR +\nindependent residual heads\ncontextual router"),
        (5.2, 2.25, "Fixed-direction risk scale\nproxy diagnostic"),
        (5.2, 0.55, "XP inverse-volatility\nindependent admission"),
        (7.8, 0.55, "Later fills / funding\nDecimal account state"),
    ]
    for x, y, label in nodes:
        ax.add_patch(
            FancyBboxPatch(
                (x, y - 0.37),
                2.15,
                0.74,
                boxstyle="round,pad=.08",
                facecolor="#eef3f8",
                edgecolor="#315773",
            )
        )
        ax.text(x + 1.075, y, label, ha="center", va="center", fontsize=9)
    for x1, y1, x2, y2 in [
        (2.35, 1.4, 2.55, 1.4),
        (4.9, 1.5, 5.1, 2.2),
        (4.9, 1.3, 5.1, 0.6),
        (7.45, 0.55, 7.7, 0.55),
    ]:
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops={"arrowstyle": "->", "color": "#315773"},
        )
    ax.text(
        5.35,
        3,
        "Same forecasts; common causal covariance",
        fontsize=10,
        fontweight="bold",
        ha="center",
    )
    ax.text(7.5, 1.5, "Two distinct evaluators", ha="center", color="#315773")
    ax.text(
        5,
        -0.05,
        "Schematic: no live orders, return predictor, market world model or horizon optimizer",
        ha="center",
        fontsize=9,
    )
    save(fig, "architecture")

    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.0))
    for ax, key, title in zip(
        axes,
        ["marginal", "diagnostic"],
        ["Marginal native-RV QLIKE", "Fixed-basket QLIKE"],
    ):
        vals = [summary[key][m]["normalized_qlike"] for m in MODELS]
        ax.bar(MODELS, vals, color=COLORS)
        ax.set_title(title)
        ax.set_ylabel("Mean normalized QLIKE (lower better)")
        ax.set_ylim(0, max(vals) * 1.2)
        for j, v in enumerate(vals):
            ax.text(j, v + 0.005, f"{v:.4f}", ha="center", fontsize=8)
    fig.tight_layout()
    save(fig, "forecast_losses")

    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.0))
    vals = [summary["diagnostic"][m]["regret"] for m in MODELS]
    axes[0].bar(MODELS, vals, color=COLORS)
    axes[0].set_ylabel("Mean excess proxy loss")
    axes[0].tick_params(axis="x", rotation=30)
    effect = summary["primary"]["difference"]
    interval = summary["primary"]["intervals"]["14"]["interval"]
    axes[1].errorbar(
        effect,
        0,
        xerr=[[effect - interval[0]], [interval[1] - effect]],
        fmt="o",
        capsize=5,
        color=COLORS[-1],
    )
    axes[1].axvline(0, color="gray", ls="--")
    axes[1].set_yticks([])
    axes[1].set_xlabel("MR-S minus B4; paired 95% interval")
    axes[1].set_title("364 dates; 14-day blocks")
    pivot = daily.pivot(index="origin", columns="model", values="scale")
    axes[2].scatter(pivot["B4"], pivot["MR-S"], s=8, alpha=0.6, color=COLORS[-1])
    axes[2].plot([0, 0.75], [0, 0.75], color="gray", ls="--")
    axes[2].set_xlabel("B4 fixed-basket scale")
    axes[2].set_ylabel("MR-S fixed-basket scale")
    axes[2].set_title("No forecast-scale cap hits")
    axes[2].set_xlim(0, 0.75)
    axes[2].set_ylim(0, 0.75)
    fig.tight_layout()
    save(fig, "control_diagnostic")

    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.2))
    base = (
        operation[operation.cost_multiplier.eq(1) & operation.model.ne("cash")]
        .set_index("model")
        .loc[MODELS]
    )
    stress = operation[operation.cost_multiplier.eq(2)].set_index("model").loc[MODELS]
    axes[0].bar(MODELS, 100 * base.annualized_daily_vol, color=COLORS)
    axes[0].axhline(10, color="gray", ls="--")
    axes[0].set_ylabel("Annualized daily account volatility (%)")
    axes[1].bar(MODELS, 100 * base.mean_gross, color=COLORS)
    axes[1].set_ylabel("Mean hourly gross exposure (% equity)")
    x = np.arange(6)
    fees = base.fees.astype(float) + base.slippage_cost.astype(float)
    fees2 = stress.fees.astype(float) + stress.slippage_cost.astype(float)
    axes[2].bar(x - 0.18, fees, width=0.36, label="5+1 bp", color="#2367a5")
    axes[2].bar(x + 0.18, fees2, width=0.36, label="10+2 bp", color="#e38d30")
    axes[2].set_xticks(x, MODELS)
    axes[2].set_ylabel("Fees + adverse slippage (USDT)")
    axes[2].legend(frameon=False)
    for ax in axes:
        ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    save(fig, "execution_risk_cost")

    curvepath = SOURCE / "account_daily.csv"
    if curvepath.exists():
        curves = pd.read_csv(curvepath)
        fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.2), sharey=True)
        for ax, cost in zip(axes, [1, 2]):
            for model, color in zip(MODELS, COLORS):
                g = curves[curves.model.eq(model) & curves.cost.eq(cost)]
                ax.plot(
                    pd.to_datetime(g.origin, unit="ms"),
                    g.equity,
                    label=model,
                    color=color,
                    lw=1,
                )
            ax.axhline(10000, color="black", ls=":", label="cash")
            ax.set_title(f"Cost case {cost}")
            ax.tick_params(axis="x", rotation=25)
        axes[0].set_ylabel("Native mark equity (USDT)")
        axes[1].legend(ncol=2, fontsize=7, frameon=False)
        fig.tight_layout()
        save(fig, "equity")

    table = [
        "\\begin{tabular}{lrrrr}\\toprule",
        "Model & Marginal Q & Basket Q & Excess loss & Mean scale \\\\ \\midrule",
    ]
    for m in MODELS:
        a, b = summary["marginal"][m], summary["diagnostic"][m]
        table.append(
            f"{m} & {a['normalized_qlike']:.6f} & {b['normalized_qlike']:.6f} & {b['regret']:.6f} & {b['scale']:.4f} \\\\"
        )
    table += ["\\bottomrule\\end{tabular}"]
    (OUT / "forecast_table.tex").write_text("\n".join(table) + "\n")
    table = [
        "\\begin{tabular}{llrrrrrr}\\toprule",
        "Model & Cost & End equity & Vol.\\% & DD\\% & Gross\\% & Fees+slip & Funding \\\\ \\midrule",
    ]
    for r in operation.to_dict("records"):
        table.append(
            f"{r['model']} & {r['cost_multiplier']} & {r['final_equity']:.2f} & {100 * r['annualized_daily_vol']:.2f} & {r['max_hourly_drawdown_pct']:.2f} & {100 * r['mean_gross']:.2f} & {float(r['fees']) + float(r['slippage_cost']):.2f} & {float(r['funding']):.2f} \\\\"
        )
    table += ["\\bottomrule\\end{tabular}"]
    (OUT / "operational_table.tex").write_text("\n".join(table) + "\n")
    inputs = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [
            SOURCE / "diagnostic_summary.json",
            SOURCE / "operational.json",
            SOURCE / "diagnostic.csv",
            curvepath,
        ]
        if p.exists()
    }
    files = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in OUT.iterdir()
        if p.is_file() and p.name != "sources.json"
    }
    (OUT / "sources.json").write_text(
        json.dumps(
            dict(
                inputs=inputs,
                outputs=files,
                architecture="schematic; all other figures use named derived data",
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
