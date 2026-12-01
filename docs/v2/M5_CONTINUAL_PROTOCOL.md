# M5 continual-learning protocol v1 — before evaluation

No mechanism in this protocol is presumed beneficial. Fixed-share is the common
aggregation baseline because it was the strongest required simple control in the
frozen M4 synthetic benchmark. This does not make it a validated trading strategy.
All experiments use four-hour delayed outcomes, strict-before maturity, unique
prediction/evidence IDs and untruncated MSE for evaluation. Real-market confirmation
remains disabled; a synthetic result cannot certify recurring market regimes.

## A. Competence memory and reversible archive

Run ID `m5-routing-001`: the eight existing synthetic families, fresh seeds
6100–6111, 512 hourly decisions, test origins 128–511. Reuse the existing six
fixed specialist forecasts and observable contexts, with latent regimes available
only to evaluation. There are no model-parameter updates in this experiment.

Memory keys are `(target_id, horizon_seconds, context_version, context_bin,
expert_id, expert_version)`. The fixed causal context bin is the pair of indicators
`context[1] > 0` and `context[2] > .5`; no true regime or evaluation label enters it.
For every actually computed and mature expert forecast, store provenance IDs,
scaled clipped squared loss (scale .0004, cap 1), weighted count, squared-weight
count, loss sum and squared-loss sum. Decay .995 per observation of the relevant
bin; global statistics decay for every observed label. Effective sample count is
`mass**2 / squared_weight_mass`; variance is a descriptive weighted loss variance,
not a confidence bound valid under arbitrary dependence.

The contextual competence estimate shrinks the local mean toward the global mean
with prior mass 20. Subtract this estimate from the fixed-share log weights before
normalizing eligible forecasts. Cold-start bins fall back to global competence;
unobserved global experts are equal-prior. Keep all observed evidence, not winners.
Compare full-registry fixed-share, rolling, discounted, contextual, and memory gates
with the same six forecast observations and delayed update opportunities.

All routing methods share a six-expert warm-up through origin 127. Training-selected
pruning uses only origins 0–91, whose labels mature before the validation boundary.
The inference budget below applies from test origin 128; report warm-up and test
costs separately. No pruning selection uses test outcomes.

The synthetic stream precomputes specialist values. An inference job here means an
allowed forecast observation, not measured production model-inference latency.
Report observation budgets and gate CPU separately; no hardware savings claim
follows from fewer observations in this generator.

Archive comparisons allow three active experts and one additional dormant shadow
forecast per clock. A shadow forecast can update competence after maturity but
never contributes to that clock's aggregate prediction. Uncomputed dormant experts
receive no observed loss. Count every active/shadow inference. Controls: permanently
fixed first three; training-selected permanent pruning; seeded random active three;
round-robin active three. All use the same four-inference ceiling where at least
four experts are available. Full registry is an explicitly higher-compute reference.

Archive selection uses the lowest past global loss, or contextual shrunk loss in
the memory+archive combination. Equal-score ties rotate deterministically. One
remaining dormant expert is shadow-scored round-robin; preserve immutable version
snapshots and evidence on dormancy/reactivation. These are frozen-model archives,
not proof that learned model parameters resist forgetting. Record all transitions,
active/shadow masks, losses and compute. Missing source forecasts remain missing.

Endpoints: test/recurrence MSE, censored recovery and two-switch comparator regret
as in M3, utilization, observed feedback counts, memory size and process CPU.
Compare memory alone, archive alone and their combination; no transfer is mixed
into this routing experiment.

## B. Actual parameter adaptation and retention

Run ID `m5-parameters-001`: seeds 7100–7111, length 512, four families `stationary`,
`aba`, `abc`, `no_context`. Regime A occupies 0–169, B 170–339, then A (or novel C)
340–511. Stationary remains A; no_context uses the ABA target with irrelevant noisy
context. Features are `[1, x1, x2]` with independent standard-normal x values.
Return-like outcomes are `.01 * (x @ beta + Normal(0,.2))`, with
`beta_A=[0,1,0]`, `beta_B=[0,-1,.8]`, `beta_C=[0,0,-1]`. Observable scalar context
has means −1/+1/0 and noise standard deviation .6; no_context uses independent
standard-normal context. The learner sees only the observed context, not beta/regime.

Initial training origins 0–95; origins 96–123 are a past protected validation
buffer for transfer only, excluded from fitting. Origins 124–127 are unused.
Evaluation begins at 128. At each fourth newly mature evaluation observation,
fit a three-parameter Ridge model (penalty 1, including intercept) to exactly
32 eligible rows. Fit targets in units of .01 return. All adaptive methods use
the same refit opportunities; record actual rows, solve counts, CPU and storage.

Controls: frozen initial parameters; ordinary rolling 32-row refits; replay with
16 most recent plus 16 seeded uniformly sampled older eligible rows; and a two-bin
context checkpoint bank (`context > 0`). The bank refits only the currently
observed bin, using its most recent rows and filling any shortage from other past
training rows, without duplicating observations. Unseen bins use initial parameters
until updated. Each method starts from the identical 96-row fit. Bank capacity is
larger and explicitly reported, not called an identical-parameter comparison.

Evaluate prequential MSE, post-return-A loss, and retention on a fixed 256-row
noise-free A probe (separate seed `seed+90000`) before and after B adaptation.
Probe labels are evaluation-only and never used for fitting, routing or transfer
acceptance. The parameter experiment can measure forgetting because coefficients
actually change. It is not a neural-network benchmark or an implementation of EWC.

## C. Compatible, validation-gated transfer

Run ID `m5-transfer-001`, on the same parameter streams with a separately recorded
analysis. Two fixed attempt origins, 192 and 384. Transfer only between compatible
three-coefficient models with the same feature/target/unit signature. Fit recipient
and donor snapshots from up to 32 already mature rows in the current and opposite
observable context bins; require at least 16 each. If insufficient, log a rejected
attempt. No tensor-shape or feature-semantic mismatch is allowed.

Controls are no transfer, unconditional copying, and .8 recipient + .2 donor
partial pooling. A gated candidate is that same partial-pooling proposal. Score
the frozen recipient/candidate on the next 32 precommitted predictions, waiting
for all labels to mature. Accept only if candidate MSE is at least 1% lower and
its MSE on the past protected validation buffer is at most 1% worse. Preserve the
recipient checkpoint; rejection restores it exactly. No fitting on those future
validation labels. Record accepted and rejected attempts and every comparison.

After the validation decision, compare all frozen choices on the next 32 origins.
This subsequent segment is the evaluation window, separate from the selection
window. The same fixed two-attempt budget applies to controls. Log negative
transfer, accepted-candidate degradation and rollback. These isolated transfer
trials do not automatically enable transfer in the running portfolio.

## Inference and decisions

Use 2,000 paired seed-cluster resamples (seed 20261203), with families kept together
within each seed. All per-family contrasts are descriptive. For each component,
promotion requires at least 1% lower primary recurrent MSE than each required
matched control, with 95% upper relative-difference bound below −1%, stationary
degradation upper bound below +1%, and CPU no more than 2× its matched control.
Memory compares with fixed-share and discounted; archive compares with random and
round-robin under the same active/shadow budget, and must not degrade full-registry
MSE by more than 1%. Parameter bank compares with rolling and replay. Transfer
compares with no transfer and partial pooling on the subsequent evaluation windows;
protected-validation acceptance is not itself evidence of generalization.

If any rule is not met, retain the simpler control and report negative/inconclusive
findings. Report all fixed comparisons and missing/insufficient cases. Do not select
new settings from these tests. Combinations involving transfer require individually
supported components and a new protocol; no such combination is assumed here.
Optional dynamic candidate generation remains deferred. No external data/API cost
or new collector/service is required for these synthetic studies.

## Pre-outcome endpoint clarification (Stage 11)

No primary seeds have been evaluated. Routing primary recurrence MSE uses the M3
definition (regime A among origins 128–511), macro-averaged across the seven
nonstationary families; stationary is its separate protected comparison. Parameter
retention primary MSE is origins 340–511 in ABA and no-context families; ABC tests
novelty separately. Transfer recurrence primary MSE is the second attempt's
post-selection window in ABA and no-context; all attempts/families are also
reported. Seed-cluster resampling keeps the specified families paired. CPU ratios
include the implemented component work on all cases, with shared generation and
evaluation excluded and warm-up/test costs separated. The bank refits the bin of
the latest newly mature observation; current unlabeled outcomes are never used.
