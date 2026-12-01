# XP1 matched native risk results

Exploratory only. Accepted run `xpr-risk-001-r2`; no model refit or new data.

| Sample / fixed long basket | Paired dates | EWMA Q | Local HAR Q | R2 Q | R2−HAR 14-day CI |
|---|---:|---:|---:|---:|---|
| cross/equal_long/all13 | 123 | 0.456574 | 0.401833 | 0.401046 | [-0.0059425956749767665, 0.004129727862239281] |
| cross/equal_long/core5 | 123 | 0.594352 | 0.540742 | 0.539518 | [-0.0035349501016240254, 0.0004868620227988158] |
| cross/equal_long/crypto3 | 208 | 0.416353 | 0.357993 | 0.357993 | [0.0, 0.0] |
| crypto2025/equal_long/crypto3 | 365 | 0.374493 | 0.312371 | 0.312371 | [0.0, 0.0] |

All entries above use the identical triple-common mask. Natural availability differs:
all13/core5 covariance supports 177 dates, but all-policy matched forecasts support
123. Crypto supports 208 cross dates and all365 dates in2025. R2 equals local HAR
for legacy crypto by the frozen history-based rule. No implication of exact listing age.

Individual cross-asset triple-common forecasts: 2,138 rows /208 dates; date-equal
normalized Q is EWMA0.594462, HAR0.608821, R2 0.553386. Risk diversification changes
the scoring target: individual and basket rankings need not match. Under60 days,
R2/EWMA have210 paired rows over41 dates (Q0.607163/0.650843); local HAR has no
eligible rows. There are too few14-day blocks for the prespecified interval. This is
an availability and exploratory skill distinction, not confirmation.

Both signed and long baskets, each asset/age group, all three pair comparisons,
pair/triple masks,7/14/28-day intervals, calibration,1/2/4x exceedances and annualized
forecast/realized native variance proxies are retained in [all scores](../../artifacts/v2/xpr-risk-001-r2/risk_scores.json).
[Common-mask calibration](../../artifacts/v2/xpr-risk-001-r2/common_calibration.json)
uses identical observations within each cell. Annualized sqrt(365*mean daily variance)
is a coarse trade-price risk summary, not measured executed-equity volatility.

Rows are date-equal in comparisons; bootstrap resamples calendar dates jointly.
Fixed baskets require25 endpoints and strictly mature30–60-day synchronous covariance;
62 basket/date failures (warm-up) remain in local exclusions. No zero-return imputation.
Listing identities and uncertainty remain from XV;13 IDs represent only six new listing
dates plus legacy crypto, not13 independent experiments. No multiplicity-adjusted
promotion is attempted. Short-window intervals do not establish independent replication.

## Engineering and reproducibility

XP0 merged [#31](https://github.com/HowardLiYH/PopAgent/pull/31), main09aec801,
CI46681421116/46681393259 passed. Risk code commit456674afa8a8e15eddd0d3319db9f8a5fee7c9f3.
The first execution (`xpr-risk-001`) incorrectly keyed fit records by model identity
instead of the archived source+fit cache identity and abstained all HAR forecasts.
It is invalid for comparisons, retained with receipts and full rows. The identity
regression test now exercises the actual cache-key formula, age switches and strict ties.
No forecast values, sample or settings changed for the corrected run.

Tests include1/3/5/13 covariance dimensions/PSD, strict maturity ties, future mutation,
missing/zero-activity/launch windows, provenance and abstention contracts. Full V2
suite is rerun for publication. Source accounting: $0,0 new market requests,0 fits;
accepted scoring took3.44 seconds. Local canonical rows contain11,397 forecast
contracts and5,653 scoring rows; source hash and every file hash in receipt.json.

Complete local bundle and restore receipt are in archive.json; it is not a remote
backup. Native Binance data attribution/CC BY-NC-SA4.0 remains applicable. Model
source and freeze are included; reproduce with `PYTHONPATH=. python tools/v2/run_xpr_risk.py`
using exclusive output/artifact destinations and the canonical XV archive restored.

Decision: retain simple pooled/local references, proceed with engineering and
explicit proxy accounting. No age-switch, directional or financial promotion.
