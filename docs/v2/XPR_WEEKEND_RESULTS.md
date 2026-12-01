# XP5 fixed weekend reversal study — closed for this cycle

The frozen Binance reversal diagnostic is negative after costs and remains imprecise.
**Do not promote this signal or start another threshold/horizon search.** No new
independent trial is proposed from this result.

The sample has150 matched stock/ETF-weekend opportunities,25 distinct weekends
and53 executed trades across NVDA,SPY,QQQ,AAPL,TSM,TSLA. Candidate Fridays run
April10–October30,2026; holiday-adjacent May22/June19/July3/September4 are excluded.
October30 is excluded because its Monday endpoint is outside the frozen window.
The last included Monday is October26. No missing native endpoints in the eligible
sample. Every instrument/week row, timestamp, no-trade and exclusion is retained.

## Fixed clock and arithmetic

Signal W=log(Sunday20:00 close / Friday20:00 close), America/New_York with DST.
Signal available20:05; entry is Sunday21:00 hourly open, exit Monday10:00 hourly
open. Descriptive outcomes instead use Monday10:00 or16:00 boundary closes.
The10:00 proxy is the prespecified correction for unavailable09:30 hourly data.
No interpolation or assertion about Binance reference/oracle reopening is made.

Trade sign is−sign(W) only when abs(W)>.005. Quantity is fixed from the observed
Sunday signal close, with the supplied2% collateral/cost reserve and Decimal
rounding; an unexpectedly large entry gap cannot authorize leverage. Returns are
signed simple PnL per actually filled initial notional, not log returns and not
returns of the shared13-contract portfolio. Exit orders preexist the exit open.
Adverse slippage is embedded once, fees are separately charged on both legs.
The per-opportunity diagnostic does not assume simultaneous portfolio capacity.

| Cost | Accounting | Mean per eligible opportunity, bp | Mean per trade, bp | Primary95% interval on opportunity mean, bp |
|---|---|---:|---:|---|
| 1x | price minus fee/slippage, excluding funding | -4.418 | -12.503 | [-21.964, 13.030] |
| 1x | plus recorded funding using trade-price proxy | -4.151 | -11.747 | [-21.664, 13.242] |
| 2x | price minus fee/slippage, excluding funding | -8.655 | -24.495 | [-26.774, 8.796] |
| 2x | plus recorded funding using trade-price proxy | -8.388 | -23.739 | [-26.345, 8.888] |

No-trade opportunities contribute zero to the unconditional mean. Conditional means
use executed trades only. Each traded window contains one observed funding record:
53 events, all classification UNKNOWN; no actual settlement reference or corporate
completeness claim. Price-only costs and proxy-accounted numbers remain separate.
Gross open-to-open reversal return averages about−0.512bp per trade even before
fees/slippage/funding; there is no positive transaction-cost allowance in this sample.

| Descriptive future endpoint | Specification | W slope | Primary95% interval |
|---|---|---:|---|
| future10 | pooled intercept | -0.356550 | [-0.808054, 0.057746] |
| future10 | asset intercepts | -0.354063 | [-0.825407, 0.089692] |
| future16 | pooled intercept | -0.084190 | [-0.787370, 0.603350] |
| future16 | asset intercepts | -0.133144 | [-0.862994, 0.583583] |

These estimate a subsequent native-perp return association, not a reopening carry
ratio or causal effect. Primary uncertainty resamples2-weekend blocks jointly across
all assets;1/4-weekend sensitivities and every leave-one-weekend-out estimate are
in [all results](../../artifacts/v2/xpr-weekend-001/results.json). Twenty-five weekends
provide only12 primary two-weekend blocks and6 four-weekend blocks;150 rows are
not150 independent market experiments. No endpoint is selected after seeing results.

[Blockworks August3 research](https://app.blockworks.com/report/weekend-trading-evidence-of-price-discovery-in-hyperliquid-s-weekend-markets)
concerns Hyperliquid weekend price discovery through July2026, not this Binance
reversal or these timing endpoints. We do not import its coefficients or claim exact
replication. Session exclusions use the frozen [NYSE calendar](https://www.nyse.com/trade/hours-calendars)
and [Nasdaq calendar](https://www.nasdaq.com/holiday-trading-hours); calendar alone
does not validate a Binance oracle schedule.

Execution 155.20s; full independent rerun 159.31s. All row hashes,
regressions, bootstrap intervals, strategy results and exclusions reproduced exactly.
No new requests/fits or spending. Local archive includes both runs, source and freeze;
native input dependencies are in the complete XP replay bundle. Fresh extraction is
verified; this is local storage, not a remote backup. CC BY-NC-SA4.0 attribution retained.

Reproduce with `PYTHONPATH=. python tools/v2/run_xpr_weekend.py --output NEW_LOCAL --artifact NEW_SUMMARIES`
using exclusive destinations. Source commit72186e2; repeat entry-point commit0deb285.
XP3 merged[#35](https://github.com/HowardLiYH/PopAgent/pull/35), main d11bcaeb;
CI46689009151/46688986177 passed. No schedules, orders or confirmation opened.
