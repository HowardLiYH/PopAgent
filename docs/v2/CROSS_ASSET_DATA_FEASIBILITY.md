# XA2 — free cross-asset data feasibility

**A free five-reference native trade-bar source is empirically usable for schema
work. Predictive readiness is PARTIAL; native financial replay remains BLOCKED.**
This is a bounded feasibility result, not a strategy backtest. XA20–XA27 are complete
as an audit; no GD/G6/G7 or scientific promotion follows.

[Coverage matrix](../../artifacts/v2/xa-feasibility-001/coverage.json),
[disabled candidate panel](../../artifacts/v2/xa-feasibility-001/candidate_panel.json),
[pre-request sample plan](../../artifacts/v2/xa-feasibility-001/sample_plan.json),
[empirical audit](../../artifacts/v2/xa-feasibility-001/sample_audit.json),
[receipts](../../artifacts/v2/xa-feasibility-001/request_receipts.json).

## What was actually checked

Before download, freeze **October 1, 2026 UTC, 1-hour native trade bars**, five exact
identifiers, one date and no alternative-date search. This is a pre-2027 schema/design
sample, not a new confirmation window. Ten requests downloaded five daily archives
and their checksum files. All provider SHA-256 values match.

| Native Binance contract | Raw / schema-usable rows | Missing / duplicate hours | Verified span |
|---|---:|---:|---|
| BTCUSDT | 24 / 24 | 0 / 0 | October 1, 00:00–23:59:59.999 UTC |
| XAUUSDT | 24 / 24 | 0 / 0 | Same |
| XAGUSDT | 24 / 24 | 0 / 0 | Same |
| NVDAUSDT | 24 / 24 | 0 / 0 | Same |
| SPYUSDT | 24 / 24 | 0 / 0 | Same |

The audit checks expected hourly timestamps, finite positive prices, OHLC ordering,
nonnegative volume, taker-volume bounds and native millisecond close times. There
are **120 schema rows, 24 matched hourly slots, one date**, not 120 independent
observations. No returns, forecasts, PnL or skill statistics were calculated.
Archive Last-Modified headers are October 2; they are not certified first-publication
receipts. Historical source availability remains distinct from our December 1 receipt.

Reproduce offline from the exact locally retained bundle:

```sh
python artifacts/v2/xa-feasibility-001/audit_sample.py \
  .evidence/xa-20261201 /tmp/xa-sample-recheck.json
```

Raw files remain local; receipt hashes allow integrity checks but do not themselves
provide independent access or a verified backup. The checked summaries have an
explicit [data license notice](../../artifacts/v2/xa-feasibility-001/DATA_LICENSE.md).

## Source and intended-use decisions

| Feed / intended use | Evidence | Decision and missing prerequisite |
|---|---|---|
| Five native trade-bar schemas | One fixed day, checksums and 120 rows inspected | READY FOR SPECIFIED ENGINEERING USE only |
| Longer Binance native price-forecast design panel | Archive documented; this sample exists | PARTIAL: actual date coverage, revisions, causal availability, regimes and precision unknown |
| Binance continuous marks/index | Public endpoints documented, no sample acquired | UNKNOWN: third-party/reference-use scope, exact constituents and historical completeness |
| Binance ordinary/special funding | API documents `markPrice` and `rateType=Regular/Special` | PARTIAL documentation; empirical cash-flow completeness and event ordering unverified |
| Historical Binance OI | Statistics API documents last 30 days | PARTIAL: not a verified full 2026 panel; current OI cannot backfill history |
| Historical L2, fees, margin and listing universe | Not acquired or historically versioned | UNKNOWN; blocks execution/real-account margin claims |
| Hyperliquid native/XYZ candles | API documents most recent 5,000 candles per interval | PARTIAL documentation; no new history requested; 1h nominal ceiling is about 208 days, not guaranteed coverage |
| Hyperliquid continuous mark/oracle/OI/L2 archive | Official archive is requester-pays, may have gaps | BLOCKED under $0 scope; no LIST/HEAD/GET |
| Cash equities, ETFs and licensed cash indices | Exact securities/reference identities partly documented | UNKNOWN free history/reuse/corporate-action vintages; not used as native perp prices |
| Gold/silver/energy economic reference | Exact vendor/spot/futures/roll definitions incomplete | BLOCKED for cross-reference basis analysis; trade-bar schema remains usable |
| Calendars and macro vintages | NYSE and ALFRED documentation inspected | Calendar design possible; exact venue session/version and macro intraday availability still required |

Endpoint facts above are from the official
[Binance reference](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data),
[Hyperliquid candle API](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint),
and [Hyperliquid archive documentation](https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data).
These are documented capabilities, not empirical all-symbol coverage claims.

The Binance public-data repository explicitly links **dataset terms separate from
its code license**. Version 1.0 permits non-commercial academic/personal backtesting,
requires attribution/share-alike for redistributed derivatives, excludes commercial
use, and retains third-party restrictions. This supports the narrowly scoped native
trade-bar check; it does not confer a blanket right to external reference series.
[Dataset terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md).
No legal eligibility-to-trade conclusion or change to earlier downloads' terms is made.

The archive documentation describes later corrections. Preserve the actual object
hash and its receipt; never silently replace a source version with a revised file.
Daily delivery is retrospective, so an archive close cannot automatically become a
feature available at that close. [Public-data documentation](https://github.com/binance/binance-public-data/blob/master/README.md).

## Clocks, sessions and validity

Keep `event_at`, exact-version `source_available_at`, `received_at`,
`processing_complete_at` and `decision_at` separately. Admissible information must
finish processing before the decision. Unknown original availability means a
historical timing assumption needs explicit justification/sensitivity; it is not
made observed by adding a fixed minute/hour. Archive-based delayed forecasts and
real-time receipt forecasts are different estimands.

Perp trading can continue while the economic reference is closed. NYSE core hours
are 09:30–16:00 America/New_York, with holidays/early closes; UTC offsets change with
DST. This is a reference-calendar input, not proof every linked instrument uses the
same extended/overnight sessions. An unchanged closed-session quote is stale, not
fresh. Track session, last actual reference update, oracle age and reopen separately.
[NYSE calendar](https://www.nyse.com/trade/hours-calendars).
Binance's session-sensitive methods and historical changes are in the
[catalog findings](CROSS_ASSET_UNIVERSE.md). Corporate actions must follow the perp's
own effective notice; stock adjustment factors cannot silently rewrite fills or marks.

ALFRED distinguishes revisions by real-time/vintage dates. A vintage *date* alone
does not establish an intraday release timestamp or receipt. First study excludes
macro values until those clocks and per-series rights are verified.
[ALFRED timing](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html).

Current listings create survivorship bias if imposed retrospectively. Onboarding,
halt/delist events, namespace reuse and specification changes need effective and
available times. Missing rows/volume/OI are not zero. Funding, cash distributions,
price returns and forecasts have distinct units and horizons. No synthetic prelisting
perpetual, historical funding from a current rate, or cash close as a fill is allowed.

## Panel and sample-size decision

Retain BTCUSDT/XAUUSDT/XAGUSDT/NVDAUSDT/SPYUSDT as a **conditional** five-reference
panel. SPY is an ETF role; QQQ is a documented alternate. All five pass this schema
check; none is admitted to a financial replay. Native Hyperliquid BTC plus XYZ metals,
NVDA and SP500 is an index-based alternative with separate unresolved history and
rules, not a silent ETF substitution. Additional equities/energy are deferred on
scope/data quality, never selected by observed returns.

A first narrow question can use **native trade-price variance**, own-history and a
fixed cross-asset lagged-variance group. It avoids unverified cash-index feeds and
does not claim mark risk, liquidation risk or directional alpha. Separate mark-risk
or basis studies remain blocked by the affected feeds.

Using April 7–November 30, 2026 as a *possible design envelope* would provide at
most 238 calendar daily decisions before warm-up, gaps or maturity losses, and only
34 nominal seven-day blocks. Coverage has not been established over that envelope;
neither number is an effective sample-size or power estimate. Cross-assets share
dates and shocks. Variance, dependence, meaningful-effect precision and full-decision
power are **UNKNOWN**. One sampled date cannot estimate them. Longer per-source
histories may support other questions; do not force all work to the shortest overlap.

## Exact stop and next prerequisite

The market acquisition batch is closed at **15 requests, 1,507,068 bytes, $0**, well
below 25 requests/50 MB. XA2 itself added ten requests and 7,820 bytes. No failure,
retry, paginated history or additional sample date. Ordinary documentary reads are
separate; web/connector transfer bytes are not exposed. One direct XYZ doc attempt
returned 403; that path was stopped. No new collector or schedule.

The minimum next *source clarification* is an authoritative contract/data statement
covering the five candidates' exact units/reference definitions, historical rule
versions and whether native mark/index and special funding histories are licensed
and complete for non-commercial research. Do not pay for an archive to guess this.
The narrower trade-variance design could proceed later with its own approved causal
availability/coverage/power audit, even while execution/reference gates stay blocked.
Neither continuation is authorized automatically by this checkpoint.
