# M4 learning specification — frozen structural hypothesis v1

Written before M4 comparisons. Target is the same four-hour mark-return mean;
primary loss is untruncated squared error. All gates see the same forecasts, causal
context and mature outcomes. This is an experiment, not a novelty claim or a presumed
advantage of hierarchy. [Fixed-share/expert tracking](https://mwarmuth.bitbucket.io/pubs/J39.pdf)
and [adaptive mixtures of experts](https://www.cs.toronto.edu/~hinton/absps/jjnh91.pdf)
are established antecedents. Parameter forgetting requires actual model updates;
see [Kirkpatrick et al.](https://doi.org/10.1073/PNAS.1611835114).

Let f_j be expert j's pre-outcome forecast, a_d its domain's local simplex and b the
simplex over active domains. A two-stage forecast is sum_d b_d sum_j a_dj f_j. Effective
flat weights are w_dj=b_d*a_dj. Any unconstrained simplex can be factored this way;
this identity supplies a correctness check, not additional expressive power.

Structural hypothesis: shrink local competence toward equal active members, and
update contextual domain reliability on a slower clock than local expert competence.
Local gates use fixed-share (eta .8, share .02, loss scale .0004, clip 1), followed by
`a = .8 * learned_active_weights + .2 * uniform_active_weights`. Domain predictions
are those local means. Domain weights use softmax(W x), x causal context with intercept.
The domain gradient is the gradient of scaled squared mixture error plus L2 .001,
with residual capped at magnitude 1 and gradient norm capped at 4. Step size .05.
Accumulate four delayed gradients and apply their mean every fourth mature observation;
local updates occur for every observation. No labels or latent regimes enter routing.

Gradient for domain d before clipping is
`2*(prediction-y)/scale * b_d*(domain_mean_d-prediction)*x`.
Rows for missing domains have zero eligibility weight. Shrink only over active local
members. Cold start is equal active weights; all missing means zero forecast and
safe portfolio fallback. Every emitted forecast is scored once when mature, irrespective
of trades. The same effective flat weights must reproduce the nested forecast to 1e-12.

Ablations: no local shrinkage; domain update every observation; both removed; permuted
domain grouping; a flat contextual gate with the same four-step gradient accumulation.
Controls: equal, fixed-share and ordinary flat contextual. Report parameter counts
and measured compute: hierarchy has D*p contextual parameters plus local competence,
flat contextual N*p. This is approximate budget comparison, not identical capacity.
No test-driven hyperparameter search.

## Frozen evaluation and decision

Synthetic: same eight M3 families, fresh paired seeds 5100–5111, length 512,
train/validation/test split 0/96/128/512 and four-hour delay. All ablations run on all
seeds. Main endpoints: test MSE, recurrence MSE, recovery, weights/utilization and CPU.
Primary promotion would require at least 1% relative mean MSE improvement over BOTH
fixed-share and flat contextual, with the paired-seed 95% upper interval below -1%,
stationary relative degradation upper bound below +1%, and measured CPU <=2 times
flat contextual. Failing these criteria prevents promotion; uncertainty determines
whether the result is inconclusive or not supported. These thresholds precede M4 runs.

Real data: the existing BTC/ETH/SOL cached 2025 and 2026 origin windows, already
inspected and explicitly exploratory. Reuse exactly the four M2 frozen forecasts;
all gates cold-start together at 2025-01-01, same causal context/scaling and delayed
updates. Report all paired seven-day block contrasts and coverage. Optional financial
secondary endpoint uses the same one-week M2 execution/risk sensitivity setup and is
engineering-scale only. Neither this nor inspected cached data is confirmatory evidence.
An unseen final window is reserved separately and remains disabled until a final
candidate, primary endpoints, sample/stopping rules and resource budget are frozen.
