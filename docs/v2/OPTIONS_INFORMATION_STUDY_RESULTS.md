# Focused options-information study — December 2, 2026

**Stopped before acquisition: the authenticated WRDS surface catalog does not cover the frozen 2026 study. No new empirical comparison was run.** The working MR architecture and its completed experiments remain unchanged. Canonical acceptance remains **78/126**, with **48 dependencies outstanding**; schedules, prospective logging and live/test trading remain disabled.

The owner adopted one A/B/C experiment, not another architecture search. Starting main was `0f776bbb71efe6955efb139f49efebf6f267f6b7`, with [successful baseline CI](https://github.com/HowardLiYH/PopAgent/actions/runs/46810964511). The [frozen protocol](../../configs/v2/options_information_frozen.json), [resource envelope](../../configs/v2/options_information_envelope.json), [input hashes](../../artifacts/v2/options-information-001/inputs.json) and [1,932 protected-file hashes](../../artifacts/v2/options-information-001/protected.json) preserve that starting point. The adopted prompt's hash is recorded in the protocol; its full copy stays local.

## What actually completed

- [x] Reconcile main/CI, cached native inputs, unchanged MR settings and resource limits.
- [x] Verify five-input correction parameter counts: A 49, B 49, C 48. The shared V3 fit lineage would be identical across arms; these counts exclude its shared parameters.
- [x] Inspect authenticated WRDS metadata after the owner completed sign-in and terms acceptance.
- [x] Record the precise coverage/access constraints and bounded export specification.
- [ ] Acquire and validate the two-date schema sample — blocked by missing 2026 coverage.
- [ ] Acquire the fixed extract and validate identifiers, units, release/version history and joins.
- [ ] Implement/test the real-data adapter, run matched fits and both lag conditions.
- [ ] Archive/restore/reproduce actual forecasts and statistical results.

These are scoped study steps, not additional canonical task acceptances.

## Observed source constraint

The authenticated [IvyDB US catalog](https://wrds-www.wharton.upenn.edu/data-dictionary/optionm_all/) lists ordinary surface tables through `vsurfd2025`, with no `vsurfd2026`. Its [latest table dictionary](https://wrds-www.wharton.upenn.edu/data-dictionary/optionm_all/vsurfd2025/) reports **2025-01-02 through 2025-08-29**. The supported [surface query form](https://wrds-www.wharton.upenn.edu/pages/get-data/optionmetrics/ivy-db-us/options/volatility-surface/) independently defaults its end date to **2025-08-29**. The product's June 2026 update timestamp is not an observation date. These are metadata observations, not the result of an exhaustive database query or proof that every institutional delivery lacks newer data.

The fixed extract needs **2026-01-01 through 2026-10-31**. Cached native contracts launch during March/April 2026, so the advertised surface history does not overlap them. Earlier-year options, a cash-price target, a new vendor or relaxed seven-day age limit would change the adopted experiment and were not substituted.

[WRDS terms](https://wrds-www.wharton.upenn.edu/users/tou/) restrict automated website query downloads. No query, data preview or export was submitted. [WRDS's AI policy](https://wrds-www.wharton.upenn.edu/pages/about/ai-policy-on-chatgpt-and-other-generative-ai-tools/) also prohibits loading retrieved data into generative AI tools; OptionMetrics is not among the listed exceptions. Institutional research/export permission is not permission to send raw rows into Codex. Any future lawful local numerical processing must keep rows outside model context, GitHub and other unauthorized destinations, consistent with the [download policy](https://wrds-www.wharton.upenn.edu/pages/about/data-download-and-analysis-policy/). No raw rows were acquired or exposed here.

See the [conditional export specification](OPTIONS_INFORMATION_EXPORT_REQUEST.md) and [source receipt](../../artifacts/v2/options-information-001/source_review.json). Delta scaling, decimal-IV conversion, identifier history, current surface methodology, correction vintages and actual release bounds remain **unverified**, not silently assumed resolved by login.

## Data and results

| Cached native input through October 31 | Daily origins | HAR-valid rows | Target-valid rows |
|---|---:|---:|---:|
| SPYUSDT | 209 | 179 | 208 |
| QQQUSDT | 209 | 179 | 208 |
| NVDAUSDT | 220 | 190 | 219 |

These are separate cached-input diagnostics, not their intersection and not options-supported correction-training or evaluation counts. Actual options receipt: **0 rows / 0 bytes / 0 export batches**. Constructed common sample: **none**; executed paired asset-dates: **0**. Minimum 120 mature OOF rows was not relaxed or tested against invented options data.

| Arm | Fixed information/model | New fits | Score |
|---|---|---:|---|
| A | Shared V3 + B4; HAR + own log-RV lags 2/3 | 0 | NA — not run |
| B | Shared V3 + B4; HAR + two options features | 0 | NA — not run |
| C | Shared V3 + MR-S; identical inputs to B | 0 | NA — not run |

Primary B−A and secondary C−B loss differences, normalized-Q reductions, bootstrap intervals, per-asset/seed diagnostics and extra-session-lag sensitivity are all **NA — not run**. This is neither a negative options result nor evidence for or against MoE. The previous MR result remains the prior experiment, not a substitute score.

The frozen decision remains a 3% exploratory normalized-Q improvement plus a supported 14-calendar-day paired absolute-loss interval below zero; 7/28-day and extra-session-lag results are diagnostics. A favorable C−B cannot rescue B−A. No model is promoted.

## Validation, resources and next action

No runtime, model, source lock, collector setting or prior experiment was edited. The [validation receipt](../../artifacts/v2/options-information-001/validation.json) records preservation, config/input hashes, actual checks and retained-byte accounting. No new model forecast archive exists because there were no fits; do not mistake metadata receipts for an experimental archive. Existing MR code and its [completed restore evidence](MR_FINAL_CHECKPOINT.md) remain available.

External spend and new market-data traffic are **$0 and 0 bytes**. The original 6 GB reserve and 150 MB complete-evidence cap apply; no former 3 GB exception is inherited. A future online-learning study still needs the recorded actual-receipt cutoff correction in mature feedback; this package enables no continual updates.

**Next concrete dependency:** an authorized institutional delivery containing the specified 2026 surfaces, together with applicable local-processing/output rights and release/version metadata. The export request is ready for that delivery; do not run a known nonoverlapping 2025 download. Stop this bounded experiment here. Do not open a new provider, universe, feature search or reserved sample automatically.
