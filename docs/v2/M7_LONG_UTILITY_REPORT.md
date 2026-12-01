# Longer joint portfolio utility — frozen exploratory results

All **54 declared trials** completed, repeated identically and restored exactly. A separate cash-flow reference reconstructed every hourly equity observation. The original hierarchy passes **0/8** required continuation contrasts. Its earlier M4 rejection remains unchanged; no pilot or deployment is promoted.

[Protocol](M7_LONG_UTILITY_PROTOCOL.md) · [runner validation](M7_LONG_RUNNER_VALIDATION.md) · [all summaries](../../artifacts/v2/m7-long-utility-001/summary.json) · [all comparisons](../../artifacts/v2/m7-long-utility-001/comparisons.json) · [manifest](../../artifacts/v2/m7-long-utility-001/manifest.json) · [independent arithmetic audit](../../artifacts/v2/long-utility-audit-001/audit.json)

## Net return and drawdown

Each period starts with 10,000 simulated USDT in one shared BTC/ETH/SOL account. All fees, adverse execution and exact cached funding settlements enter the account. The passive reference holds initial base quantities; active policies share proposal ceilings, not identical realized risk.

| Policy | 2025 base: return / drawdown | 2025 high cost | 2026 Jan–Oct base | 2026 Jan–Oct high cost |
|---|---:|---:|---:|---:|
| Cash | +0.00% / -0.00% | +0.00% / -0.00% | +0.00% / -0.00% | +0.00% / -0.00% |
| Passive long | -8.15% / 21.86% | -8.16% / 21.86% | -7.91% / 20.56% | -7.93% / 20.56% |
| Static risk-scaled | -3.18% / 20.40% | -3.46% / 20.47% | -5.32% / 21.35% | -5.40% / 21.40% |
| Momentum | -39.55% / 41.81% | -46.28% / 48.07% | -18.12% / 29.32% | -26.28% / 35.70% |
| Single model | -3.76% / 14.24% | +1.36% / 8.70% | +1.79% / 8.01% | +1.85% / 8.19% |
| Equal | -6.49% / 12.86% | +8.20% / 9.04% | -1.87% / 11.89% | -6.00% / 14.81% |
| Fixed-share | -3.04% / 11.30% | +7.82% / 10.17% | -2.04% / 10.66% | -9.29% / 16.25% |
| Contextual | -7.04% / 13.97% | +7.21% / 9.01% | -1.95% / 12.06% | -1.97% / 12.26% |
| Frozen hierarchy | -2.21% / 11.53% | +8.08% / 10.06% | -2.14% / 11.99% | -9.86% / 16.25% |

![All policies, both periods and cost profiles](../../artifacts/v2/m7-long-utility-report-001/equity_curves.png)

The 18 two-hour-latency trials have no fills because orders expire before an eligible fill under the frozen two-hour TTL. They remain explicit sensitivities, not evidence of a profitable strategy. Higher assumed execution cost also changes the optimizer’s selected trades; high-cost results are not obtained by merely subtracting a larger fee from an unchanged trade list.

## Required hierarchy contrasts

Differences below are paired means of complete four-hour net equity returns, in basis points per observation. Intervals are pointwise 95% moving-block bootstrap intervals (42 observations per block, 2,000 draws). The required lower bound is **greater than +0.25 bps**, alongside drawdown, turnover and CPU bounds. These are reused exploratory periods, not independent confirmation.

| Period / cost | Comparator | Mean difference (bps) | 95% interval (bps) | All criteria pass |
|---|---|---:|---:|---|
| 2025 / base | Fixed-share | +0.0385 | [-0.1536, +0.2386] | False |
| 2025 / base | Contextual | +0.2319 | [-0.0110, +0.5448] | False |
| 2025 / high_cost | Fixed-share | +0.0119 | [-0.0725, +0.1046] | False |
| 2025 / high_cost | Contextual | +0.0399 | [-0.3078, +0.5032] | False |
| 2026_to_oct / base | Fixed-share | -0.0042 | [-0.1021, +0.1062] | False |
| 2026_to_oct / base | Contextual | -0.0103 | [-0.1563, +0.1276] | False |
| 2026_to_oct / high_cost | Fixed-share | -0.0346 | [-0.0956, +0.0062] | False |
| 2026_to_oct / high_cost | Contextual | -0.4603 | [-0.8672, -0.1116] | False |

All secondary contrasts are retained in the linked comparisons file. Zero baseline turnover makes a turnover ratio unassessable; it is not treated as an automatic pass. No multiple-comparison adjustment or simultaneous-coverage claim is made.

## Realized exposure, turnover and costs

| Period / cost / policy | Mean gross | Mean net | BTC beta | Turnover / initial equity | Fees (USDT) | Funding (USDT) | Fills |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2025 / base / Cash | 0.00% | +0.00% | -0.000 | 0.00 | 0.00 | +0.00 | 0 |
| 2025 / base / Passive long | 36.48% | +36.48% | +0.475 | 0.38 | 1.50 | -134.45 | 3 |
| 2025 / base / Static risk-scaled | 36.11% | +36.11% | +0.465 | 6.03 | 24.14 | -147.53 | 2424 |
| 2025 / base / Momentum | 35.76% | +0.17% | +0.006 | 245.58 | 982.32 | -39.65 | 3486 |
| 2025 / base / Single model | 21.11% | +7.34% | +0.127 | 105.84 | 423.37 | +8.22 | 1888 |
| 2025 / base / Equal | 11.97% | +10.75% | +0.175 | 22.64 | 90.56 | +7.03 | 895 |
| 2025 / base / Fixed-share | 12.29% | +10.24% | +0.191 | 23.25 | 92.99 | +8.26 | 997 |
| 2025 / base / Contextual | 11.38% | +10.42% | +0.177 | 22.04 | 88.16 | +5.86 | 906 |
| 2025 / base / Frozen hierarchy | 11.90% | +10.43% | +0.191 | 23.02 | 92.08 | +7.08 | 969 |
| 2025 / high_cost / Cash | 0.00% | +0.00% | -0.000 | 0.00 | 0.00 | +0.00 | 0 |
| 2025 / high_cost / Passive long | 36.48% | +36.48% | +0.475 | 0.38 | 1.50 | -134.45 | 3 |
| 2025 / high_cost / Static risk-scaled | 36.11% | +36.11% | +0.465 | 6.00 | 24.02 | -147.26 | 2410 |
| 2025 / high_cost / Momentum | 35.70% | +0.17% | +0.005 | 232.12 | 928.46 | -37.17 | 3374 |
| 2025 / high_cost / Single model | 17.95% | +7.52% | +0.144 | 50.31 | 201.23 | +7.45 | 1241 |
| 2025 / high_cost / Equal | 15.44% | +15.44% | +0.260 | 8.15 | 32.59 | -29.30 | 686 |
| 2025 / high_cost / Fixed-share | 15.39% | +15.06% | +0.248 | 8.63 | 34.53 | -25.91 | 745 |
| 2025 / high_cost / Contextual | 14.21% | +14.21% | +0.235 | 6.86 | 27.43 | -21.35 | 757 |
| 2025 / high_cost / Frozen hierarchy | 15.64% | +15.64% | +0.252 | 8.64 | 34.55 | -28.25 | 814 |
| 2026_to_oct / base / Cash | 0.00% | +0.00% | +0.000 | 0.00 | 0.00 | +0.00 | 0 |
| 2026_to_oct / base / Passive long | 31.48% | +31.48% | +0.361 | 0.37 | 1.49 | -44.23 | 3 |
| 2026_to_oct / base / Static risk-scaled | 36.91% | +36.91% | +0.420 | 3.75 | 14.99 | -53.16 | 1931 |
| 2026_to_oct / base / Momentum | 36.88% | +0.44% | -0.055 | 253.43 | 1013.74 | -48.10 | 2920 |
| 2026_to_oct / base / Single model | 29.45% | +1.48% | +0.053 | 83.67 | 334.68 | +13.83 | 1976 |
| 2026_to_oct / base / Equal | 18.92% | +11.94% | +0.167 | 15.05 | 60.21 | +11.97 | 814 |
| 2026_to_oct / base / Fixed-share | 18.76% | +11.52% | +0.164 | 14.36 | 57.44 | +12.06 | 746 |
| 2026_to_oct / base / Contextual | 18.98% | +12.07% | +0.167 | 15.02 | 60.08 | +11.52 | 806 |
| 2026_to_oct / base / Frozen hierarchy | 19.03% | +12.01% | +0.169 | 14.35 | 57.40 | +12.53 | 762 |
| 2026_to_oct / high_cost / Cash | 0.00% | +0.00% | +0.000 | 0.00 | 0.00 | +0.00 | 0 |
| 2026_to_oct / high_cost / Passive long | 31.48% | +31.48% | +0.361 | 0.37 | 1.49 | -44.23 | 3 |
| 2026_to_oct / high_cost / Static risk-scaled | 36.91% | +36.91% | +0.421 | 3.75 | 15.01 | -53.16 | 1945 |
| 2026_to_oct / high_cost / Momentum | 36.86% | +0.46% | -0.056 | 240.73 | 962.90 | -46.45 | 2865 |
| 2026_to_oct / high_cost / Single model | 28.41% | +1.83% | +0.065 | 33.81 | 135.22 | +16.20 | 1270 |
| 2026_to_oct / high_cost / Equal | 13.94% | +11.50% | +0.180 | 4.23 | 16.90 | +26.84 | 840 |
| 2026_to_oct / high_cost / Fixed-share | 11.24% | +11.24% | +0.174 | 3.69 | 14.76 | +28.32 | 727 |
| 2026_to_oct / high_cost / Contextual | 18.02% | +10.37% | +0.169 | 4.46 | 17.82 | +28.15 | 838 |
| 2026_to_oct / high_cost / Frozen hierarchy | 11.49% | +11.49% | +0.176 | 3.58 | 14.34 | +27.16 | 757 |

The BTC regression intercept and beta are descriptive exposure diagnostics, not causal alpha. Monthly returns, annualized volatility/Sharpe (365-day convention), risk rejections, common forecast abstentions, margin stress and all CPU measurements are in each trial summary. Forecast MSE is separate: [per-asset mature-outcome diagnostics](../../artifacts/v2/m7-long-utility-report-001/forecast_loss_diagnostic.json) use the unchanged cached expert models and the replay’s cold-start gates. They do not replace M4’s different adaptation-prefix analysis.

## Validation, scope and reproducibility

- 54 complete repeats and exact final checkpoint restores; every compact export parsed and checked. Public record archives total 205,888,738 bytes.
- 433,512 hourly states reconstructed from cash flows without the production ledger. Maximum absolute discrepancy: 3.6E-34 USDT.
- Same events, common forecasts and common abstentions across policies. Aggregate learning trajectories remain invariant across execution profiles. All nonpassive proposed weights satisfy the frozen covariance/exposure/stress ceilings; realized risk and rejected transitions are reported.
- Complete four-hour bins exclude the final three hourly intervals in each period; total marked return includes those hours. Pending outcomes remain pending. Missing immutable forecast rows are logged common abstentions.
- Exact local checkpoints are retained and hashed; public exports include every compact aggregate/weight, target, risk rejection, fill, equity observation, optimization diagnostic and mature outcome. Shared events and immutable forecast files avoid duplication.
- $0 external data/API cost and zero acquisition/network requests during replay. CPU excludes repeat/restore overhead in the per-policy comparison, while separate validation CPU and total wall duration are reported.
- Historical arrivals, bar execution, liquidity participation and margin metadata are modeled. Venue liquidation tiers, isolated margin, currency conversion, new assets and untouched prospective performance are outside this study. Independent human replication remains outstanding.

## Decision

The frozen continuation flag is `False`. Completing this comparison is not a promotion. Preserve the simple controls and original negative findings. The paired history cannot satisfy P76 generalization or prospective M9 acceptance; those remain open.
