# Competence-memory follow-up: faster implementation, continuation criteria fail

All **384 cases and 7,680 method episodes** completed with exact original/fast-memory prediction, snapshot and evidence equivalence. An additional **1,536 untimed-for-acceptance reproductions** match the saved identities and metrics. The implementation reduces CPU by **17.14%** relative to original memory, but **does not pass the frozen continuation rule**: discounted-control CPU and remapped-context protection fail. No model or pilot is promoted; the original M5 decision remains unchanged.

[Frozen protocol](M5_MEMORY_RESOURCE_PROTOCOL.md) · [development-only profile](M5_MEMORY_IMPLEMENTATION_VALIDATION.md) · [all original observations](../../artifacts/v2/m5-memory-resource-002/summary.json) · [all contrasts](../../artifacts/v2/m5-memory-resource-002/analysis.json) · [audit and publication hashes](../../artifacts/v2/m5-memory-resource-audit-002/audit.json)

The candidate, fresh seeds and criteria were published in [Stage 18](https://github.com/HowardLiYH/PopAgent/commit/c1ac914f0f2661b79758a57f4ac23a540a64d370) before execution. No candidate, setting, comparison, seed or threshold was changed after outcomes became available. Eight synthetic families × 12 seeds × four context conditions; six fixed experts, 512 origins, evaluation at origins 128–511 and strictly mature four-hour feedback. Original and optimized memory have identical accuracy by construction; speed is the optimization endpoint.

## Required resource comparisons

Each case contributes its median of five complete episode CPU measurements, averaged within seed over all families and conditions. Paired seed-cluster bootstrap intervals use 2,000 draws. Candidate/control ratios below 1 favor the candidate. These are process CPU costs, not end-to-end market latency.

| Control | Fast/control CPU | Pointwise 95% interval | Upper-bound criterion | Pass |
|---|---:|---:|---|---|
| fixed_share | 1.8719× | [1.8639, 1.8810] | ≤2 | True |
| discounted | 2.1865× | [2.1762, 2.1970] | ≤2 | False |
| memory | 0.8286× | [0.8247, 0.8329] | <1 | True |

## All 16 required accuracy/protection comparisons

Relative MSE change = candidate/control − 1. Negative favors memory. Clean recurrence must have its upper bound below −1%; every stationary and perturbed-context comparison must have its upper bound below +1%. Recurrence averages the seven nonstationary families; stationary is a separate protected family. **15/16 pass.** Remapping context gives +1.041% recurrence MSE versus fixed-share, interval [+0.835%, +1.310%], failing protection.

| Context | Control | Endpoint | Relative MSE | Pointwise 95% interval | Upper-bound criterion | Pass |
|---|---|---|---:|---:|---:|---|
| clean | fixed_share | recurrence | -2.265% | [-2.618%, -1.893%] | <-1.0% | True |
| clean | fixed_share | stationary | +0.418% | [+0.277%, +0.572%] | <+1.0% | True |
| clean | discounted | recurrence | -26.462% | [-28.807%, -24.382%] | <-1.0% | True |
| clean | discounted | stationary | -2.029% | [-2.291%, -1.742%] | <+1.0% | True |
| noisy | fixed_share | recurrence | -0.739% | [-1.081%, -0.364%] | <+1.0% | True |
| noisy | fixed_share | stationary | +0.406% | [+0.272%, +0.556%] | <+1.0% | True |
| noisy | discounted | recurrence | -25.314% | [-27.705%, -23.135%] | <+1.0% | True |
| noisy | discounted | stationary | -2.040% | [-2.326%, -1.768%] | <+1.0% | True |
| irrelevant | fixed_share | recurrence | +0.590% | [+0.392%, +0.819%] | <+1.0% | True |
| irrelevant | fixed_share | stationary | +0.416% | [+0.264%, +0.580%] | <+1.0% | True |
| irrelevant | discounted | recurrence | -24.314% | [-26.692%, -22.230%] | <+1.0% | True |
| irrelevant | discounted | stationary | -2.031% | [-2.317%, -1.740%] | <+1.0% | True |
| remapped | fixed_share | recurrence | +1.041% | [+0.835%, +1.310%] | <+1.0% | False |
| remapped | fixed_share | stationary | +0.408% | [+0.263%, +0.572%] | <+1.0% | True |
| remapped | discounted | recurrence | -23.974% | [-26.334%, -21.904%] | <+1.0% | True |
| remapped | discounted | stationary | -2.039% | [-2.325%, -1.730%] | <+1.0% | True |

The irrelevant-context recurrence comparison is slightly worse than fixed-share but remains inside the prespecified +1% protection margin. A protection pass does not establish improvement. Clean context helps on this generator; context remapping exposes a limitation. No noisy condition was removed or relabeled after inspection.

## Descriptive CPU phases and repeat variability

Phase cells are means over all 1,920 recorded episodes for each method. Total CPU distributions are over complete episodes, so phase means sum to the total mean. These descriptive numbers do not replace the frozen median-per-case gate. Construction, warm-up, learning/prediction, feedback drain and serialization/hashing are retained. Shared synthetic generation/contracts, compression, disk I/O and analysis are outside the gate measurement. The complete run took 528.41 seconds, with zero network requests or external data/API spend.

| Method | Construct ms | Warm-up ms | Evaluation ms | Drain ms | Export/hash ms | Mean total ms | Total p10 / p50 / p90 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| fixed_share | 0.007 | 8.924 | 26.457 | 0.090 | 1.235 | 36.713 | 34.495 / 35.695 / 39.677 |
| discounted | 0.005 | 7.564 | 22.500 | 0.049 | 1.386 | 31.504 | 29.364 / 30.668 / 33.940 |
| memory | 0.136 | 18.849 | 56.654 | 0.323 | 7.481 | 83.444 | 77.325 / 80.361 / 91.996 |
| fast_memory | 0.245 | 15.401 | 45.886 | 0.243 | 7.456 | 69.231 | 63.838 / 66.693 / 76.774 |

## Every family and condition

Cells show mean evaluation MSE / recurrence MSE over all 12 seeds, in units of 10⁻⁵. Fast and original memory share the same values; neither is omitted from the raw export. Family summaries are descriptive, not additional selected promotion tests.

| Family | Context | Fixed-share | Discounted | Original memory = fast memory |
|---|---|---:|---:|---:|
| stationary | clean | 2.2943 / 2.2943 | 2.3516 / 2.3516 | 2.3038 / 2.3038 |
| stationary | noisy | 2.2943 / 2.2943 | 2.3516 / 2.3516 | 2.3036 / 2.3036 |
| stationary | irrelevant | 2.2943 / 2.2943 | 2.3516 / 2.3516 | 2.3038 / 2.3038 |
| stationary | remapped | 2.2943 / 2.2943 | 2.3516 / 2.3516 | 2.3036 / 2.3036 |
| abrupt | clean | 3.9525 / 3.8544 | 6.3520 / 6.0959 | 3.9968 / 3.7960 |
| abrupt | noisy | 3.9525 / 3.8544 | 6.3520 / 6.0959 | 4.0527 / 3.8623 |
| abrupt | irrelevant | 3.9525 / 3.8544 | 6.3520 / 6.0959 | 4.0798 / 3.9004 |
| abrupt | remapped | 3.9525 / 3.8544 | 6.3520 / 6.0959 | 4.0847 / 3.9584 |
| gradual | clean | 3.9999 / 3.6519 | 6.3046 / 5.7828 | 4.0764 / 3.6269 |
| gradual | noisy | 3.9999 / 3.6519 | 6.3046 / 5.7828 | 4.1275 / 3.6893 |
| gradual | irrelevant | 3.9999 / 3.6519 | 6.3046 / 5.7828 | 4.1545 / 3.7173 |
| gradual | remapped | 3.9999 / 3.6519 | 6.3046 / 5.7828 | 4.1627 / 3.7849 |
| frequent | clean | 11.8446 / 11.6332 | 15.5363 / 14.4897 | 11.2849 / 11.0321 |
| frequent | noisy | 11.8446 / 11.6332 | 15.5363 / 14.4897 | 11.6807 / 11.3879 |
| frequent | irrelevant | 11.8446 / 11.6332 | 15.5363 / 14.4897 | 12.0380 / 11.7432 |
| frequent | remapped | 11.8446 / 11.6332 | 15.5363 / 14.4897 | 11.9764 / 11.7026 |
| no_context | clean | 3.9300 / 3.9460 | 6.2975 / 6.1327 | 4.0606 / 3.9994 |
| no_context | noisy | 3.9300 / 3.9460 | 6.2975 / 6.1327 | 4.0573 / 3.9993 |
| no_context | irrelevant | 3.9300 / 3.9460 | 6.2975 / 6.1327 | 4.0580 / 3.9974 |
| no_context | remapped | 3.9300 / 3.9460 | 6.2975 / 6.1327 | 4.0618 / 4.0018 |
| ambiguous | clean | 3.9525 / 3.8544 | 6.3520 / 6.0959 | 4.0728 / 3.8857 |
| ambiguous | noisy | 3.9525 / 3.8544 | 6.3520 / 6.0959 | 4.0689 / 3.8825 |
| ambiguous | irrelevant | 3.9525 / 3.8544 | 6.3520 / 6.0959 | 4.0798 / 3.9004 |
| ambiguous | remapped | 3.9525 / 3.8544 | 6.3520 / 6.0959 | 4.0824 / 3.9026 |
| rare_novel | clean | 5.5498 / 3.5566 | 6.0845 / 2.3903 | 5.5255 / 3.3188 |
| rare_novel | noisy | 5.5498 / 3.5566 | 6.0845 / 2.3903 | 5.5880 / 3.3407 |
| rare_novel | irrelevant | 5.5498 / 3.5566 | 6.0845 / 2.3903 | 5.6204 / 3.3447 |
| rare_novel | remapped | 5.5498 / 3.5566 | 6.0845 / 2.3903 | 5.6014 / 3.3457 |
| missing | clean | 6.7593 / 7.7447 | 8.9558 / 9.8370 | 6.8311 / 7.7162 |
| missing | noisy | 6.7593 / 7.7447 | 8.9558 / 9.8370 | 6.9035 / 7.7966 |
| missing | irrelevant | 6.7593 / 7.7447 | 8.9558 / 9.8370 | 6.9577 / 7.8635 |
| missing | remapped | 6.7593 / 7.7447 | 8.9558 / 9.8370 | 6.9723 / 7.9435 |

## Audit, publication and remaining limits

All **390 files (57,846,007 bytes)** were decoded, JSON parsed where applicable and SHA-256 checked. Synthetic generation/context transforms reproduce exactly. The audit independently reconstructs every weighted prediction, availability mask, evaluation/recurrence MSE, CPU phase total and median; all 31 bootstrap contrasts and the conjunctive decision reproduce. It also reruns all four learners in all 384 cases to verify terminal memory/evidence hashes. These extra runs do not replace any original timing. Complete compact traces contain **589,824 saved rows**; fast memory references the original only after equality checks. Files contain synthetic numbers, CPU measurements and public code, with no account or credential input. Pattern scanning supplements this provenance check.

This is a same-agent audit and deterministic reproduction, not independent human replication. Only 12 seed clusters underpin pointwise intervals; they do not guarantee simultaneous coverage or robustness to arbitrary market drift. The instrument-identity shortcut benefits shared immutable objects in this synthetic path; deserialized objects use value comparison, so production speed need not match. Process CPU on this host does not certify a capacity tier. Validation, learning and evidence bookkeeping remain combined within loop phases; the separate profiling action remains partial.

The fixed candidate has failed the continuation rule. Keep its implementation and negative evidence for reproducibility; do not tune it repeatedly on these fresh-but-now-examined seeds. Real recurrence confirmation (L56), held-out generalization (P76), capacity certification and prospective efficacy remain open. An additional candidate needs a separately justified protocol and untouched sample, not a relabeling of this result.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/v2/audit_memory_resource.py artifacts/v2/m5-memory-resource-002 /tmp/popagent-memory-audit-new
```
