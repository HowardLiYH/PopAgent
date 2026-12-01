# C3 flow-risk information and source feasibility

**Flow candidate closed for this cycle: effect inconclusive, no promotion.** Small risk-loss improvements do not survive uncertainty against price and extra-own-history controls. C5 learning expansion therefore has no established complementary information from C1/C3. Prior mean-return, hierarchy, memory, pooling-increment and portfolio decisions stay unchanged.

## Frozen free-data comparison

Protocol `configs/v2/full_flow_frozen.json` committed at600a24f before scoring; implementation2cc327f.48 pinned BTC/ETH native USD-M hourly archives from2024–2025 contain35,088 bars. The absolute signed24-hour taker-buy/base-volume imbalance is a distinct next-day variance hypothesis; it is neither event-level OFI nor a repeated mean-return experiment.24 complete active bars ending one hour before origin are required; missing/zero-activity makes the feature unavailable. Five-minute modeled publication and actual archive receipts remain separate.

2024 supplies past training; evaluation is all365 dates in2025,730 asset-dates,2,920 forecasts per model scope,5,840 total.7,656 daily fits include training-period predictions retained locally; same masks, strict maturity, trailing365-day training cap, min60 common dates, unchanged XV ridge/smearing. No new market calls in the study. CPU runtime25.41seconds.

| Model | Price | + own lag | + static zero | + flow |
|---|---:|---:|---:|---:|
| local | 0.372964 | 0.372760 | 0.372964 | 0.365962 |
| pooled | 0.373470 | 0.372616 | 0.373470 | 0.366798 |

Lower normalized QLIKE is better. Date-equal loss differences:

| Flow minus control | Difference | 95%14-day block interval |
|---|---:|---:|
| local minus price | -0.007002 | [-0.032943, +0.012542] |
| local minus own_lag | -0.006799 | [-0.029170, +0.011747] |
| pooled minus price | -0.006672 | [-0.030629, +0.011794] |
| pooled minus own_lag | -0.005818 | [-0.025665, +0.011375] |

26 full14-day blocks;7/28-day sensitivity and per-asset results retained. Two correlated assets do not double independent support. Independent scalar loss calculations match; static no-information control matches price forecasts to3.94e-16. All fit/feature clocks are causal under declared modeled availability. No feature/window/source/model tuning, new portfolio study, or learning expansion follows this inconclusive result.

## Actual microstructure/positioning sample

The separately frozen January2,2025 BTC/ETH sample used12 requests including4 catalogs and8 ZIP/checksum objects:989,494bytes. Both band-depth files contain28,800 rows at2,880 timestamps, and each OI/positioning metrics file has288 rows. Raw samples, normalized files, all receipts, hashes and checksums stay local. Actual spacing, ordering, duplicates, missingness and field names are in `microstructure_sample.json`. Metrics source order is not necessarily chronological; source order is never treated as availability.

[Venue collaborator clarification](https://github.com/binance/binance-public-data/issues/447) supports depth amounts in coin terms and bands around the midpoint. It leaves timezone/event-versus-publication, cumulative-versus-incremental and exact currency/version conventions unresolved. These are aggregated bands, not price-level quotes; no actual spread, microprice or OFI is inferred. OI native amount/value and trader ratios are retained descriptively with unverified conversion/reference conventions; trader ratios do not identify institutions. One day does not establish predictive coverage. Typed level-book spread/microprice arithmetic has synthetic unit tests, clearly separate from these real band files.

The [official native kline schema](https://github.com/binance/binance-public-data/blob/master/README.md) explicitly distinguishes base volume and taker-buy base volume for USD-M. The flow experiment uses those fields, not ambiguous band data or current OI. [Vision terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md) apply CC BY-NC-SA4.0 to noncommercial derived research. Native crypto data do not grant TradFi vendor-mark rights.

## Liquidation and cross-market decisions

[Hydromancer’s card](https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir) still identifies a dated CC BY4.0 copy, sparse snapshots and next-day archive release around10:00–12:00UTC; it lacks original per-object availability of regenerated snapshots. [Earlier pinned audit](RESERVOIR_ACQUISITION_PLAN.md) records the October15 account-mode regeneration; the direct guide was inaccessible on this recheck. No new account rows or outcome files were loaded. [Official HL archives](https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data) require requester-paid transfer and allow missing/delayed uploads. No S3 operation, account credential, provider contact or payment was made. Snapshot time is not historical accessibility. Compatible continuous marks/OI and event labels remain missing; no Hawkes, map-calibration predictive test or gamma/liquidation interaction is run. Existing aggregate arithmetic and synthetic cross-margin tests remain engineering evidence only.

Smallest unresolved provider question (not sent): what exact block/capture time and original publication/version receipt applies to each free position snapshot, including regeneration, and what compatible continuous mark/OI source is licensed for this purpose? The answer is needed before causal forecast use.

[FINRA’s published transparency specification](https://www.finra.org/sites/default/files/OTC-Transparency-Data-File-Download-API-v04.pdf) describes delayed aggregate publication and separate initial/last-reported dates; ATS/non-ATS totals are not contemporaneous institutional order flow. Broad US options/OPRA and off-exchange studies remain deferred pending exact fields, publication clocks, entitlements and research redistribution permission. [C1 source audit](OPTIONS_INTELLIGENCE_RESULTS.md) separates Cboe index history from commercial chains; the requested DataShop quote-interval page timed out. No US account, payload, ETF/CME substitution or extra cross-market efficacy test was added. D71–75 stay partial/deferred where inputs are unavailable.

## Reproduction and budget

**235 V2 tests pass**; all six full output files and score tables reproduced exactly; source snapshots and all attempted models are retained, no losses removed. Free-market acquisition totals188 requests,75,189,197bytes,$0. Documentation reads are separately listed in this report; the web reader does not expose exact transferred bytes. Market budgets were not reused after a failed study. Source code, configs, local complete fits/predictions/raw data and an archive manifest with fresh restore are retained under `artifacts/v2/full-flow-001/`; derived summaries retain the source license.

Restore `.evidence/archives/full-c3-001.tar.gz` with `tools/v2/evidence_archive.py verify --manifest artifacts/v2/full-flow-001/archive.json --archive .evidence/archives/full-c3-001.tar.gz --extract-to .evidence/restores/owner-c3-fresh`, then run from that directory inside a Git checkout:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/run_full_flow.py --output .evidence/owner-flow --artifact artifacts/v2/owner-flow
```

This is local reproducibility, not remotely backed-up raw data or independent external replication. C2 merged [PR41](https://github.com/HowardLiYH/PopAgent/pull/41) at060ed306; CI46709431777/46709380580 passed. Canonical task validation is reconciled against full acceptance at C6/C7.
