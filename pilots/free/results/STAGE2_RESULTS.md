# Stage 2: matched free-data experiment

Protocol was pushed before model runs: [stage 1, 015baf5](https://github.com/HowardLiYH/PopAgent/commit/015baf549b7e94fd09144d8426788112878b6422).

**Decision: the predeclared primary research gate did not pass.** The new extension is inconclusive about incremental trade-flow value. Do not buy data or build the full architecture on these results.

Primary period: April 1 through October 31, 2026 at 00:00 UTC (213 days). There are 1,278 matched four-hour decisions, with no missing decisions. All variants use the same training rows, decision dates, starting equity, policy, 0.5x target cap and 6 basis points per one-way trade. Actual funding, mark changes, delta-quantity costs and final close are included. The common endpoint deliberately excludes the final October day because the November 1 opening mark is outside the downloaded archive window.

| model | Net return | Max drawdown | Sharpe (descriptive) |
|---|---|---|---|
| cash | 0.00% | -0.00% | — |
| long_0_5 | 6.10% | 15.91% | 0.63 |
| momentum24 | -14.85% | 18.56% | -1.36 |
| A0_price | -2.26% | 9.16% | -0.32 |
| A1_funding | 0.25% | 10.80% | 0.10 |
| A2_flow | 4.99% | 11.05% | 0.61 |
| A2_flow_basis | 4.66% | 11.00% | 0.58 |
| equal | 11.93% | 6.25% | 1.53 |
| fixed_share | 11.65% | 6.23% | 1.50 |

The ensemble averages forecasts of the three nested A0/A1/A2 models before applying the same policy. Its secondary result is not a selected replacement for the predeclared flow test. Fixed-share also combines these three models; it does not test hierarchy, context memory or transfer.

Flow improves net return by 4.74 percentage points, but forecast MSE worsens by 0.627% of the zero-forecast MSE. The paired seven-day bootstrap interval for MSE improvement is [-1.548%, 0.442%]. Mean hourly return improvement is 0.095 bp, interval [-0.452, 0.715] bp. These intervals concern paired mean differences, not compounded-return confidence bounds. Forecast improvement and trading utility are distinct quantities.

The earlier 2023–March 2026 period has A2 net return 156.61% versus A1 20.22%. That historical strength does not establish robustness in the new extension. Some historical periods were already inspected in earlier audits. No prospective performance is claimed.

Cost sensitivity (each scenario reruns the policy, including the no-trade region):

| model | 0 bp | 6 bp | 12 bp |
|---|---|---|---|
| A0_price | 5.28% | -2.26% | 7.03% |
| A1_funding | 9.06% | 0.25% | 0.47% |
| A2_flow | 17.46% | 4.99% | 2.53% |
| A2_flow_basis | 17.39% | 4.66% | -0.60% |
| equal | 8.88% | 11.93% | -0.02% |
| fixed_share | 8.95% | 11.65% | 2.72% |

![Extension equity](equity_extension.svg)

All planned 1h/4h/8h/24h results, including negative ones, are in `financial_metrics.csv` and `forecast_metrics.csv`. `paired_intervals.csv` contains marginal paired intervals and 1/7/14-day block sensitivity for the primary horizon. Secondary horizons use seven-day blocks. No multiple-testing-adjusted discovery is claimed. `fit_audit.csv` records training-label maturity for every fit.

Data: 246 monthly Binance archives plus nine official daily mark-price gap repairs, all verified with the exchange's published SHA-256 files. Total archive bytes: 5,011,075. Source and output provenance is recorded in manifests. No OI or full order-book features are used; mark/trade basis is an explicitly separate ablation. Data files are not redistributed in Git.

Validation: accounting golden cases, independent cash-plus-inventory reconciliation, settlement sign/timing, post-cost target sizing, drift rebalances, final exit, initial drawdown, common training rows and future-mutation checks. Ledger residuals are below 4.55e-10 dollars, and every position is closed at its period endpoint. Execution remains bar-based: settlement mark is approximated by hourly mark-open, timestamp jitter is normalized, and full exchange margin, queue, impact and historical fee-tier behavior are not modeled. Sharpe is descriptive; inference uses paired blocks.
