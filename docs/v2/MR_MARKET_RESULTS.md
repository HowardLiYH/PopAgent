# MR3: actual frozen historical MoE results

**Decision: inconclusive; do not promote or tune this exact candidate.** The implemented router does not demonstrate incremental value over the strong conventional control. Keep the working research architecture and simpler baselines; no inference about all possible MoE designs follows.

All settings and the scoring implementation were committed before market fitting (source `b6379b73562956cecdc3b5519bd8ee0207c99374`). Only cached XV development inputs were read. Monthly fits use strictly mature chronological OOF residuals; all three fixed initializations are retained and equally averaged. No reserved outcomes, live prices, orders or new portfolio efficacy run.

## Matched model table

Normalized QLIKE, lower is better. Within each date average the matched eligible asset losses, then average dates. All common targets are positive; absolute QLIKE and natural availability are also retained in [complete results](../../artifacts/v2/mr-market-001/results.json).

| Model | 2026 cross-asset Q | Legacy crypto Q |
|---|---:|---:|
| B0 | 0.548630 | 0.466204 |
| B1 | 0.541227 | 0.393954 |
| B2 | 0.489247 | 0.395364 |
| B3 | 0.489134 | 0.394695 |
| B4 | 0.490684 | 0.388208 |
| B5 | 0.487147 | 0.390769 |
| MR-S | 0.490408 | 0.389698 |

B0 EWMA; B1 local HAR; B2 pooled HAR; B3 static partial pooling; B4 direct-context nonlinear correction (43 parameters); B5 fixed-uniform heads (12); MR-S learned routing (42). All corrections share the same V3 base, mature rows, optimizer and seed budget. Shared parameters are additional and identical. B5 is not a matched-capacity control; B4 is.

## Coverage and uncertainty

Cross-asset: 2,445 common rows, 304 dates, 13 contracts, from 3,265 candidate rows. Legacy BTC/ETH/SOL: 4,560 common rows and 1,520 dates, from 4,653 candidates. All excluded rows and masks remain in the local prediction tables. Ten verified launch dates plus three unknown crypto launch ages do not constitute independent markets or launch experiments. The 2026 universe is selected and retrospective.

MR-S minus B4 absolute QLIKE is **−0.00027643**, or **0.0563%** normalized-Q improvement. The 14-day calendar-block 95% interval is **[−0.00444858, +0.00381832]** (2,000 draws; 21 observed blocks). The 7/28-day sensitivities also span zero. This misses the frozen 3% screen and uncertainty criterion; MR-S also scores worse than B2 and B5.

Legacy MR-S is **0.3837% worse** than B4; absolute difference +0.00148959, 14-day interval [−0.00395900, +0.00925440]. All 20 protected asset/class/age/legacy slices meet the minimum descriptive support and none meets the prespecified adverse criterion. That is not proof of safety or superiority. Individual-seed primary improvements are −0.3907%, −0.3145%, +0.4063%; none is selected.

## What the router actually learned

| Seed | Mean gate weights | Mean entropy | Log-correction dispersion |
|---|---|---:|---:|
| 3701 | 0.411, 0.269, 0.320 | 0.834 | 0.657 |
| 3702 | 0.351, 0.375, 0.273 | 0.893 | 0.517 |
| 3703 | 0.351, 0.434, 0.214 | 0.840 | 0.679 |

Entropy is below the uniform maximum log(3)=1.099 and heads differ, so the router is context dependent. This alone is not useful specialization. Complete per-head conditional QLIKE by asset, class and age is published in results.json; no head is named or selected using its evaluation losses. Synthetic top-1 call/accuracy measurements remain separate; no historical top-1 efficacy claim is made.

## Compute and retained learning states

549 fits (90 cross-asset, 459 legacy), each 300 optimizer steps. End-to-end run: 158.279 seconds wall, 144.592 CPU, 197,738,496 bytes peak RSS. CPU only, one BLAS thread, $0, zero market requests. This includes OOF construction, fits, inference and writing complete evidence; bootstrap reporting is measured separately.

| Model | Fits | Optimizer seconds | Final gradient norm range |
|---|---:|---:|---:|
| B4 | 183 | 27.025 | 9.63e-07–0.0222 |
| B5 | 183 | 18.644 | 3.45e-06–0.00208 |
| MR-S | 183 | 41.810 | 1.56e-05–0.00521 |

No convergence or sparse-training saving is inferred from a fixed iteration budget. Final parameters, Adam states, every iteration, fit clocks, scaling and training hashes are retained. [Run receipt](../../artifacts/v2/mr-market-001/run.json), [training accounting](../../artifacts/v2/mr-market-001/training.json), [protocol](MR_EXECUTION.md), and [synthetic outcomes](MR_SYNTHETIC_RESULTS.md) provide the audit trail. Canonical 78/126 remains unchanged; implementation is not scientific promotion.
