# M4 execution details — declared before running

This supplements the already published [learning specification](LEARNING_SPEC.md)
without changing its mechanism, seeds or thresholds. Run ID `m4-structural-001`.

Nine methods: equal, fixed-share, contextual, slow flat contextual, hierarchy,
no shrinkage, fast domain updates, both removed, and permuted domain groups.
Interleaving original membership indices `[0,2,4,1,3,5]` for six experts
(`[0,2,1,3]` for four) fixes the permutation without outcome-based selection.
The main synthetic comparison averages MSE across all eight families within each
seed, then compares the paired seed clusters; 2,000 resamples, seed 20261201.
The stationary protection requirement applies against both required baselines.
CPU is process time spent in prediction and delayed update, summed across all
96 cases; record absolute times and the hierarchy/contextual ratio. Parameter
counts include local competence state plus contextual coefficients; they are
not identical capacity. Infrastructure, data generation and disk writes are excluded
equally. No hyperparameter search or test-based change is allowed.

Report recurrence loss, recovery (same eight-step/1.25 threshold and 64-step
censoring as M3), expert utilization and regime-conditional weights. The two-switch
oracle compares clipped expert loss; a mixture can beat an expert-switch comparator,
so negative comparator regret is possible. Latent regimes are evaluation-only.
Store all case metrics and full trace hashes; export one complete representative
trace. Code, seeds and source snapshots reproduce the remaining traces.

Real comparisons read the exact hash-verified M2 r4 expert forecasts, with no refit.
All gates cold-start together at January 1, 2025. Causal context uses the same
training-only centers/scales for hourly return, volatility and lagged funding.
Use 2,000 circular seven-day blocks (42 four-hour rows), seed 20261202, separately
for each asset/year. Export all numerical predictions and effective weights.
Intervals are descriptive exploratory comparisons, not multiplicity-adjusted
confirmation. No source/model/scaler gets access to evaluation labels.

A failed frozen promotion rule leaves hierarchy disabled. Clear degradation
against a required baseline or exceeding the compute ceiling is `not supported`
for this candidate. Otherwise an unpassed rule is `inconclusive`. This does not
establish that every possible hierarchical algorithm is inferior.

The optional financial secondary uses the existing seven-day M2 conservative
execution, fee/slippage/latency controls, fixed sizing and training-frozen experts.
Add contextual and hierarchy to the same controls and use training-scaled causal
context for both. The week is an engineering integration check, not efficacy or
risk-matched return confirmation. Full utility acceptance remains open unless a
sufficiently long, eligible study is separately frozen and run.
