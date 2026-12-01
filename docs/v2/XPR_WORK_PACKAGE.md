# XP-R bounded offline integration — December 1, 2026

The user adopted the XP-R handoff. Its scope supersedes the XV stop only for this
package. Starting main is `906f6a55b5322a4884c92cf445a291d131c5df2a` (PR #30;
CI 46670738623 passed). [Frozen machine specification](../../configs/v2/xpr_frozen.json)
and [funding request list](../../artifacts/v2/xpr-scope-001/funding_plan.json)
precede every new outcome. No original result or master requirement is rewritten.

- [x] XP0: verify 1,399 protected files, both canonical archives (483 files),
  13 native identifiers, source rights and fixed request budget; freeze settings.
- [x] XP1: typed archived risk adapter, causal correlation and actual matched scores.
- [x] XP2: N-asset allocation, independent risk and complete 5/13 synthetic accounting.
- [x] XP3/XP4: eligible historical replay, funding audit, every cost policy and reconciliation.
- [x] XP5: one fixed weekend association/strategy diagnostic with exclusions.
- [x] XP6: disabled local logger; synthetic append/maturity/restart only.
- [x] XP7: V3 planning sensitivity, restore receipts, final evidence and decision.

**Complete:** [final checkpoint](XPR_CHECKPOINT.md). Stop and review; no automatic continuation.

## Fixed comparison

Reuse XV EWMA, local HAR and pooled-intercept forecasts without refitting. R2 uses
V3 below verified listing age 120 days and V1 thereafter; crypto with unknown listing
requires 120 observed eligible days and is labeled history-based. Ambiguous threshold
age abstains. No fallback. This new policy is exploratory and is not promoted.

Cross sample: April 7–October 31, 2026; the last decision needs its later endpoint.
Separate 2025 BTC/ETH/SOL reference. Prior data are warm-up; neither sample is untouched.
Fixed risk baskets: all 13, original five core, three crypto. Fully synchronous daily
cross-products need 25 eligible endpoints. Correlation uses 60 most recent strictly
mature matrices, minimum 30, shrunk 20% toward identity; no pairwise gap filling.
Same equal-long and prior-60-day-sign basket weights compare all risk policies.
Individual natural masks, triple common masks and young R2/EWMA pairs remain separate.
Date-equal loss differences use 2,000 calendar block draws (7/14/28 days), seed 20261201.
Normalized QLIKE requires positive outcomes; cash is not scored. Risk thresholds are
realized variance above 1x/2x/4x predicted variance. No score-based universe selection.

P0 cash, P1 long and P2 60-day log-return signs are fixed controls. Allocate inverse
volatility, scale down to a 10% annual forecast-risk ceiling, never lever up; clip each
weight to 25% without redistribution. Invalid risk means hold/abstain. An eligible
operational subset needs joint mature history; an ineligible held asset blocks the
whole decision. Account continuity survives universe entry. Direction requires every
hourly endpoint, not only two endpoints. This is not general equal risk contribution.

Research rules: 10,000 USDT initial cash, gross <=1, 1x notional margin, 2% gap reserve
plus fee/slippage and pending endpoint exposure, 0.000001 quantity step, 0.00000001
price tick, minimum order notional 1 USDT. These are supplied proxy rules, not dated
exchange filters. Base costs 5 bp fee +1 bp adverse slippage per leg; doubled 10/2.
Proposal uses current equity and known prices at t; earliest fill t+1h hourly open,
expiry t+2h. Slippage enters fill price once; fees remain separate. Target [t,t+24h]
variance differs from the actual executed holding window. No 09:30 reconstruction.

Funding uses raw timestamp and source row identity. Exact ties freeze funding before
fill (stress the reverse convention in fixtures). Modeled accounting knowledge is
effective+5 minutes; effective quantity is recovered from prior fills, never final
quantity. Proxy reference must have close boundary+5 minutes strictly before effective
time. Verified funding uses actual applicable references/classification where supplied;
both retain explicit native-trade valuation. TradFi exact settlement remains blocked.
No fake mark/oracle events, no dividend duplication, no negative-rate type inference.
Missing source periods are excluded by declared source coverage, never zero-imputed.
The approximate stream cannot establish exceptional-event completeness. Fixed-intent
funding reference sensitivities ±1/5% are assumptions, not confidence intervals.

## Weekend test and sources

Six equity/ETF perps only. Friday20:00 to Sunday20:00 America/New_York boundary closes;
future moves to Monday10:00 (primary) and16:00 (secondary). Enter reversal at Sun21:00
open only if absolute log move exceeds .005; exit Mon10:00 open. Same base/double costs.
Report all opportunities including no trades, conditional trades, funding exclusions,
pooled/asset-intercept slopes, weekend block uncertainty (1/2/4 weekends), leave-one-out.
Both Friday and Monday must be full regular sessions; endpoints must lie in the fixed
sample. Holidays/early closes are frozen in config from [NYSE](https://www.nyse.com/trade/hours-calendars)
and [Nasdaq](https://www.nasdaq.com/holiday-trading-hours). [Nasdaq's dated July alert](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2026-31)
resolves a stale mobile-calendar snippet: July3 is closed (either interpretation excludes
that weekend). No calendar assertion about Binance oracle reopening.

[Blockworks, August 3](https://app.blockworks.com/report/weekend-trading-evidence-of-price-discovery-in-hyperliquid-s-weekend-markets)
is motivation about Hyperliquid stock perps through July2026, not evidence of Binance
reversal. No external regression coefficients are adopted. Reviewer utility and mature
HAR checks lack exact reproducible reviewer artifacts. Optional utility score omitted;
it would not measure this capped portfolio's realized wealth.

## Boundaries, rights and execution

[Native dataset terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md)
(v1.0, August26,2026) permit this noncommercial historical research under CC BY-NC-SA4.0;
retain attribution and license. No vendor marks/index/constituent data acquisition.
Public documentation access is separate from the market request ledger. Prior caches
remain pinned; funding batch is 132 fixed GETs (ZIP/checksum), <=200 requests total,
<=200MB, $0, zero retries/redirects, stop on denial/payment/size cap. No unused XV/XC quota.
Each execution phase <=45 minutes CPU-only and <=2GB evidence. Full rows stay ignored
locally with hash manifests and restore instructions; Git <=1MB/file, <=5MB/run.
Local bundles are not remote backups. Independent reference accounting checks all states.

The tested V4 increment is closed for this cycle. No new specialist/MoE tuning, MPP
reopening, HIP-3 data, reserve outcomes, new services, orders or scheduling. Logger is
disabled; only synthetic tests. Future logging activation and scientific holdout opening
need separate user authorization. Proposed daily slot 23:59UTC targets next00:00UTC;
late actual receipts or processing cause missed slots, never backfilled predictions.

| Original area | XP contribution | Original status |
|---|---|---|
| F02 | Additive typed variance/proxy contracts | no automatic promotion |
| M2 | Archived forecast adapter and matched risk scores | exploratory |
| M7 | N-asset reference allocation/accounting | engineering; no efficacy |
| M8 | Disabled forecast logging fixtures | no prospective validation |
| GS | Permissions, chronology, reserves, independent risk, accounting | required; no scale certification |

Canonical count stays **66/126**. Publish reviewable stage PRs and merge after scoped
CI under standing user authority. Stop after XP7 and review evidence; a correct bounded
offline pipeline is not production, exact exchange accounting or independent confirmation.
