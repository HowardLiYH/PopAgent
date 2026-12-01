# Competence-memory implementation and robustness protocol v1

Run `m5-memory-resource-002`. The original M5 result and its no-promotion decision
remain immutable. This study asks whether one equivalent implementation reduces
resource cost, and whether the existing memory rule tolerates unreliable context.
It is synthetic follow-up, not a new learning rule or market confirmation.

## Development and fixed candidate

Development uses seed 6000 only. The separate `m5-memory-profile-001` cProfile run
covers stationary, abrupt and no-context streams with fixed-share, discounted and
original memory. Instrumentation overhead prevents treating these timings as a
promotion test. Validation, evidence construction/hashing and normalization all
contribute; logging alone does not explain the overhead.

One candidate, `FastMemoryAggregator`, removes the discarded fixed-share prediction
normalization, replaces small-array loss validation with equivalent scalar checks,
and short-circuits equality for identical immutable instrument objects. It retains
forecast/target/version/timing checks, loss consistency, all evidence IDs, statistics,
missing-expert behavior and the original numerical learning updates. The original
classes remain unchanged. No hyperparameter search or further candidate tuning is
allowed after fresh evaluation starts. Exact weights, predictions, updates and
memory/evidence hashes must agree with original memory on every evaluated stream.

## Fresh paired streams

Eight existing M3 families × seeds **8200–8211** × four context conditions = **384
cases**. Each has 512 hourly origins, four-hour strict-before delayed labels,
training/adaptation origins 0–127 and evaluation origins 128–511. Six existing
synthetic specialists and their missing masks remain fixed. Latent regimes are
used only for evaluation. No financial data or real forward journal is used.

Conditions leave experts, outcomes and availability identical:

- `clean`: original observable contexts.
- `noisy`: add independent standard-normal noise to the two nonconstant entries.
- `irrelevant`: replace those entries with independent standard-normal draws.
- `remapped`: negate both nonconstant entries from origin 256 onward.

Noise uses `seed + 100000`, separately reinitialized per case; the same noise is
used by all methods. Transformations use current context and an exogenous fixed
schedule, never a future outcome. Original `no_context` and `ambiguous` families
remain in the experiment in addition to these explicit perturbations.

Controls: fixed-share, discounted, original memory and fast memory. All settings,
context bins, clipping, prior mass and decay are inherited unchanged from M5.
No archive, parameter transfer, dynamic population or additional expert is enabled.

## Resource accounting and reproducibility

Five complete repeats per case and method; cyclic method order rotates by case and
repeat. Each starts a fresh learner. Capture process CPU for construction, warm-up,
evaluation, final feedback drain, and trace/evidence serialization and hashing.
Include those phases in the total. Shared synthetic generation/contract creation,
comparison analysis, disk compression and disk I/O are reported outside the gate
CPU measure; it is not production model-inference or exchange-loop latency.

Run timing after the long historical replay has finished, without another agent-run
benchmark in parallel. Report all repeats and median CPU, pointwise paired seed-
cluster uncertainty and profiler limitations. Preserve three unique policy traces;
fast memory may reference the original trace only after exact full-trace and memory
snapshot/evidence equality checks. Original-versus-fast comparison is an equivalence
and implementation-cost check, not an independent accuracy improvement.

## Frozen analysis and decision

Use 2,000 paired seed-cluster bootstrap draws, seed **20261205**, with all selected
families/conditions grouped within each seed. Enumerate conditions and baselines in
the order above. Report every family, condition and method; pointwise intervals do
not supply simultaneous coverage or prove real-market robustness.

The original M5 accuracy thresholds are retained: on `clean`, macro-average
recurrence MSE over the seven nonstationary families (regime A among origins
128–511) must have upper relative-difference bound below **−1%** versus both fixed-
share and discounted. Stationary MSE upper degradation bound must be below **+1%**.
Additionally, each perturbed-context condition must have recurrence and stationary
upper degradation bounds below +1% versus both controls. Failure remains failure;
no condition is dropped after inspection.

For resources, average each case's median-of-five total CPU within seed, then
compare all 384 cases together. Require fast-memory CPU ratio's upper 95% bound
**≤2** against each simple control, and **<1** against original memory. Report
per-condition ratios and all phase costs as diagnostics. The uncertainty requirement
is new and stricter than M5's original point-ratio gate; it does not revise M5.

Every equivalence, accuracy, protected-condition and resource criterion must pass
before calling this candidate worth a separately frozen real-data test. Even a pass
does not change a pilot, deploy a model, establish novelty, reverse M4, satisfy L56
real confirmation or close the full M5 milestone. External data/API cost is $0.
