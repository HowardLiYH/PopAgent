# Binance paper test: access verified, historical backtests already completed

**Public Binance access worked on December 1 at 04:41 UTC (November 30, 23:41 New York).**
The user explicitly requested continuing the existing paper experiment and checking
access after the bounded research review. One invocation of the unchanged frozen
runner completed successfully. This is a separately authorized operational action,
not a new efficacy backtest, model change or opening of reserved financial outcomes.

## What the experiment does

It uses official public GET endpoints and twelve local simulated accounts: equal,
price-only, 0.5 long and cash, separately for BTC, ETH and SOL. Each account starts
with $10,000 simulated equity. Equal means averaging price, price/funding and
price/funding/flow forecasts within an asset. Frozen features/hyperparameters remain
fixed; coefficients refit only under the original monthly expanding rule.

**No Binance account, API key, deposit or testnet account is needed for this local
paper simulator.** Its source sends no authentication header and has no order
endpoint. [Binance's security documentation](https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/general-info#endpoint-security-type)
distinguishes freely accessible endpoints from authenticated trading/account routes;
this actual unauthenticated run verifies the endpoints used here. No credential or
account setup was attempted.

Backtesting applies a rule to historical data. Forward paper testing records a
prediction before its future outcome arrives, then simulates a fill using a fresh
quote. The latter helps expose availability, scheduling and execution-proxy problems
that a retrospective replay cannot establish. Neither guarantees tradable profit.

## Backtests came first

The [matched BTC comparison](../../pilots/free/results/STAGE2_RESULTS.md) and
[frozen cross-period/ETH/SOL study](../../pilots/free/equal_robustness/results/FINAL_ROBUSTNESS.md)
were completed before paper setup. These are existing results, not a rerun now:

| Period / metric | BTC | ETH | SOL |
|---|---:|---:|---:|
| Fresh start April–October 2026, equal net return | +11.93% | −2.14% | −1.86% |
| January 2022–October 2026, cumulative equal net return | +15.93% | −31.19% | −38.47% |
| Same long period, CAGR | +3.11% | −7.44% | −9.56% |
| Same long period, maximum drawdown | 30.14% | 38.65% | 59.65% |

The endpoint is October 31, 2026 00:00 UTC, not the end of that calendar day.
Six-basis-point modeled per-side cost, funding and fixed sizing rules are included.
All four declared ETH/SOL replication intervals include zero after the study's
adjustment. Results do **not establish a transferable advantage**; returns, drawdown,
MSE and incremental superiority answer different questions. Cost/delay sensitivities
and losing windows remain in the original report. No new tuning or paid data is
justified by the attractive BTC window. Paper continuation is observation and audit,
with no promotion to real-money execution.

## Verified run and next scheduled decision

[Operational receipt](../../artifacts/v2/paper-access-20261201/receipt.json):
17 official public GETs, all HTTP 200, 144,707 response bytes. Clock, funding metadata,
closed trade/mark bars, funding checks and fresh quotes passed the runner's checks.
Its export verified the complete journal; all received body hashes and the existing
13-file source lock were checked. The prior 231-event checkpoint is still a prefix.
The new audit has **262 events / 4,617 observations**; head
`dd24e983057b6ef90bd27e5a3523ba9e667da74e3d3d399d75a61ec6a47608e5`.

Result: `marked_without_decision`, no error, **six missed decisions, zero prediction
batches and zero simulated fills**. This invocation occurred after the 04:00–04:05
UTC grace window. It refreshed observations/valuations and preserved the missed slot;
it did not invent a historical prediction. There is no forward performance yet.

The hourly minute-1 schedule remains ACTIVE. The next decision is December 1
**08:00 UTC / 03:00 New York**, with the original five-minute window. Successful
future execution requires the computer/app, fresh inputs and all frozen checks;
current access does not certify that future execution or the monthly fit/fill path.
No schedule was replaced, no calendar restarted and no coverage threshold relaxed.

The automatic daily raw-export checkpoint was already published for December 1 with
no predictions. This requested operational report publishes a compact receipt;
raw bodies, seed data, SQLite and the growing local journal remain local. The existing
once-daily/first-prediction export policy and publication marker are unchanged.
No real order, provider charge, cloud service or new collector was created.
