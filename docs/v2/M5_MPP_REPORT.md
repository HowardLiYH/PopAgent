# MPP comparator: design complete, primary stopped for insufficient precision

**Decision: UNDERPOWERED / INCONCLUSIVE for the prespecified primary comparison.** No `m5-mpp-control-001` primary episode was run. Seeds 9400–9411 remain untouched. Do not expand the sample or tune memory/MPP automatically. The original Stage 21 rejection remains in force.

Package C published its implementation, reference tests, protocol and seed registry in commit `5f3a06298bd8bf380b4cee4c08fa013b1d92d544` before the design run ([PR #12](https://github.com/HowardLiYH/PopAgent/pull/12)). [Protocol](M5_MPP_PROTOCOL.md), [source/seed registry](../../configs/v2/experiments/mpp_control.json), [design manifest](../../artifacts/v2/m5-mpp-design-001/manifest.json). The fixed Stage 21 fast memory, conventional gates, generator and original evidence are unchanged.

## What was actually executed

`m5-mpp-design-001`: eight families × twelve fresh **development** seed clusters (9300–9311) × four fixed context conditions = 384 matched cases. Six methods, three timing repeats: 6,912 complete method episodes, plus six instrumented allocation probes on the first design seed. 512 hourly origins, 128 warmup, four-hour delayed feedback, all outcomes matured/drained. Primary and design clusters are disjoint. No financial data, neural training or new model fitting.

The inherited recurrence endpoint is regime A among origins 128–511, macro-averaged over seven nonstationary families within each seed. It includes an initial A segment in some families and must not be described as purely post-return-to-A performance. Latent regimes are evaluator-only. Stationary is separate. All eight families and all context/missingness cases are retained.

## Precision gate before primary

We require memory to beat **both** MPP variants by more than 1% MSE, using each upper 95% paired bootstrap bound. The intersection-union decision does not claim simultaneous coverage. Planning assumes a true 2% improvement, one percentage point beyond that boundary. It does not use the observed development effect as the alternative.

For paired seed means a,b, r=mean(a)/mean(b), we estimate ratio influence z=(a−r b)/mean(b). The sample standard deviation s of z gives SE≈s/√12. The frozen conservative scenario inflates s by 1.5; this is a planning safeguard, not a proven variance confidence bound. Approximate marginal power is Φ(0.01/SE−1.96). Each comparison needs ≥90%, giving a ≥80% joint lower bound by the union bound at the declared alternative. Small-n/delta-method/normal and design-transport assumptions limit this approximation.

| MPP comparator | Estimated SE, percentage points | Inflated SE, pp | Uninflated power | Inflated power | Approximate N for 90% marginal power |
|---|---:|---:|---:|---:|---:|
| uniform_past | 0.951 | 1.427 | 18.2% | 10.4% | 257 |
| decaying_past | 0.826 | 1.239 | 22.7% | 12.4% | 194 |

The twelve-seed primary fails even without the inflation. Inflated 90%-power MDE distances beyond the decision boundary are 4.62 and 4.02 percentage points, much larger than the planned one-point separation. [Complete planning values](../../artifacts/v2/m5-mpp-design-001/planning.json). No actual primary effect, equivalence or definitive superiority conclusion is available.

The calculated 257-cluster maximum is **not a recommended or approved replacement count**. Linear extrapolation from the measured design suggests about 3.5 hours wall and 2.5 GB of compressed full case evidence, already beyond the current 45-minute/2-GB per-phase bounds, before archive/restore copies. A new count requires a new informative bounded protocol and explicit approval. No revised seed list or execution is prepared. Recommend stopping this comparison at the present checkpoint rather than escalating compute to rescue the rejected candidate.

## Descriptive development findings, not primary results

Two thousand paired seed-cluster bootstrap draws retain every family/condition/method in a sampled seed; only twelve independent generator seed clusters underpin uncertainty. Positive relative MSE means memory is worse. These development intervals cannot be promoted to a held-out result.

| Clean recurrence comparator | Fast-memory relative MSE % | Descriptive 95% CI | >1% improvement threshold |
|---|---:|---|---|
| fixed_share | -2.420 | [-2.650, -2.177] | PASS (design only) |
| discounted | -27.094 | [-28.662, -25.428] | PASS (design only) |
| uniform_past | +0.065 | [-1.794, +1.820] | FAIL (design only) |
| decaying_past | -12.870 | [-14.390, -11.299] | PASS (design only) |
| contextual | -4.997 | [-7.242, -2.973] | PASS (design only) |

Uniform-past MPP removes the apparent clean recurrence advantage seen against ordinary fixed-share: the point estimate is effectively tied with a wide interval. Memory beats inverse-age MPP on these design streams, but the protocol requires both controls; it is invalid to select the favorable contrast afterward. The simple contextual control is descriptive and has a different information budget from noncontextual MPP.

The original-style protections again pass 15/16 on development evidence. Remapped-context recurrence vs fixed-share is **+1.058% [0.805%, 1.292%]**, exceeding the <+1% upper-bound rule. The existing original failure is preserved regardless of any newly favorable contrast. All 40 accuracy contrasts, including stationary/noisy/irrelevant/remapped and MPP comparisons, are in [analysis](../../artifacts/v2/m5-mpp-design-001/analysis.json); all family/case summaries include fully-available-origin MSE and the missing family separately.

## Actual resources and accounting

| Comparator | Memory/component CPU ratio [95% CI] | Memory/charged end-to-end CPU ratio [95% CI] |
|---|---|---|
| fixed_share | 1.878 [1.869, 1.886] | 1.873 [1.866, 1.879] |
| discounted | 2.178 [2.164, 2.189] | 2.062 [2.048, 2.073] |
| uniform_past | 1.775 [1.768, 1.782] | 1.543 [1.538, 1.548] |
| decaying_past | 1.050 [1.046, 1.054] | 1.197 [1.194, 1.201] |
| contextual | 1.938 [1.925, 1.950] | 1.909 [1.900, 1.918] |

The <=2× component-CPU cap passes vs fixed-share and fails vs discounted (upper 2.189×). Timing definitions include construction, prediction, delayed updates/drain, evidence bookkeeping and snapshot/hash. Separate fields show scoring/storage inspection and serialization/compression/write. Full common synthetic input/contract generation is measured once and charged in full to each method total; “charged” totals model standalone-method cost and must not be summed as actual observed run time. Common-case export and harness work are also included in the measured whole-phase time below.

Observed full phase: **555.73 s CPU / 583.90 s wall** (9.73 minutes), including six instrumented allocation probes. Timed ratios exclude those probes and use per-case medians of three rotations. No inferential claim treats repeat timings as independent seed clusters. Local full case evidence is **117,831,444 bytes**; compact core artifacts **3,016,245 bytes** before audit/archive/validation receipts. Zero external data/API/cloud requests or new service cost; local CPU, disk and app capacity were used.

| Method | Peak Python-traced allocation, first design abrupt/clean probe | Mean final reachable gate bytes | Mean serialized compressed method evidence bytes |
|---|---:|---:|---:|
| fixed_share | 9,055,249 | 62,459 | 32,938 |
| discounted | 9,068,152 | 62,458 | 34,061 |
| uniform_past | 9,240,898 | 185,989 | 63,212 |
| decaying_past | 9,234,920 | 185,990 | 64,081 |
| fast_memory | 15,014,226 | 2,063,721 | 34,992 |
| contextual | 9,061,141 | 62,458 | 32,566 |

The allocation probe includes input construction; it is Python-traced allocation, **not whole-process peak RSS**, which was not measured. Reachable-object estimates are not a capacity certificate. Each MPP stores 513 immutable six-vector posteriors: 24,624 numeric bytes plus Python container/scalar overhead. Uniform past has O(n) update arithmetic but retains O(nT) audit history. Exact decaying past has O(nt) update work and O(nT²) total work. No truncated-history optimization is claimed. All synthetic expert forecasts are precomputed and their construction is charged; no actual inference-saving claim is made.

## Reproducibility and validation

Before design, **163 V2 tests passed**; 21 focused MPP/runner cases cover independent scalar reference, absolute 1e−12 fixed-share equivalence across missing/delayed streams, alpha 0/1, first update, equal/extreme losses, all-missing, late/duplicate feedback, immutable history, JSON restart, future invariance and primary-gate rejection. Existing learning/memory/generator source hashes are checked at runner entry. The CLI refuses primary without a matching published PASS design receipt.

Complete first-repeat traces, synthetic inputs, final snapshots and all three timing repetitions are kept in `.evidence/m5-mpp-design-001/`. [Archive manifest](../../artifacts/v2/m5-mpp-design-001/archive.json), [full file inventory](../../artifacts/v2/m5-mpp-design-001/full_inventory.json), [arithmetic audit](../../artifacts/v2/m5-mpp-design-001/audit.json) and [restore proof](../../artifacts/v2/m5-mpp-design-001/restore.json) accompany the compact summaries. The auditor recomputes every method MSE/mixture and every MPP posterior with independent probability-space arithmetic from saved records; it does not rerun or tune learners.

```sh
python tools/v2/report_mpp.py artifacts/v2/m5-mpp-design-001
python tools/v2/evidence_archive.py verify --archive .evidence/m5-mpp-design-001.tar.gz --manifest artifacts/v2/m5-mpp-design-001/archive.json --extract-to .evidence/mpp-restored
OPENBLAS_NUM_THREADS=1 python tools/v2/audit_mpp.py --output artifacts/v2/m5-mpp-design-001 --local .evidence/mpp-restored
```

The large archive remains ignored locally, with no external backup/public download promised. A reviewer needs that bundle or an explicitly approved design-only regeneration to repeat the full trace audit; the public summaries suffice to reproduce seed-level statistical comparisons. This is same-agent implementation/reference/arithmetic/restore verification, not independent scientific replication. [Validation receipt](../../artifacts/v2/m5-mpp-design-001/validation.json) records preservation, checks and source hashes.

## Gate disposition

- Implementation/reference: PASS; original aggregators unchanged.
- Resource/evidence completeness: PASS within this design budget; whole-process RSS limitation disclosed.
- Primary informativeness: FAIL at N=12; primary NOT RUN and result INCONCLUSIVE.
- Development meaningful superiority vs both MPPs: not established; no confirmation claim.
- Existing context-remapping and discounted-cost protections: FAIL; Stage 21 rejection unchanged.
- Financial/operational promotion or automatic continuation: NOT AUTHORIZED.

C ends at this formally underpowered checkpoint. A larger or materially different study needs explicit approval and a fresh budget/protocol; none is launched. Continue only the already-authorized B−1/D/F0 reporting/design work.
