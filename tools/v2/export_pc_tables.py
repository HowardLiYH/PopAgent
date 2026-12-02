"""Lossless-journal descriptive exports; no new fit, selection or hypothesis test."""

import json
import lzma
from pathlib import Path
import numpy as np
import pandas as pd


def main():
    root = Path(".")
    public = root / "artifacts/v2/pc-control-001"
    daily, summary = [], []
    for path in sorted((root / ".evidence/pc-control-001").glob("*.json.xz")):
        bundle = json.loads(lzma.decompress(path.read_bytes()))
        stats = bundle["statistics"]
        model = stats["risk_policy"]
        cost = stats["cost_multiplier"]
        for row in bundle["daily"]:
            daily.append(
                dict(
                    model=model,
                    cost=cost,
                    **row,
                    account_squared_daily_return=row["return"] ** 2,
                )
            )
        t = pd.DataFrame(bundle["pc_tracking"])

        def finite_mean(column):
            return (
                None if t[column].dropna().empty else float(t[column].dropna().mean())
            )

        summary.append(
            dict(
                model=model,
                cost=cost,
                origins=len(t),
                target_tracking_l1_mean=finite_mean("tracking_l1"),
                target_tracking_l1_max=float(t.tracking_l1.max()),
                variance_before_cap_mean=finite_mean("variance_before_cap"),
                variance_after_cap_mean=finite_mean("variance_after_cap"),
                predicted_actual_variance_mean=finite_mean("predicted_actual_variance"),
                mean_actual_weights=np.mean(t.actual_weights.tolist(), axis=0).tolist(),
                terminal_cash=bundle["final_account_state"]["cash"],
                terminal_equity=bundle["final_account_state"]["equity"],
                residual_positions=bundle["final_account_state"]["positions"],
                missing_decisions=sum(
                    r.get("weights") is None for r in bundle["decisions"]
                ),
                rule_blocked_symbols=stats.get("rule_blocked_symbols"),
                operational_scale_or_concentration_effect_dates=int(
                    (t.variance_before_cap - t.variance_after_cap).abs().gt(1e-15).sum()
                ),
            )
        )
    pd.DataFrame(daily).to_csv(
        public / "account_daily.csv", index=False, float_format="%.17g"
    )
    (public / "tracking_summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
