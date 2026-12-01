# XV — actual volatility results, December 1, 2026

**Sharing is a promising exploratory lead for young native contracts; extra per-asset slopes are not established. Prefer simpler V2/V3 pooling as the research baseline and retain local HAR for mature crypto.** The frozen V4-versus-local rule passes at the primary 14-day block length, but V4 does not convincingly improve on V3, and the 28-day sensitivity crosses zero. This completes XV; no candidate, financial gate or master task is promoted.

[Data coverage](XV_DATA_COVERAGE.md) · [frozen settings](XV_WORK_PACKAGE.md) · [implementation](XV_ENGINEERING.md) · [all machine-readable tables](../../artifacts/v2/xv-model-001/tables.json).

## Primary genuine young-contract comparison

Ten native Binance contracts, six distinct listing dates, **383 identical asset-date rows on 123 dates** from April 1–August 4, 2026. Ages are [60,120) elapsed days; crypto with unverified launch dates is excluded from this claim. Calendar span 126 days gives nine 14-day blocks, not 383 independent samples. Both primary contrasts use exactly the V1/V3/V4 intersection.

| Candidate − comparator | Normalized Q: candidate / comparator | Q reduction | Mean absolute loss difference | 95% interval, 14-day blocks |
|---|---:|---:|---:|---:|
| V4 − local HAR V1 | 0.676131 / 0.872417 | **22.50%** | −0.196286 | [−0.454687, −0.008811] |
| V4 − pooled intercept V3 | 0.676131 / 0.679249 | **0.46%** | −0.003118 | [−0.008389, +0.000976] |

Lower loss is better. Percentages use normalized Q on the same positive-target rows, never raw log loss; all 383 primary targets are positive. Absolute loss includes zero outcomes when present. Intervals are pointwise exploratory circular date-block bootstrap, 2,000 draws, seed 20261201, all assets on each date kept together.

V4−V1's 7-day interval is [−0.400577, −0.027010]; its 28-day interval is [−0.485903, +0.001292]. V4−V3 intervals cross zero at all three lengths. Seven of ten instruments have favorable V4−V1 mean differences; NVDA, SPY and TSM do not. Asset-macro difference is −0.188457; all leave-one-instrument-out point differences remain negative, but removing TSLA reduces the date-equal effect to −0.090633. These are descriptive sensitivities, not independent confirmations. [Full primary results and masks](../../artifacts/v2/xv-model-001/primary.json).

The predeclared local-HAR criterion is `PROMISING_EXPLORATORY_LEAD`; the separate specialization check is **false**. V3 captures almost all the gain (22.14% versus V1 on these rows), so this result supports investigating statistical sharing, not a dynamic MoE or expensive specialist architecture.

## Fixed model ladder on identical rows

Normalized QLIKE below is date-equal and uses the **same complete nine-model subset within each column**. Coverage outside this intersection is also published; these narrower tables do not discard other forecasts. Core includes BTC/gold/silver/NVDA/SPY; extension is QQQ/BZ/AAPL/CL/TSM/TSLA. ETH/SOL also act as eligible donors in cross fits. The pooled models use the frozen whole eligible panel, not separately refitted cohort models.

| Model | Legacy crypto | Five-contract core | Six-contract extension | Genuine age 60–120 |
|---|---:|---:|---:|---:|
| V0 last RV | 0.748428 | 2.773015 | 2.894827 | 5.059342 |
| V0 EWMA(.94) | 0.466204 | 0.593317 | 0.705830 | 0.761998 |
| V1 local HAR | 0.393954 | 0.552652 | 0.924181 | 0.872417 |
| V2 shared | 0.397461 | 0.517088 | 0.665990 | 0.681271 |
| V3 asset intercepts | 0.395364 | 0.515122 | 0.665500 | 0.679249 |
| V4 asset slopes | 0.394695 | 0.514361 | 0.665355 | 0.676131 |
| V5 class deviations | 0.397499 | 0.518711 | 0.663693 | 0.680850 |
| V6 cross context | 0.395289 | 0.516966 | 0.659892 | 0.677769 |
| V6 added own lags | 0.399812 | 0.502191 | 0.641679 | 0.662042 |
| Matched asset-date rows | 4560 | 1008 | 829 | 383 |

[Exact common-table counts/losses](../../artifacts/v2/xv-model-001/common_model_table.json). Marginal coverage is different: legacy V0 has 4,647 scored rows versus 4,560 for HAR; core V0/V1/pooled have 1,322/1,008/1,206; extension 1,320/829/1,146. Do not compare unpaired marginal means as if they used the same sample.

Legacy BTC/ETH/SOL score January 2022–March 2026. Local HAR improves matched EWMA Q by **15.50%** (absolute difference −0.072250; 14-day CI [−0.116877, −0.035253]); V4 is 0.19% worse than local, with CI crossing zero. This broadly aligns with the reviewer's mature-asset conclusion, but **does not reproduce Claude's seven-asset 0.418/0.503 scores or 10,534 asset-days**. The exact script/manifest and four other cached assets were unavailable. Our clean-room three-asset sample, 1/7/30-day features, one-hour lag, ridge/smearing and strict timing are explicitly specified.

Under real age 60, V1 is N/A; pooled models have 298 eligible rows. V3 versus EWMA has an 8.03% point Q reduction but an inconclusive absolute CI [−0.178791, +0.043811]. On all eligible real 60–120 rows (599), V3 versus EWMA is also inconclusive. The narrower primary HAR-eligible subset should not be generalized to every young day.

The secondary V6 comparison does not support a universal benefit from cross context: it helps relative to added own lags in legacy crypto, while the own-lag control is better in core and extension. These fixed diagnostics do not replace V4 as the declared candidate or authorize a search for a new winner.

## Artificial history limits are a separate diagnostic

Caps apply to the target asset in **every** model, fit-only transform, smearing correction, warm-up window and donor context; donors keep their legitimate past. Each cap has 4,560 common scored asset-date rows when V1 exists. These are older cryptocurrencies, not genuinely new listings.

| Raw history cap | Local V1 Q | Simpler V3 Q | V4 Q | V4 vs local Q reduction | Interpretation |
|---|---:|---:|---:|---:|---|
| 60 days | N/A | 0.397682 | 0.402057 | N/A | Fewer than 30 mature HAR rows after warm-up; V3 beats EWMA, V4 is worse than V3 |
| 120 days | 0.466614 | 0.398235 | 0.406228 | 12.94% | Sharing helps; V3 beats V4 |
| 240 days | 0.393154 | 0.395626 | 0.396233 | −0.78% | No supported V4 advantage |
| 480 days | 0.391554 | 0.395475 | 0.395362 | −0.97% | No V4 advantage |

Actual local minimum training counts are 57/177/417 for the 120/240/480 caps, rather than the raw day counts. All per-asset/date/cap fits, exact training hashes, attempted fits and capacities are retained. [Fit budgets](../../artifacts/v2/xv-model-001/fit_budgets.json). No trials, unavailable cells or unfavorable comparisons were removed.

## Data, limitations and resources

**229,739 hourly bars / 13 native IDs / 322 source objects**, with complete source/receipt hashes. New acquisition: **152 requests, 2,433,934 received bytes, $0**; 246 source ZIPs were reused. No hourly gaps; three crypto zero-activity bars excluded from affected windows. Gold's first archive precedes its public listing date, so 120 ambiguous/prelisting bars are retained raw but ineligible. 6 partial intrahour launch bars are flagged; no price is padded. Current archives can be revised, and +5-minute historical availability is hypothetical, not an observed historical receipt. Native jumps remain; corporate/roll/reference causes and cash-market freshness are not inferred.

All contracts are on one venue and selected from a bounded current-source catalog: availability/survivorship bias, one 2026 launch wave, correlated market exposure, only six launch dates, and loss sensitivity to shocks constrain generalization. Hourly trade-price variance is a noisy risk proxy, not mark variance, a direction signal or PnL. Financial settlement/event/mark blockers remain. No HIP-3 series was acquired because verified native launch/source-use eligibility was not established within this fixed frame; the rolling 5,000-candle limit is not proof of listing age. [Full exclusions and rights](XV_DATA_COVERAGE.md).

There are **26,530 asset-date-scenario records, 227,651 forecast values (227,519 eligible scores), and 4,730 fits** across 14 runs. Model fit/runtime: 184.99 elapsed seconds, 180.86 CPU seconds; statistical aggregation: 23.42 elapsed, 23.20 CPU seconds. Total main compute **204.06 CPU seconds**; peak model RSS **664.58 MB**. Single-thread local CPU, no GPU/cloud/API model spend. Both acquisition batches took 97.66 download seconds combined. Each execution phase remained below its 45-minute and 2 GB evidence limits.

No forecast-bound or smearing-residual clipping occurred. Current V2 has 179 passing offline tests, including 17 XV cases; direct price-ratio arithmetic also agrees for 13 actual instruments. All 1,327 protected pre-XV files remain unchanged. The pre-existing legacy transfer-timing test failure remains disclosed; no old efficacy study was rerun. A pandas future-dtype warning and sandbox CPU-cache introspection warnings did not affect completion. One restored-analysis command initially lacked its destination directory; it was created and the unchanged analysis completed. All 32 aggregate result JSONs then matched **byte for byte** after restoring the canonical evidence. This is same-agent reproducibility, not independent replication.

[Run/source hashes](../../artifacts/v2/xv-model-001/run.json), [final validation](../../artifacts/v2/xv-model-001/final_validation.json), [model/raw archive](../../artifacts/v2/xv-model-001/archive.json), [complete losses/masks archive](../../artifacts/v2/xv-model-001/analysis_archive.json). All large bundles remain local. The model archive restores every canonical fit and regenerates all 4,730 cache files exactly. Published aggregates contain no account/wallet/credential data and are noncommercial derived native-price research under the [data notice](../../artifacts/v2/xv-data-001/DATA_LICENSE.md). Restore instructions are in [XV engineering](XV_ENGINEERING.md). Hash manifests alone do not guarantee independent remote access to local bundles.

## Brief primary-literature map

[Corsi (2009)](https://doi.org/10.1093/jjfinec/nbp001) supports HAR as the persistence baseline. [Patton (2011)](https://scholars.duke.edu/publication/792433) motivates robust variance-loss comparisons under proxy assumptions; it does not certify this hourly proxy. [Risk Everywhere (2018)](https://academic.oup.com/rfs/article/31/7/2729/5001472) and [Montero-Manso/Hyndman (2021)](https://www.sciencedirect.com/science/article/pii/S0169207021000558) establish relevant panel/global forecasting prior art.

[Ye and Borde, arXiv:2608.12251v1, August 12, 2026](https://arxiv.org/html/2608.12251v1) was checked in full: frozen-base residual experts, soft routing and a five-day annualized equity-volatility target, unlike this next-day perp variance study. Its surviving-stock panel and different target limit transfer of conclusions. Its results were not reproduced. Shared corrections alone are not a novelty claim.

[DeepSeekMoE](https://aclanthology.org/2024.acl-long.70/) and [Shazeer et al.](https://arxiv.org/abs/1701.06538) concern specialization/conditional computation; XV is ridge pooling, not sparse MoE. [Continual-learning theory](https://arxiv.org/abs/2406.16437) and [Mixing Past Posteriors](https://www.jmlr.org/papers/v3/bousquet02b.html) do not automatically transfer guarantees to these markets. [Boyd et al.](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html) and [Qlib](https://arxiv.org/abs/2009.11189) remain later decision/engineering references, not work executed here.

## Disposition and next decision

Retain local HAR and simple pooling as low-cost risk baselines. **Defer the extra-specialist mechanism for this cycle** because V4's increment over V3 is inconclusive; do not promote V5, V6 or MoE from these secondary results. No paid acquisition is justified by this pilot alone.

A [compact future confirmation draft](XV_CONFIRMATION_DRAFT.md) is design-only. A deliberately small 3%-improvement planning alternative is not feasible under its two-year budget using this very noisy nine-block development variance. That rough calculation is not a claim that a fixed number of years is universally required. A useful independent design remains unresolved; no untouched outcomes are collected or opened. The January–March 2027 reservation and MPP primary seeds remain locked. Schedules remain cancelled, separately authorized collectors unchanged, canonical checklist **66/126**. XV is complete and stops here.
