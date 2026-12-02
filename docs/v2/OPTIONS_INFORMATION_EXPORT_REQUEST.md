# Conditional institutional export request

**Do not submit against the currently advertised 2025-only surface history.** This is the exact desired extract, not a claim that its 2026 source relation has been found. The authenticated catalog exposes `optionm_all.vsurfd2025` with coverage ending August 29, 2025. A `vsurfd2026` relation has **not** been verified and must not be invented in runnable SQL.

The required delivery is OptionMetrics IvyDB US standardized end-of-day volatility surfaces for the cash references **SPY, QQQ and NVDA**, as-of **January 1–October 31, 2026**, for comparison with cached native Binance SPYUSDT/QQQUSDT/NVDAUSDT targets. No cash-security returns replace the native target.

## First resolve the unavailable year

The owner/institution must identify an already entitled 2026 delivery and its actual table/version. No provider contact or subscription was initiated. Confirm its permitted local research processing and aggregate publication conditions. Do not paste or upload source rows into this chat: WRDS's [AI policy](https://wrds-www.wharton.upenn.edu/pages/about/ai-policy-on-chatgpt-and-other-generative-ai-tools/) does not list an OptionMetrics exception. Research/model-sharing permission alone does not establish an exception. Automated website queries are excluded under the [terms](https://wrds-www.wharton.upenn.edu/users/tou/); use an owner-run permitted export or a separately available authorized supported connection, with no new credentials shared here.

## Two bounded batches, only after coverage is resolved

1. **Schema sample:** January 2 and January 5, 2026, chosen before outcomes. Three references, four points each, at most **24 surface rows** (missing rows remain missing). Include the source dictionary/unit/version information and effective identifier mapping needed to interpret these rows. Do not replace the fixed dates with dates selected for favorable outcomes.
2. **Full extract:** the same symbols, fields and points over January 1–October 31, 2026, only after sample eligibility passes. Upper bound **3,648 surface rows** before restricting to actual exchange sessions; not an instruction to fill absent days. At most two export batches total and 50 MB received including associated extract metadata. No entire chain histories.

The verified latest-table dictionary provides these physical fields:

| Field | Required use |
|---|---|
| `secid` | Stable underlying identity, reconciled to dated reference mapping |
| `date` | As-of exchange session date |
| `days` | Exactly 30 calendar days |
| `cp_flag` | Call or put side; documented C/P values |
| `delta` | Provider representation of the declared delta point |
| `impl_volatility` | IV; exact stored scaling and annualization must be documented |
| `dispersion` | Provider surface accuracy diagnostic, retained without outcome-based filtering |

Required economic points: 50-delta call, 50-absolute-delta put, 25-delta call and 25-absolute-delta put. The catalog labels `delta` but does not resolve stored scaling/signs. **Do not yet substitute literal `25` for `0.25` or assume put signs.** Verify the current delivery's representation before specifying its physical predicate. Do not silently substitute BRFitted, standardized option prices, another tenor or interpolation. Retain absent points as unavailable.

Include effective-dated ticker/name/class/reference mapping for the three IDs, including the record in force at the beginning of the window and changes through its end. The catalog lists `optionm_all.secnmd`; its exact mapping fields and 2026 records remain to be verified. A current ticker label alone is insufficient. Obtain methodology/version metadata covering delta conventions, IV units, corporate actions, missingness, publication and correction/revision policy. No full security master or unrelated identifiers are needed.

Expected format: UTF-8 CSV with headers, ISO dates, explicit missing values and no manual interpolation. Keep source files immutable in a private local directory (owner-only access), with export/query receipt time, exact source/version/filters, row count, byte count and SHA-256. Return a local path through an appropriate permitted workflow, not raw values in chat or a public repository. Future local numerical code must avoid printing source rows, reconstructive extracts or weights to model context.

## Fixed processing once eligible

Convert IV to decimal using verified units. Form `log(max(((IV_C50 + IV_P50)/2)^2, 1e-12))` and `IV_P25 - IV_C25`. No invented zero for missing data. Use the next actual US session close plus five minutes as explicitly modeled retrospective availability, or a later documented release bound; require availability strictly before the UTC prediction origin. Preserve actual export receipt separately. Seven-calendar-day maximum age and one additional full-session lag diagnostic stay fixed.

The [frozen protocol](../../configs/v2/options_information_frozen.json) controls the matched A/B/C masks, chronology, fit settings and decision. Known revision or source-rights violations remain blocking; a lag assumption cannot repair them.
