# XP-R completed bounded checkpoint — December 1, 2026

**XP0–XP7 are complete within their stated scope.** The repository now has a runnable,
deterministic N-instrument offline risk-to-account path, actual matched risk scores,
eligible historical portfolio results, one closed weekend study and a disabled logger.
Exact TradFi settlement accounting and a complete original-period 13-contract
financial backtest remain blocked. No forecasting/trading candidate is promoted.
The canonical master remains **66/126**; schedules remain cancelled.

## What was executed

| Stage | Evidence and result | Boundary / decision |
|---|---|---|
| XP0 | [Frozen scope](XPR_WORK_PACKAGE.md), 1,399 protected files, both XV archives and exact identifiers verified | Original code, results, calendars and model settings preserved |
| XP1 | [Risk scores](XPR_RISK_RESULTS.md): 11,397 forecast contracts, 5,653 score rows; all fixed baskets/masks retained | Archived forecasts only; zero refits; historical modeled availability |
| XP2 | [N-asset engineering](XPR_ENGINEERING.md): 16 complete/cash cases across 1/3/5/13 assets and two funding schemas; 248 states | Independent quantity/cashbook checks, failure controls and restart pass; research execution rules |
| XP3/4 | [Historical replay](XPR_PORTFOLIO_RESULTS.md): 39 combinations, 585,232 states, zero difference from the independent inventory cashbook, all saved commands re-executed exactly | Full-period 13-contract and exact TradFi accounting are not established |
| XP4 | [Funding audit](XPR_FUNDING_AUDIT.md): 132 GETs, 71,877 bytes, $0; 15,060 retained records including reused receipts | Four June 24 missing rates; TradFi settlement reference/type gaps retained |
| XP5 | [Weekend study](XPR_WEEKEND_RESULTS.md): 150 opportunities, 25 weekends, 53 trades; exact repeated analysis | Negative base/double-cost means; candidate closed for this cycle |
| XP6 | [Logger readiness](XPR_LOGGER_READINESS.md): synthetic forecast/missed-slot/outcome journal, exact repeat/restore, duplicate-safe scoring | Disabled; zero actual forecast calls, orders or schedules |
| XP7 | [Planning sensitivity](XPR_CONFIRMATION_PLANNING.md), final integrity checks and complete restore instructions | Full-decision power not established; confirmation deferred |

The 13-asset equal-long risk basket has 123 common dates: normalized QLIKE is
0.456574 EWMA, 0.401833 local HAR and 0.401046 age-switched pooling/HAR. Lower is
better. The incremental R2-minus-HAR difference is -0.000787 with a 14-day-block
interval [-0.005943, +0.004130], so that extra policy has no clear advantage here.
Young individual-contract and mature crypto results have separate masks and limits.

Portfolio returns are mixed and cost-sensitive. For example, cross-asset P2/local-HAR
returns +1.518% at base costs and -0.364% at doubled costs over the actual sample;
2025 crypto long controls lose money while trend controls are positive. These are
inspected historical samples, not untouched confirmation. Non-identical model return
contrast intervals include zero. A 10% forecast-risk ceiling did not guarantee 10%
realized volatility; observed annualized equity volatility reaches about 11%.
Maximum hourly gross is 0.991171, with no hourly observations above one.

The weekend rule averages -4.151 bp per opportunity including proxy funding at base
costs, with a two-weekend-block interval [-21.665, +13.242] bp. Doubling costs gives
-8.388 bp. The candidate is closed; no threshold, direction or endpoint search follows.
V4's tested incremental specialist also stays closed for this cycle. Broad shared,
routed or continual learning is deferred, not disproved by this narrow result.

## Source and accounting limits

Gold, silver, WTI and Brent enter only in the complete funding suffix beginning
June 25, after the June 24 04:00 UTC missing records. Further causal model/covariance
warm-up applies. The account is not reset at entry; all 13 are eventually held.
Unknown exceptional-event completeness cannot be turned into an exact ledger claim.

Crypto has distinct verified-funding-reference runs. Both modes still use native
trade-price valuation and supplied research tick/step/margin rules. TradFi rate
records with unknown classification use an explicitly named price proxy, never an
invented exchange mark or corporate settlement reference. No shareholder dividend is
double-booked. Effective-time quantities, original event identity and same-hour records
are preserved. Verified crypto funding does not validate TradFi corporate accounting.

## Validation, provenance and reproducibility

- **218 V2 tests pass**, with network denied; Ruff lint and format checks pass.
- **24 migration and 44 pilot tests pass** (free 9, robustness 6, forward 13, Hyperliquid 16).
- Legacy remains **40 pass / one known unchanged transfer-timing failure**:
  `TestTransferTiming::test_should_transfer_respects_frequency`. It is not concealed
  or repaired by modifying frozen reference code.
- Protected source/config/result hashes and both frozen XP config hashes remain
  unchanged. Earlier-suite receipts name their exact tested file hashes; final
  integrity verifies those files still match.
- All 39 accepted historical command streams restore exactly. A separate pinned
  checkout, populated from fresh archive extraction, regenerated a full 13-instrument
  case: all 43 scientific/account fields and the 17,388-state ledger chain match;
  runtime metadata is excluded from equality. This is automated reproduction, not
  independent human replication. The full risk-score JSON and all forecast/score/exclusion
  parquet files also reproduce byte-for-byte; planning scientific fields match exactly.
  [Receipt](../../artifacts/v2/xpr-final-001/risk_planning_reproduction.json).
- [Final evidence directory](../../artifacts/v2/xpr-final-001/) contains logs, source
  restoration, integrity, publication, documentation-source and budget receipts.
  [Restore instructions](XPR_REPRODUCE.md) distinguish complete inputs, saved command
  replay and prospective logging. Never rerun a market downloader to restore evidence.

The first risk run had a fit-key adapter error; the accepted r2 uses the archived
canonical fit key. The first portfolio run lacked a later fill-time concentration
guard; all 39 combinations were rerun after the guard and cost-rounding correction.
Initial logger/planning outputs are retained with their corrections identified.
These are engineering corrections, not model tuning or suppressed losing candidates.

## Cost, storage and publication

New market acquisition is closed at **132 requests / 71,877 received bytes / $0**,
without retry or unused-quota expansion. Public documentation is separately logged.
CPU only: risk scoring 3.44 seconds, synthetic accounting about 0.34 seconds, accepted
39-case replay 182.03 seconds, weekend analysis about 155 seconds plus one repeat;
source-input replay check 9.35 seconds. All execution phases stayed below 45 minutes
and 2 GB evidence. Local compute/storage and existing app capacity are resources,
even though the external data/API charge is zero.

Full rows and complete bundles remain local and ignored by Git. The complete replay
bundle has 706 files / 351,422,388 uncompressed bytes including native dependencies,
accepted and superseded rows. Hash manifests and small reports satisfy the 1 MB/file
and 5 MB/run publication limits. Local archives are **not remote backups**. Native
data attribution/CC BY-NC-SA terms are retained; no vendor marks/index data acquired.

| Published stage | PR | Merge commit | Successful head workflow runs |
|---|---:|---|---|
| XP0 | [31](https://github.com/HowardLiYH/PopAgent/pull/31) | `09aec8012188b3b40351711d831a584dd4ebbe3c` | 46681421116 / 46681393259 |
| XP1 | [32](https://github.com/HowardLiYH/PopAgent/pull/32) | `799c117dba3f2146eb1cf09c0b4a1491a25baa05` | 46682712439 / 46682688800 |
| XP2 | [33](https://github.com/HowardLiYH/PopAgent/pull/33) | `5c99594549a4f974364791cd3e5d9540280a21d3` | 46684116127 / 46684086817 |
| XP4 | [34](https://github.com/HowardLiYH/PopAgent/pull/34) | `483192637f8635657ebb2d818f46805abc5cdb9d` | 46685547917 / 46685523439 |
| XP3 | [35](https://github.com/HowardLiYH/PopAgent/pull/35) | `d11bcaebcc79f899790138301e6deadd42c198c1` | 46689009151 / 46688986177 |
| XP5 | [36](https://github.com/HowardLiYH/PopAgent/pull/36) | `dec8588bb2a6a59acfeae7a85ae9696899299a66` | 46691389194 / 46691365227 |
| XP6 | [37](https://github.com/HowardLiYH/PopAgent/pull/37) | `57f0fcaa0c582ad2d267679c1bcca48cde89f04f` | 46692363966 / 46692339625 |
| XP7 | [38](https://github.com/HowardLiYH/PopAgent/pull/38) | Source/result commits `96690a7`, `6704068`, `c01c140`, `e3eee62`; final head/merge recorded by GitHub | Require final-head Python 3.11/3.12 checks before merge; [workflow history](https://github.com/HowardLiYH/PopAgent/actions) |

## Remaining work and stopping decision

The bounded offline path passes its engineering checks. A proper exchange-faithful
13-contract financial backtest still needs lawful settlement/mark inputs, exceptional
event classification/completeness, the four missing source rows and dated account
rules. Independent confirmation needs a separate credible coverage/power design;
the optimistic 33-block planning scenario is not approval or a promised horizon.

M8/M9 prospective validation, independent human replication, broader six-domain
intelligence, Hyperliquid-specific oracle/funding analysis and scale/recovery remain
open or deferred under their original gates. No production capacity is certified.
**Stop here and review results.** Do not activate the logger, restart schedules,
open January–March 2027 outcomes/MPP seeds, refit specialists or launch another study.
