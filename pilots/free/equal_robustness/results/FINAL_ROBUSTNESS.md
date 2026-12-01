# Final robustness result: do not spend on this signal yet

**The equal-forecast result does not hold consistently across periods and ETH/SOL.** The original BTC April–October 2026 gain reproduces, but the frozen cross-asset replication gate fails. Higher costs, a one-hour information delay, and a common training start do not rescue ETH or SOL. Keep this as a free research benchmark; the evidence does not justify paid data, a larger agent system, or live deployment on the strength of this signal.

This follow-up averaged the price-only, price-plus-funding and price-plus-funding-plus-flow forecasts within each asset, then used the original trading policy. The three independent asset accounts each start at $10,000. All settings were held fixed: four-hour cadence, monthly expanding ridge fits, train-only preprocessing, strictly matured labels, 0.5 target cap, six-basis-point primary per-side cost and actual settlement events. No LLM or paid API was needed.

## What replicated and what failed

Fresh-flat-start April 1–October 31 2026 equal returns: BTC +11.93%, ETH -2.14%, SOL -1.86%. The BTC ledger metrics reproduce the original run to 1e-8, and saved forecasts match to 1e-14. ETH/SOL fail even on the same dates that made BTC look promising.

Full-period continuous replay is January 1, 2022 through October 31, 2026 00:00 UTC. These are cumulative net returns over roughly 4.83 years, not annual returns.

| Asset | Equal cumulative net | CAGR | Maximum drawdown |
| --- | --- | --- | --- |
| BTCUSDT | +15.93% | +3.11% | 30.14% |
| ETHUSDT | -31.19% | -7.44% | 38.65% |
| SOLUSDT | -38.47% | -9.56% | 59.65% |

| Calendar period | BTC | ETH | SOL |
| --- | --- | --- | --- |
| 2022 | -24.73% | -33.19% | -36.06% |
| 2023 | +8.92% | +7.35% | +35.81% |
| 2024 | +19.85% | +18.89% | +5.17% |
| 2025 | +3.89% | -10.88% | -32.93% |
| 2026 (partial) | +13.55% | -9.46% | +0.44% |

All assets lose in 2022. ETH and SOL also lose in 2025, while ETH loses in partial 2026. Positive rolling 12-month counts are 35/46 for BTC, 19/46 for ETH and 20/46 for SOL. The overlapping windows share observations and must not be counted as independent replications. Annual, quarterly, monthly, rolling and fresh-start results are retained, including losing periods.

![Continuous equity comparison](equal_cross_asset_equity.svg)

All four declared ETH/SOL contrasts—equal versus cash and equal versus price-only—have adjusted intervals containing zero. Seven-day common-date block bootstrap intervals, with one/fourteen-day sensitivity checks and Bonferroni adjustment, support **insufficient evidence of a transferable advantage**. They do not prove the true advantage is exactly zero. The intervals concern annualized mean daily returns, not CAGR. See [the complete primary report](STAGE2_PRIMARY.md) for values and assumptions.

## Every declared sensitivity

| Equal-forecast variant | BTC | ETH | SOL |
| --- | --- | --- | --- |
| Primary: 6 bp | +15.93% | -31.19% | -38.47% |
| 12 bp, policy rerun | -37.80% | -48.91% | -5.55% |
| 12 bp, original quantities | +2.33% | -54.13% | -73.78% |
| Extra hour of input delay | +3.55% | -26.96% | -36.40% |
| All training starts in 2021 | +7.42% | -42.43% | -47.99% |

![Sensitivity comparison](equal_sensitivity_checks.svg)

The two cost checks answer different questions. Re-running the policy at 12 bp changes its no-trade threshold, positions and turnover; it can improve or worsen gross returns. Charging 12 bp on the original 6 bp quantities holds the trades and gross funding/price cash flows fixed, then subtracts the additional fees. It does not hold portfolio weights fixed because lower equity changes the denominator. In that diagnostic, maximum absolute exposure rises to 0.58 for BTC, 0.77 for ETH and 1.38 for SOL; it is not an implementation of the original capped policy.

For BTC, the original-quantity stress reduces +15.93% to +2.33%, while re-running the policy produces -37.80%. Neither should be substituted for the other. SOL improves to -5.55% under the higher-cost policy but still loses; selecting that setting after seeing the result would be a new tuning exercise.

The input-delay check uses features and decision state one additional hour old, then refits under that same rule. It tests information-delay sensitivity, not a literal replay of unchanged orders executed an hour late. The common-history check fits all assets using examples from January 2021 onward; trailing features may use observations before that cutoff, as they would at the time.

The additional SOL funding-transition diagnostic yields -38.81%, a -0.335 percentage-point change from primary. It preserves every funding payment and changes only the denominator of one historical feature observation. The conclusion survives that ambiguity. The [data note](../DATA_NOTE.md) was committed before SOL performance was computed; the primary protocol was not rewritten.

## Why the attractive BTC window is not enough

BTC has only +3.11% simulated CAGR over the broad sample, with a 30.14% drawdown. Removing its five best daily returns changes +15.93% to -6.89%; the same stress leaves ETH and SOL at -47.83% and -63.73%. This is a concentration diagnostic, not a strategy that could know which days to omit. A 0.5 long comparator returns +26.16%, -13.25% and +40.22% on BTC/ETH/SOL respectively, with different and generally larger drawdowns. Absolute return alone therefore does not establish risk-adjusted superiority.

Full-period equal-forecast MSE is worse than a zero-return forecast on all three assets. Forecast loss, trading P&L, and incremental advantage over price-only are different questions; the trading policy is nonlinear and includes turnover penalties. Component forecast losses are provided in `forecast_component_comparisons.csv`. We do not replace the selected equal model with the best-looking component after this test.

| Asset | Price P&L / initial equity | Funding / initial equity | Costs / initial equity | Net |
| --- | --- | --- | --- | --- |
| BTCUSDT | +31.26% | -1.73% | -13.60% | +15.93% |
| ETHUSDT | -4.48% | -3.76% | -22.95% | -31.19% |
| SOLUSDT | -11.25% | +8.08% | -35.31% | -38.47% |

These dollar-attribution ratios sum to net return because all dollar flows are divided by the same initial $10,000. They are not annual yields or compounded standalone strategies.

## Reproducibility, free access and limits

**$0 provider/API/cloud spend.** The local run used 736 checksum-verified official ZIPs totaling about 13.8 MB: 711 monthly and 25 daily gap repairs. Missing hourly bars were repaired only from complete official daily files. Price data were not interpolated. [Binance documents the free public files, futures schema, checksums and potential archive revisions](https://github.com/binance/binance-public-data). Input hashes identify this exact historical snapshot; they cannot establish that the same revised files were available years ago.

Fifteen automated tests pass. Eighteen primary and 32 sensitivity continuous ledger replays reconcile within $1e-7, all positions close, and calendar-year returns compound to the corresponding full run. Three fixed-quantity repricings are checked independently. Forecasts use identical decision dates across comparators, and mutation of future data cannot change prior forecasts. Raw data, forecasts, fills and hourly equity stay local; compact results, source/input hashes, reports and figures are on GitHub.

The study uses hourly trade-open fills and proxy settlement marks. It does not model queue position, impact, intrahour liquidation, exchange outages, collateral yield or full margin rules. The three assets share crypto-market shocks, all survive to the end of the sample, and equal weighting was selected after an encouraging BTC result. This is retrospective robustness evidence, not prospective trading validation.

The useful next step, if this research continues, is a frozen forward paper record using free observations and the existing code. New feature or parameter exploration should be logged as a separate hypothesis and assessed on later untouched data. Paid liquidation data or a more complex agent architecture is not supported by these results.

Reproduction commands and the staged GitHub history are linked in [the follow-up README](../README.md). The earlier liquidation feasibility decision is unchanged; this follow-up tests price, funding and flow only.
