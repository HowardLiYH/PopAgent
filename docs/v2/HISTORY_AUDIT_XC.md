# XC2 — September history audit

**Free native price history is usable for a matched five-contract engineering
panel. A full financial replay is not yet cleared.** The entire frozen September
2026 UTC sample downloaded successfully: 21 public requests, 188,096 payload bytes,
$0, no retries, no schedules. No returns, forecasts or strategy PnL were calculated.

[Frozen plan](../../artifacts/v2/xc-history-001/sample_plan.json) ·
[Receipts](../../artifacts/v2/xc-history-001/request_receipts.json) ·
[Offline audit](../../artifacts/v2/xc-history-001/sample_audit.json) ·
[Data notice and reproduction](../../artifacts/v2/xc-history-001/DATA_LICENSE.md).

## Empirical results

| Contract | Hourly bars | Funding archive rows | Observed interval field | Funding event limitation |
|---|---:|---:|---|---|
| BTCUSDT | 720 | 90 | 90 × 8h | All timestamps/rates exactly match 90 REST events; REST labels all Regular and supplies positive settlement marks |
| XAUUSDT | 720 | 180 | 180 × 4h | Archive lacks settlement marks/type |
| XAGUSDT | 720 | 180 | 180 × 4h | Same |
| NVDAUSDT | 720 | 95 | 89 × 8h; 6 × 1h | One hour has two distinct events; no explicit type |
| SPYUSDT | 720 | 95 | 89 × 8h; 6 × 1h | One hour has two distinct events; no explicit type |

All **3,600 bars**, across **720 matched hour slots / 30 dates**, pass timestamp,
OHLC, finite-positive-price, volume and taker-volume checks. No missing/duplicate
hours or zero-volume rows in this sample. All ten ZIP checksums match the provider
files. The **640 funding archive records** have every nominal 8h/4h slot, but this
does not prove all exceptional events or historical restrictions were captured.

Both equity archives use only `calc_time`, `funding_interval_hours` and
`last_funding_rate`. NVDA has events at **September 10 00:00:00.001** and
**00:00:01.002 UTC**; SPY has the same pattern on **September 18**. Each also has
four additional hourly slots on the preceding UTC evening. This is consistent with
the documented US dividend workflow, but is an **inference**, not verified `Special`
classification. A negative rate alone is not a dividend label. Preserve both raw
timestamps; do not floor and deduplicate them or invent a regular schedule.

The two archive rows occur in the same hour, not at identical millisecond timestamps.
The API's documented event type could resolve classification, but TradFi settlement
mark use remains outside the present permission finding. No TradFi REST funding or
mark/index requests were made. Targeted searches found bStock dividend announcements;
those refer to different instruments and are not used as native-perpetual settlement
evidence. [Contract/funding rules and sources](CONTRACT_RULES_XC.md).

## What the checks do and do not establish

BTC's two public histories agree exactly for this month, including recorded
millisecond timing. This validates ingestion consistency, not independent economic
accuracy: both sources are supplied by Binance. The REST response is below its
1,000-row ceiling and every expected eight-hour slot exists.

Funding amounts need `q`, the **actual settlement mark**, and the rate. A trade
close is not that mark. For equity perps, special funding must not also be booked
as a stock dividend. [Eight offline edge-case checks](../../artifacts/v2/xc-history-001/edge_case_checks.json)
reject gaps/duplicates/NaN/impossible volumes, preserve two same-hour events,
accept negative funding, and verify synthetic dividend signs and DST conversion.
These are source/accounting checks, not production ledger integration acceptance.

Monthly files are retrospective and revisable; their receipt and Last-Modified
metadata do not establish the original value's availability at a historical
decision. Future use must declare an archive-as-of timing assumption and sensitivity,
or obtain genuine historical availability evidence. A strict point-in-time replay
cannot claim observed receipt clocks from these files.

The native exchange records were inspected for non-commercial schema/coverage use
under the [dataset terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md).
No wider third-party/vendor-use clearance is inferred. Raw files remain local;
compact derived summaries carry attribution and the relevant data license.

## Readiness after this stage

- **Ready:** fixed September native-price panel for offline engineering and
  retrospective forecast-design planning, with timing/revision assumptions explicit.
- **Partly ready:** BTC price-plus-funding accounting input for this month; still
  needs a scoped causal execution/cost protocol before a new financial result.
- **Not ready:** exact five-contract funding cashflows, full corporate-event
  classification, historical risk/execution restrictions, licensed TradFi mark use,
  or a powered predictive/financial confirmation study.

This closes the XC market batch at **21/25 requests** and **188,096/50,000,000 bytes**.
Unused quota does not authorize an unplanned study or another acquisition. XC3 will
publish the concrete minimal next route; no schedule or scientific gate is advanced.
