# Stage 2: unchanged equal-forecast model across assets and periods

**The cross-asset replication gate fails.** ETH and SOL both lose money over the full period, and none of the four primary adjusted intervals excludes zero. BTC's original flat-start April–October 2026 result reproduces exactly, but it does not describe the other assets or the 2022 downturn. These are historical simulated net results, not live returns.

The protocol was committed in `dc4e578` before new performance was inspected. The only data-validation exception, committed in `8d4dcd7` before SOL evaluation, is documented in [DATA_NOTE.md](../DATA_NOTE.md). No model settings were selected using these results. Equal weighting means averaging three forecasts within each asset, then applying the existing trading policy. Each asset has a separate $10,000 account; this is not a three-asset portfolio.

## Full-period matched comparison

2022-01-01 00:00 through 2026-10-31 00:00 UTC: 1,764 days, 42,336 hours, 10,584 four-hour decisions per asset. Six basis points per side includes the assumed fee/slippage charge; actual recorded funding payments and final closing costs are included. The 0.5 limit is a target exposure cap at rebalances; exposure can drift between them. Cash earns zero; collateral yield is not modeled.

| Asset | Equal net return | Equal CAGR | Equal maximum drawdown | Price-only net | 0.5 long net |
| --- | --- | --- | --- | --- | --- |
| BTCUSDT | +15.93% | +3.11% | 30.14% | -24.94% | +26.16% |
| ETHUSDT | -31.19% | -7.44% | 38.65% | -43.91% | -13.25% |
| SOLUSDT | -38.47% | -9.56% | 59.65% | -31.95% | +40.22% |

| Asset | Cash | Price only | Price + funding | Price + funding + flow | Equal forecast |
| --- | --- | --- | --- | --- | --- |
| BTCUSDT | +0.00% | -24.94% | -9.34% | +86.46% | +15.93% |
| ETHUSDT | +0.00% | -43.91% | -51.37% | -32.11% | -31.19% |
| SOLUSDT | +0.00% | -31.95% | -37.37% | -32.04% | -38.47% |

The stronger BTC flow-only result is disclosed as a comparator, not promoted to a new winner after observing it. ETH's improvement relative to a worse price-only strategy does not imply a profitable strategy.

## Calendar years and rolling windows

These rows attribute returns from one continuous replay, with positions carried across boundaries. They do not reset equity or positions at each year. Calendar 2026 stops at October 31 00:00 UTC (303 days), so it is partial.

| Period | BTC | ETH | SOL |
| --- | --- | --- | --- |
| 2022 | -24.73% | -33.19% | -36.06% |
| 2023 | +8.92% | +7.35% | +35.81% |
| 2024 | +19.85% | +18.89% | +5.17% |
| 2025 | +3.89% | -10.88% | -32.93% |
| 2026 (partial) | +13.55% | -9.46% | +0.44% |

| Asset | Positive rolling 12-month windows | Worst | Median | Best |
| --- | --- | --- | --- | --- |
| BTCUSDT | 35/46 | -24.73% | +8.28% | +28.78% |
| ETHUSDT | 19/46 | -33.19% | -3.58% | +37.88% |
| SOLUSDT | 20/46 | -36.06% | -7.07% | +35.81% |

There are 46 overlapping completed 12-calendar-month windows, ending monthly from January 2023 through October 2026. Their counts are descriptive, not 46 independent trials. All 58 monthly and 20 quarterly rows, including final partial periods, are retained in the per-asset CSVs.

For comparison with the result that motivated the follow-up, independent fresh-flat-start April 1–October 31 2026 returns are:

| Asset | Equal | Price only | 0.5 long |
| --- | --- | --- | --- |
| BTCUSDT | +11.93% | -2.26% | +6.10% |
| ETHUSDT | -2.14% | +1.14% | +4.00% |
| SOLUSDT | -1.86% | -2.01% | +9.26% |

Fresh-flat annual and 2026 Q1 reruns are in `primary_fresh_start_metrics.csv`. Boundary resets change entry costs and the state of the no-trade region, so they need not equal continuous-return attribution. The original BTC trigger return and its cost/drawdown metrics match to absolute tolerance 1e-8; saved BTC forecasts from 2023 onward match within 1e-14.

## Joint uncertainty and declared gate

Each interval estimates an annual arithmetic equivalent of mean daily net return (or the paired daily-return difference), **not** CAGR, total return, or a forecast of next year's return. Values below are percentage points per year. Five thousand circular date-block resamples use the same sampled dates for all four comparisons, preserving shared market shocks. Seven days is the primary block length.

| Comparison | Mean, pp/year | Marginal 95% interval | Bonferroni 98.75% interval |
| --- | --- | --- | --- |
| ETHUSDT_equal_vs_cash | -5.90 | [-24.19, +12.19] | [-29.37, +16.65] |
| ETHUSDT_equal_vs_A0 | +4.32 | [-2.19, +10.88] | [-3.97, +12.82] |
| SOLUSDT_equal_vs_cash | -5.02 | [-30.56, +18.61] | [-38.27, +25.34] |
| SOLUSDT_equal_vs_A0 | -2.29 | [-7.76, +3.05] | [-8.98, +4.42] |

The four 98.75% intervals use a Bonferroni family adjustment targeting at least 95% joint coverage, subject to the bootstrap approximation. Neither the one-day nor the fourteen-day block check changes the conclusion that all four intervals include zero. Regime changes, historical selection of equal weighting and the small number of assets remain limitations that this adjustment cannot remove. BTC and period-by-period comparisons are descriptive.

## Exposure and concentration diagnostics

| Asset | Mean signed weight | Mean absolute weight | Long / short / flat hours | Descriptive daily market beta | Return with best 5 days set to zero |
| --- | --- | --- | --- | --- | --- |
| BTCUSDT | 0.107 | 0.279 | 63.9% / 36.1% / 0.0% | 0.106 | -6.89% |
| ETHUSDT | 0.146 | 0.231 | 73.7% / 26.3% / 0.0% | 0.168 | -47.83% |
| SOLUSDT | 0.012 | 0.227 | 52.4% / 47.6% / 0.0% | 0.142 | -63.73% |

Deleting the five best days is an outcome-deletion stress, not a tradable alternative. OLS beta/intercept are descriptive; they do not establish statistically significant alpha. Cost, funding, turnover, and all component forecast MSE/IC values are retained in CSVs.

| Asset | Equal forecast IC | MSE skill versus zero | MSE reduction versus price only |
| --- | --- | --- | --- |
| BTCUSDT | 0.0136 | -0.15% | +0.08% |
| ETHUSDT | 0.0067 | -0.23% | -0.01% |
| SOLUSDT | -0.0235 | -1.34% | -0.25% |

## Data and checks

Provider/API/cloud spend: **$0**. The manifest contains 711 monthly ZIPs plus 25 official daily repairs, totaling 13,798,334 compressed bytes. Every file matched its official SHA-256 checksum. Complete hourly price/mark coverage was required; no forward-filled prices were used. BTC/ETH histories start in January 2020 and SOL in October 2020. Monthly model refits use only matured prior labels with training-only preprocessing.

[Binance documents its public monthly/daily files, futures kline schema and checksum verification](https://github.com/binance/binance-public-data). The taker-buy volume is already available in the kline archives, so this pilot does not require paid trade-flow feeds. Binance also notes archives can be revised: saved hashes make this run identifiable, but do not prove the historical data version was available at each original decision time.

Fifteen tests pass, including the original accounting/causality tests and new transfer/calendar/transition checks. Saved ledger identities reconcile within $1e-7; annual returns compound to full-period returns. Future-data mutation leaves past features/forecasts unchanged on all three assets. `primary_validation.json` records checks and result hashes.

Execution remains an hourly-bar approximation using trade-open fills and hourly proxy funding marks. It lacks an order book, queue, impact and full margin/liquidation simulation. Surviving large-cap assets on one venue do not establish generalization to other markets. This is post-selection historical robustness, not an untouched prospective test.

Stage 3 will report the already declared higher-cost, extra-delay, common-history and SOL transition-interpretation checks without replacing this failed primary result.
