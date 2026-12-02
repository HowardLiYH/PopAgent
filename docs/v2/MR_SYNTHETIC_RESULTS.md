# MR2: actual synthetic MoE mechanism results

**Completed: 48 cases, eight generator seeds per family and all three fixed model seeds.** The positive-control learning check passes in all eight separable cases. All outcomes, including worse results on redundant/stationary/recurring cases, are retained. No architecture or seed search followed the scores.

The table is mean normalized QLIKE across the eight cases (lower is better). Each learned column uses the equal mean of all three variance forecasts; seed-level predictions and states remain in complete evidence.

| Family | Shared B2 | Direct-context B4 | Uniform heads B5 | Learned soft MR-S | Top-1 | Oracle diagnostic |
|---|---:|---:|---:|---:|---:|---:|
| separable | 0.216295 | 0.081287 | 0.240475 | 0.076793 | 0.141184 | 0.041929 |
| redundant | 0.040693 | 0.043128 | 0.041809 | 0.043392 | 0.065803 | 0.040197 |
| stationary | 0.042156 | 0.043864 | 0.043357 | 0.044408 | 0.110660 | 0.040197 |
| rare | 0.222072 | 0.072631 | 0.184480 | 0.076085 | 0.114314 | 0.041929 |
| recurrence | 0.313359 | 0.300263 | 0.311943 | 0.329126 | 0.450799 | 0.041929 |
| misleading | 0.391749 | 0.228038 | 0.337507 | 0.213577 | 0.276276 | 0.041929 |

The router learns useful specialization on separable and rare-regime problems. The matched direct-context B4 is competitive and wins the rare-regime mean. MR-S is slightly worse than the shared baseline when splitting is unnecessary, and the recurrence family exposes harm from this expanding-refit policy. This does not validate continual retention or justify the previously rejected memory mechanisms.

Top-1 genuinely skips inactive experts, but its forecasting loss is worse than soft routing in every family. This is a useful supported capability with an unfavorable accuracy trade-off in this study, not a preferred model. Gate utilization and actual conditional head losses, for every seed and evaluator-only regime, are in the [complete public case tables](../../artifacts/v2/mr-synthetic-002/summary.json). Expert names themselves are not specialization evidence.

## Execution, feedback and resources

There are 2,592 completed correction fits, 36,864 scored asset-date origins, and three retained initialization repetitions per learned model. The phase took 239.18 seconds (217.55 CPU seconds), with 132.20 MB peak RSS. All 300 iterations per fit, optimizer states, OOF folds, masks, inputs and predictions are retained.

Top-1 executed 109,056 expert-row calls versus 327,168 for soft routing. Measured dispatch/residual time was 2.707s versus 5.051s. These timings exclude common precomputed shared predictions/scaling; full phase CPU above includes training, OOF and evidence. They are not an end-to-end sparse-training or system-speedup claim.

Missing context falls back to the shared forecast. The integrated fixture used newly trained forecasts, two assets, the existing independent risk/portfolio/OMS/ledger, two simulated fills and two mature outcomes. Independent cashbook discrepancy is zero, exact checkpoint restoration passes, and each top-1 forecast receives only its one observed head loss. No market PnL or directional skill is claimed.

## Preserved correction and next execution

The first attempt stopped before the first case aggregate because the existing adapter correctly rejected a demo forecast timestamped before its monthly fit cutoff. All seven completed fit files and inputs from that attempt remain. The demo now uses the next synthetic origin. Models, generators, evaluation origins, losses, optimizer, seeds and continuation rules were unchanged. A separate test-harness comparison converted pandas Series to arrays; future-label mutation checks then passed.

The completed positive control permits the already authorized MR3 historical experiment. Strong B4/B5 controls and all negative evidence remain mandatory. The complete 126-task scientific acceptance count is unchanged.

The full local suite now passes 334 tests, including date-equal loss arithmetic, zero-target inclusion, unavailable-comparator masking and future-label mutation.
