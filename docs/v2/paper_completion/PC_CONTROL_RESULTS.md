# PC: frozen forecast-to-control results

**Primary result: inconclusive; no model promotion.** MR-S minus B4 mean excess proxy loss is **−0.0006682233**, paired95% circular14-day interval **[−0.0032509171,+0.0018521806]**. The7/28day intervals also span zero. This is364 joint dates on reused2025 data, not1092 independent assets or new confirmation. The12 operational paths all lose money under the stated P1 research assumptions; cash stays10000USDT. No new fit, data request, schedule or order was made.

## Frozen sample and forecasting

Code/protocol frozen at a8abe059fba0e455e20b1122f32e34f8bdc223ba before scores (PR73). All1095 forecast rows exist. January1 lacks30 strictly mature correlation days; all models hold that calendar date. The account still processes all365dates, marks and funding. Paired diagnostic/marginal mask is364dates/1092rows, all positive outcomes. Date blocks7/14/28 have52/26/13 observed blocks. B0 restores the saved causal EWMA state; HAR and all108 MR checkpoints are restored without fitting;388 checks, maximum absolute prediction discrepancy1.04e-17, exact checkpoint-state fingerprints. The original stored seed arithmetic means drive decisions.

| Model | Marginal QLIKE | Basket QLIKE | Excess proxy loss | Mean fixed-basket gross |
|---|---:|---:|---:|---:|
| B0 | 0.394485 | 0.373978 | 0.185578 | 0.176805 |
| B1 | 0.344492 | 0.312261 | 0.148881 | 0.175131 |
| B2 | 0.343667 | 0.312013 | 0.148005 | 0.174228 |
| B4 | 0.341819 | 0.316168 | 0.157921 | 0.183089 |
| B5 | 0.341370 | 0.317537 | 0.156948 | 0.180765 |
| MR-S | 0.340595 | 0.315979 | 0.157253 | 0.182546 |

Static V4/B3 marginal QLIKE is0.343593 on the same1092rows; no extra replay was added. MR-S has the lowest marginal point loss among these arms on this2025 subset, while B2 has the lowest basket QLIKE and risk-target loss. This is a descriptive ranking reversal under aggregation, not a tested claim of superiority. It differs from the full legacy/cross-asset MR samples, which retain their original results.

No model forecast scale reaches the.75cap (joint/one-arm cap fractions0/0; neither1). The hindsight proxy oracle is capped on one date; mean oracle loss0.0001262824. Thus the general cap-to-identical-action mechanism is verified analytically/on fixtures but is **not an observed explanation** of PC forecast-scale differences. MR-S/B4 scales differ on every eligible date: median absolute difference.00230494,95th percentile.00647271,max.02108950 of equity. Mean daily risk proxy is.00515628 for MR-S and.00516955 for B4, versus target.00523424; over-target fractions42.86% and42.03%. Lower risk alone is not improvement.

## Operational account: separate inverse-volatility controller

Initial10000USDT; cost1=5bpfee+1bpslippage, cost2=10+2. Native mark valuation, later hourly native trade opens, ordinary funding reference and original ER dated-ruleB. No terminal liquidation; residual inventory is marked. DD is maximum hourly mark-equity drawdown. Volatility is sample standard deviation of365 UTC daily equity returns, annualized by sqrt365. Daily account squared return is separately exported; it is not the fixed log-basket RV proxy.

| Model | Cost | Final equity USDT | Daily vol annual % | Max DD % | Mean gross % | Fees+slip USDT | Funding USDT |
|---|---:|---:|---:|---:|---:|---:|---:|
| B0 | 1 | 9919.62 | 10.933 | -9.965 | 19.215 | 8.400 | -82.036 |
| B1 | 1 | 9757.47 | 10.592 | -10.674 | 19.114 | 51.479 | -79.848 |
| B2 | 1 | 9884.34 | 10.595 | -9.730 | 19.250 | 54.847 | -82.449 |
| B4 | 1 | 9820.33 | 11.075 | -10.367 | 19.797 | 53.265 | -82.861 |
| B5 | 1 | 9722.10 | 10.902 | -11.049 | 19.652 | 62.664 | -81.222 |
| MR-S | 1 | 9803.37 | 11.083 | -10.889 | 19.831 | 55.244 | -82.437 |
| B0 | 2 | 9911.41 | 10.933 | -9.972 | 19.215 | 16.793 | -81.997 |
| B1 | 2 | 9707.99 | 10.592 | -10.742 | 19.122 | 102.863 | -79.655 |
| B2 | 2 | 9831.33 | 10.592 | -9.803 | 19.245 | 109.397 | -82.225 |
| B4 | 2 | 9768.39 | 11.073 | -10.451 | 19.798 | 106.250 | -82.650 |
| B5 | 2 | 9661.23 | 10.899 | -11.137 | 19.652 | 124.938 | -80.978 |
| MR-S | 2 | 9755.06 | 11.079 | -10.975 | 19.830 | 109.546 | -82.253 |
| cash | 1 | 10000.00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

MR-S ends16.96USDT below B4 at base costs, with slightly higher realized daily volatility and gross exposure. These differences are descriptive historical outcomes, not an inferential alpha test. Fee/funding/timing/rule constraints act through the account path; we do not attribute this difference to a particular mechanism without a controlled decomposition. Turnover, gross-reference and execution-price PnL, fees/slippage/funding, cash, net exposure, rejections and residual quantities are retained for every cell in [operational.json](../../../artifacts/v2/pc-control-001/operational.json).

The exact target weights, filled quantities and at-fill account weights are in complete local journals. [Tracking summaries](../../../artifacts/v2/pc-control-001/tracking_summary.json) include uncapped/capped predicted variances, actual-position predicted variance and terminal quantities. Base MR-S mean absolute weight tracking error is.00477235 (sum across assets, fraction of equity); B4.00508089. The snapshot is t+1h after all fills, using then-known mark boundary t (published t+5min), not the unavailable mark for t+1h. Missing decisions hold the existing book; they do not erase exposure/funding.

## Accounting, reproduction and limitations

All **174,060** account states reconcile to an independent inventory cashbook within1e-18USDT; all engine checkpoints restore exactly. Original execution elapsed 163.53s, CPU/one BLAS thread. The38,703,944byte local archive (SHA256 c3d5ef115929b5237c4ce807c4d4d1a59f3c149d129f84e64f09c9eb574680f4) restores312members. All13compressed journals, diagnostic CSV and forecast identity receipts reproduce exactly without fitting in166.16s. [Manifest](../../../artifacts/v2/pc-final-001/archive.json) and [restore receipt](../../../artifacts/v2/pc-final-001/restore.json) record117.51MB retained at this checkpoint; no external independent replication or separate-failure-domain backup is claimed.

Public derived outputs: [daily diagnostic](../../../artifacts/v2/pc-control-001/diagnostic.csv), [summary](../../../artifacts/v2/pc-control-001/diagnostic_summary.json), [daily accounts](../../../artifacts/v2/pc-control-001/account_daily.csv), [sample](../../../artifacts/v2/pc-control-001/sample.json), [identities](../../../artifacts/v2/pc-control-001/identity.json), [journal hashes](../../../artifacts/v2/pc-control-001/journals.json). Complete source inputs, model weights, targets, orders, fills, settlements and states stay local. Actual2026 retrieval receipts are distinct from modeled historical+5min availability.

Incomplete dated rule coverage/assumed steps and limits, unknown fee tier, assumed full quantity at hourly opens, missing depth/queue and intrahour liquidation prevent venue-exact claims. Shared-P1 variance sizing predicts no return direction. Reused dates, selected contracts and few market regimes prevent independent generalization. The bootstrap conditions on the frozen family and does not remove prior research selection. No practical threshold, new contrast or winner was selected after results.
