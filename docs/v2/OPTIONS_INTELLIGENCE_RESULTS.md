# C1: actual options data and frozen O1 result

**O1 candidate closed for this cycle; no promotion.** This is a retrospective risk
information experiment, not option execution, directional alpha or a rejection of
options research. Protocol `configs/v2/full_o1_frozen.json` was committed at
`0234f6e` before scoring. Accepted run `full-o1-001`, implementation `1525f65`;
ledger-isolated exact reproduction `full-o1-repeat-001` at `c969975` changes no settings.

## Actual sources and permission

176 successful public requests, **74,199,703 received bytes, $0**. No retry/redirect,
credentials or paid source. The remaining four options requests are not a quota.
Exact endpoints/windows and sizes were committed in `full_options_*` manifests;
immutable request snapshot is inside the local evidence archive. Catalogs are
complete, untruncated public bucket listings; ZIP sizes/ETag MD5 and local SHA256
were checked, plus venue SHA256 checksums for both chain samples and first/last index.

- **BVOL index:** 160 BTC files July8–December14,2025; 13,751,226 observations;
  159 eligible daily snapshots. Last source day lacks the required latest hour.
  This is a shared BTC options-derived risk factor for BTC/ETH, not ETH IV or a chain.
  [Binance BVOL methodology](https://www.binance.com/en/support/faq/detail/f57e2594db3245d59cb538effe432d0d)
  describes a 30-day index. The historical exact methodology version is unverified;
  we use log index points, without assuming an annualization or percentage-to-decimal conversion.
- **Actual chains:** BTC/ETH October23,2023 hourly samples, 11,738 rows, 492 contracts,
  24 hours each, seven expiry dates; these are not contemporaneous 2025 O1 inputs.
  BTC/ETH have 146/96 missing OI cells and 114/110 crossed quotes. Every source strike
  field embeds expiry (`231027-33000` form); parsed native-ID strike is separately
  flagged. Contract volume and `volume_usdt` duplicate in many nonzero rows; no
  invented USD flow. Historical multiplier, Greek basis, exact expiry time, OI as-of
  and original publication remain unverified. **GEX and O2 are blocked.**
- [Vision terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md)
  permit noncommercial research under CC BY-NC-SA4.0. Source payloads remain local;
  small derived summaries carry attribution/license. This does not grant rights to
  underlying third-party vendor marks, commercial use or live execution.
- [Deribit membership terms,2.10](https://support.deribit.com/hc/en-us/articles/25944532191645-Deribit-Exchange-Membership-Terms-Deribit-FZE)
  leave public research publication permission unresolved: no market payload requested.
  The [historical account guide](https://docs.deribit.com/articles/accessing-historical-trades-orders)
  concerns private account history, not proof of a free public historical chain.
  [November10 delayed disclosure](https://support.deribit.com/hc/en-us/articles/40275495462301-10-November-2026)
  requires separate publication/OI clocks; execution timestamps alone are insufficient.
- [Cboe index history](https://www.cboe.com/tradable-products/vix/vix-historical-data/)
  and [DataShop FAQ](https://datashop.cboe.com/faqs) establish distinct index and options
  products, not free research rights to full OPRA chains. No account or payload acquired;
  precise redistribution rights remain unresolved. No source switch follows O1's failure.

## Frozen comparison and results

Next-day native trade-price realized variance, same available dates/training rows,
local HAR and pooled intercept models, each price-only / added index / added own lag.
All scaling/fits use strictly matured training labels. Snapshot is the last event
strictly before decision minus one hour, at most60seconds old; five-minute assumed
publication is explicit. Actual2026 archive receipts are separate from modeled2025
availability. There are **98 evaluation dates** September8–December14,2025,
196 asset-dates per model, 882 fits and 1,176 predictions. Dates, not two assets, are
resampled jointly. These are new matched fits, not the archived XV score sample.

Lower positive normalized QLIKE is better:

| Model | Price | + own lag | + BTC index |
|---|---:|---:|---:|
| Local HAR | 0.408002 | 0.414188 | 0.437298 |
| Pooled intercepts | 0.374157 | 0.379969 | 0.391606 |

| Index minus control | Mean loss difference | 95% 14-day block interval |
|---|---:|---:|
| Local minus price | +0.029296 | [-0.063110, +0.187930] |
| Local minus own lag | +0.023110 | [-0.071414, +0.180396] |
| Pooled minus price | +0.017450 | [-0.017903, +0.067810] |
| Pooled minus own lag | +0.011638 | [-0.033722, +0.063441] |

Seven full14-day blocks give limited precision; the28-day sensitivity has only three
blocks and reports no interval. Seven-day sensitivity and all asset results are retained
in `results.json`. No primary comparison demonstrates incremental value. Calibration
improvements cannot replace the frozen loss endpoint. No tuning, enlarged sample,
follow-on learning expansion, portfolio trial or promotion is justified by this result.

## Implemented, verified and still missing

Typed clocks separate event/publication/receipt/processing/modeled availability and
revision. Contracts distinguish missing/zero OI, percent/decimal/index units, namespaces,
expiry and premium currencies. Features implement IV tenor interpolation in total
variance, skew/risk reversal, comparable put/call ratio, concentration, unsigned Greek
exposures and explicit signed inventory scenarios. Linear gamma exposure is
`OI × multiplier × gamma × spot² × 0.01`; already-underlying OI skips the multiplier.
Inverse/unknown Greek conventions fail closed; scenario sign never asserts dealer inventory.

Independent finite-difference Black–Scholes gamma, 100/150 multipliers, put/call signs,
expiry, crossed quotes, stale/delayed OI, revision conflicts, DST/holiday and future-data
mutation fixtures pass. Scalar QLIKE independently reconciles to floating precision;
all fit maturities and feature availability precede origin. Six full outputs and score
tables reproduced byte-for-byte. **231 V2 tests pass (13 new including acquisition).**
Accepted scoring took18.28seconds, CPU only; repeated run is reproduction, not another
search. Exact elapsed repeat/archive restore receipts are preserved.

D67 remains partial pending historical metadata and eligible chain/OI history. D68 has
scoped feature arithmetic, but actual full-source validation is blocked. D69 has a closed
O1 volatility candidate; broader directional/tail/combined baselines remain unvalidated.
D70 still lacks independently eligible liquidation/liquidity. No canonical box is checked
solely from these fixtures. All previous study files and schedules remain unchanged.

## Reproduce without network

Use the locked requirements and CPU/thread settings from the repository. Complete local
bundle: `.evidence/archives/full-c1-001.tar.gz`; public hash/file inventory:
`artifacts/v2/full-o1-001/archive.json`. A fresh restore was verified. It is local evidence,
not a remote backup or external replication. Raw/normalized source records are not in Git.

```sh
python tools/v2/evidence_archive.py verify --archive .evidence/archives/full-c1-001.tar.gz --manifest artifacts/v2/full-o1-001/archive.json --extract-to .evidence/restores/owner-c1-fresh
cd .evidence/restores/owner-c1-fresh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/run_full_options.py --output .evidence/owner-o1-reproduction --artifact artifacts/v2/owner-o1-reproduction --ledger .evidence/full-o1-001/source_requests.json
```

Run from a Git checkout (or nest this restore beneath one) for the runner's source-commit
receipt. Compare predictions/fits/index/chain/panel/exclusions hashes with the manifest;
output run ID, runtime and source receipt may differ, model values must not. Original
and repeated fits, complete predictions, catalogs, raw source bytes, configs and source
code are retained. No network request is made by the study runner.
