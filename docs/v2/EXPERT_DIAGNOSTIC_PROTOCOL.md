# Existing-expert diagnostic: frozen descriptive definitions

ID `expert-quality-001`; Package E. Frozen before computing this diagnostic on
previously inspected public `m2-cached-001-r4` forecasts and model metadata.
This is not a new backtest, fitting step, primary efficacy study or untouched test.
All 12,039 existing rows are eligible; report 2025 and January–October 2026 separately,
BTC/ETH/SOL separately and common-origin pooled panels. Do not select an ensemble.
Input files must match the existing manifest's SHA-256; record the manifest hash too.

Four expert names/columns and target semantics remain those of the cached run.
Bias = mean(prediction − outcome); MSE/MAE compare to the zero-return forecast.
Equal = arithmetic mean of four; leave-one-out = mean of each fixed three-subset,
with all four reported against equal. No fitted coefficients, weight optimization or
selection. Verify stored equal and zero columns. Zero return is a forecast control;
no-trade is a financial policy and has no simulated P&L in this diagnostic.

For context, derive only backward-looking proxies from cached four-hour outcomes:
six preceding consecutive returns give 24-hour compounded momentum and population
standard deviation of six four-hour returns. These are NOT the original hourly
volatility or router context. The previous interval's label is available at the
original modeled decision (origin + 5 minutes + 1 ms). Calendar reindex first:
missing intervals break a window. Volatility high/low uses the median of the
preceding 42 such volatility values, requiring all 42; threshold excludes current
volatility. Contexts: all, high/low volatility, positive/nonpositive momentum.
No future thresholds and no new raw data. Funding conditional errors are unavailable:
the cached forecast/model metadata does not identify the realized funding input.
Do not invert funding-bucket forecasts into purported funding observations.

At each slice report sample rows, distinct dates, supported seven-day blocks,
context coverage, error/bias intervals, forecast/residual correlations, forecast
spread and fractional tie-aware best-expert frequencies (also including zero as
a fifth contestant). Residuals share the same realized return, so high residual
correlation alone does not establish duplicated features or absence of complementarity.
Covariance effective rank is descriptive, not a latent-factor estimate.

Uncertainty: 2,000 circular moving-block draws, block length 42 four-hour origins
(seven days), seed 2026120101. Draw calendar indices once per year and retain all
assets in a selected date together; condition inside each draw, never independently
resample assets or individual conditional rows. Relative MSE = 100*(mean candidate
squared error / mean reference squared error − 1), recomputing denominator per draw.
Percentile 95% intervals are pointwise exploratory, not simultaneous or confirmatory;
no hypothesis selection/promotion, effective independent sample size or power claim.
Block count is a support summary, not a proof of independence. Mark contexts with
fewer than 100 rows or 10 supported blocks as rare/fragile; disclose invalid draws.
No additional bootstrap settings or sensitivity searches after inspection.

Report two explicitly unattainable hindsight diagnostics: best fixed expert selected
on each examined asset/year; and minimum squared loss across the four experts at
each outcome. These use future labels, incur no implementable routing latency/cost,
and cannot support prospective skill. Their purpose is descriptive headroom only.

Output: compact per-asset and pooled JSON, input/source/protocol hashes and a report;
less than 1 MB per file and 5 MB total. No row-level duplicate forecasts. CPU-only,
no network/paid service/credentials, no new trading simulation. Future hypotheses
must be separately designed and approved; preserve reserved 2027 outcomes and all
existing protocols, snapshots, journals and calendar. Stop after this diagnostic.
