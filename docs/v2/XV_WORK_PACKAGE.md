# XV — results-first native-price volatility study

User adopted the December 1 reconciled XV handoff. Base main:
`20d52bb4ab37571c74cb69e860a9874d3a9814f9`; CI 46650172981 passed.
This authorizes implementation, free native-price acquisition and exploratory runs
in this package. No additional approval between ordinary stages. Canonical progress
remains 66/126; XV IDs are separate. Earlier results/source locks are immutable.

- [x] XV00 reconcile main, CI and reviewer files; exact `cross_asset_vol.py` absent.
- [x] XV01 record tiers, settings and stopping rules before outcomes.
- [x] XV10 inventory/hash eligible native caches and source rights.
- [x] XV11 freeze/acquire bounded native hourly history, verify checksums.
- [x] XV12 publish core/extension coverage and excluded candidate catalog.
- [x] XV20 implement additive panel, targets, models and offline runner.
- [x] XV21 preserve identity, units, source/receipt/assumed-availability clocks.
- [x] XV22 validate timing, missingness, maturity, refits and reproducibility.
- [x] XV30 independent legacy comparison; external seven-asset claim unverified.
- [x] XV31 run V0–V5 and eligible V6; publish all cells/coverage.
- [x] XV32 run separate 60/120/240/480-day emulated history diagnostic.
- [x] XV40 report matched effects, dependence-aware uncertainty and decision.

## Frozen research settings

Primary interval 1h, midnight UTC origins, next 24 hourly squared log returns from
25 boundary prices. Modeled availability is boundary+5min, distinct from actual
archive receipt. Features use 1/7/30 nonoverlapping daily RV summaries ending t−1h.
No boundary-t close in predictors. Zero-volume or zero-trade endpoints are ineligible
for primary windows; true flat traded prices yield zero RV and remain eligible.
No filling gaps, cash adjustments or outcome-based filtering. Unknown reference
state/event cause remains unknown; native jumps are retained.

Monthly expanding refits at first-of-month 00:00 UTC; labels mature strictly before
fit. V1 needs 30 mature rows; pooled models need 60 rows and two instruments. Pooled
training weights equal per asset-date row. V1–V5 fit log(max(RV,1e-12)), train-only
standardized predictors, unpenalized common intercept. Objective mean squared log
error + .01 common slope squared norm + .1 deviation squared norm. V3 deviations
are asset intercepts; V4 asset intercept/slopes; V5 class intercept/slopes. Deviations
for assets/classes with fewer than 30 mature rows remain zero; unseen IDs use shared
prediction. Empirical training residual smearing is global per fitted model (local
for V1); residuals are numerically clipped to [-50,50] before exponentiation,
with counts reported. Log prediction before exponentiation is clipped to [log(1e-12), log(10)],
with counts reported. No tuning. V0 last RV and recursively initialized EWMA(.94)
use the full valid past-offset RV sequence; missing observations reset EWMA rather
than fabricate history. For emulation, EWMA is recomputed inside the same cap.

V6 adds other-asset mean log-RV(1/7/30) versus three own daily-RV lags (2/3/4),
same ridge and common training/evaluation masks. Cross context needs at least one
eligible other asset at that origin. Primary V4−V1 and V4−V3 share a three-model
mask within genuine [60,120)-day rows. All other model comparisons are descriptive.

Legacy study uses cached BTC/ETH/SOL, training from available 2020 history, scored
January 2022–March 2026; it is not Claude's unprovided seven-asset reproduction.
Cross study uses the five core contracts, eligible fixed extension and cached
ETH/SOL donors, scoring through October 31, 2026. No prelisting padding. Both
studies use only past mature rows; cross pooled coefficients can use older crypto
history. Per-target emulation uses only legacy assets, caps 60/120/240/480 days at
each monthly fit; target training **and feature warm-up endpoints** must lie inside
the cap for every model/transform/smearing fit. Donors retain eligible past history.
Evaluation features must also fit inside that cutoff's history cap.

Loss L=log(h)+y/h includes zero targets; normalized Q=y/h−log(y/h)−1 uses an explicitly
counted positive-target paired subset. Percent changes only use positive comparator
Q. Date-equal paired effects; asset-macro/per-asset and leave-one-instrument-out
sensitivities. Circular date-block bootstrap: 2,000 draws, seed 20261201, primary
14 calendar days, descriptive 7/28. Empty calendar dates remain in the resampling
grid; require >=4 nonoverlapping blocks and >=20 observed dates for a CI. Otherwise
N/A. Pointwise exploratory intervals, not corrected confirmation. Useful genuine
coverage threshold is >=3 instruments and >=2 distinct launch dates, plus informative
date blocks. Promising rule: V4 vs V1 positive-target Q reduction >3%, absolute
all-target 95% upper bound <0 and useful coverage; assess V4−V3 incremental benefit.
Do not promote V5 as a substitute winner. No robust lead closes/defers this candidate.

## Access, tiers and limits

Engineering permits deterministic parsing/fixtures. Exploratory permits these
declared fits on eligible historical native prices despite explicit retrospective
availability/calendar/settlement uncertainty. Confirmatory requires a frozen,
powered design and separate approval before untouched outcomes. Financial efficacy
is not authorized; no PnL, new portfolio or mark/funding acquisition in XV.

$0, <=250 market requests including failures/checksums, <=1 GB payload, no retry or
redirect/bypass, core <=150 / extension <=100. Freeze exact request manifest first.
45 minutes and 2 GB complete new local evidence per data/engineering/model phase;
stop/report, never fabricate completion. Ordinary documentation reads are separate.
No VPN changes/dependent restricted endpoint, account, credentials, provider message,
cloud, requester-pays, new service or schedule. Existing schedules stay cancelled;
separate collector untouched. Native Vision research terms require attribution and
CC BY-NC-SA derived-data notice; no vendor-data permission is implied.

Use existing artifact limits (1 MB/file, 5 MB/run); full forecasts/fit snapshots/raw
inputs remain hashed locally when larger. Push/merge checked stages. Stop after
the empirical report; no automatic confirmation or further candidate search.

## Completed exploratory checkpoint

[XV results](XV_VOLATILITY_RESULTS.md): fixed comparisons and every declared cap/cell complete. Sharing is promising against local HAR on genuine young contracts; the extra V4 increment over V3 is inconclusive. Prefer simpler pooling, defer specialist expansion and untouched confirmation. A design-only confirmation feasibility draft is deferred on precision. No spending, scheduled task, collector change or financial promotion. Canonical count 66/126. STOP after this package.
