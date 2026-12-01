# One bounded MPP control: pre-outcome protocol

Primary identity `m5-mpp-control-001`; design `m5-mpp-design-001`.
Package C only. Frozen before design outputs; code, this protocol, seeds, source
hashes, design precision and runner validation must be on GitHub before primary.
No memory candidate changes, real data, portfolio run or hyperparameter search.

## Mathematical adaptation

For n experts, w_t is the prior probability vector before matured update t, and
ell_t its existing vector of scaled/clipped losses. t counts successful updates,
not prediction timestamps; labels mature strictly before the processing clock.
Let v_0=(1/n,...,1/n) and v_t=softmax(log(w_t)-eta*ell_t). Then

```
w_(t+1) = (1-alpha)*v_t + alpha * sum_(q=0)^(t-1) p_t(q)*v_q
```

`fs_start`: p_t(0)=1. `uniform_past`: p_t(q)=1/t.
`decaying_past`: p_t(q)=1/((t-q)*H_t), H_t=sum_(j=1)^t 1/j.
All p sum to one; v_t is stored immutably before it becomes eligible at the NEXT
update. At t=1 all variants mix with v_0. eta=0.8, alpha=0.02, scale=0.0004,
clip=1; no parameter selection. Keep the existing smallest-positive-normal floor
before storing finite log weights. Independent scalar reference tolerance 1e-12.

The separate MPPAggregator reuses the existing equal-mode loss/identity validation
but changes no OnlineAggregator or memory behavior. Forecast-time masks renormalize
available experts. All-missing predictions are zero with zero active weights;
feedback still advances the update clock, using the original mixture-loss proxy.
Missing-expert losses are proxies, not observed counterfactuals. Fully available
families and missing family are reported separately. This is not sparse feedback.

Uniform's running-sum arithmetic is O(n) per update, but this audited implementation
retains all posterior tuples: O(n*t) storage. Exact decaying uses O(n*t) time per
update, O(n*T^2) total, O(n*T) retained history, plus its conversion temporary.
No truncation/bounded-history approximation. fs_start is a reference-test variant;
primary conventional fixed-share is the untouched OnlineAggregator.

## Frozen sample and methods

Eight existing FAMILIES, all 512 origins with 128 warmup, four-hour feedback delay.
Design seeds 9300–9311; primary 9400–9411. All families/conditions from one seed are
a paired cluster. Existing generator and clean/noisy/irrelevant/remapped transforms
are unchanged; remapping flips the two context coordinates after origin 256.
Registry checks cover published run configurations/metrics, runner literals,
testing seeds and known derived offsets. No overlap with prior evaluation seeds;
primary must remain unread until the published design gate passes.

Methods: conventional fixed-share, discounted, exact uniform-past MPP, exact
inverse-age-past MPP, fixed Stage 21 FastMemoryAggregator, and existing contextual
control (descriptive). Fixed memory settings, source hashes and model registry are
frozen. Contextual and memory see causal context; MPP/FS/discounted do not use it.
This information-budget difference is reported, not hidden as an architecture gain.

Primary raw MSE: preserve M3/M5's declared recurrence mask, regime A among origins
128–511, macro-average across all seven nonstationary families within each seed.
This historical mask includes the post-warmup initial A segment in some families;
it is not a pure return-after-switch-only estimand. Stationary remains separate.
Latent regime is an evaluation mask only and never enters a learner.

## Decisions and uncertainty

Use BOTH MPP controls, not test-set selection. Memory must have upper 95% paired
percentile relative-MSE interval below -1% against each on clean recurrence.
Relative effect is 100*(mean memory seed MSE / mean control seed MSE - 1), not a
mean of per-row relative errors. Bootstrap 2,000 seed-cluster draws, seed 2026120102;
retain all families/conditions/methods together. All contrasts and family summaries
are reported. The all-must-pass decision is intersection-union; individual bounds
are not a simultaneous confidence band. Per-family/contextual contrasts are
exploratory, with no winner selection or additional superiority claims.

The 1% margin is a minimum synthetic effect beyond numerical equivalence, not an
economic profitability threshold. Planning alternative is a 2% true improvement
(ratio .98), one percentage point beyond the .99 decision boundary. Claiming 80%
power at the -1% null boundary would be incorrect.

Before primary, estimate paired ratio uncertainty using ONLY the 12 design seeds:
for per-seed a,b and r=mean(a)/mean(b), influence z=(a-r*b)/mean(b); let s be its
sample standard deviation. Approximate SE at N=12 is s/sqrt(12). Use a fixed 1.5*s
inflation for small-design variance uncertainty (a conservative planning scenario,
not a proven variance confidence bound). A normal upper 97.5% bound gives power
Phi(0.01/SE - 1.959964). Require at least 90% marginal power for EACH MPP contrast;
by the union bound this targets at least 80% joint power under the assumed pair of
2% improvements, without assuming independent comparisons. Report uninflated and
inflated approximations, estimated required N and MDE. Small-n bootstrap coverage,
normal/delta-method approximation and design-to-primary transport are limitations.
Do not use the observed design effect as the assumed true effect to rescue power.
If either inflated planning power is below 90%, do not run primary: classify
UNDERPOWERED / INCONCLUSIVE, report the implied revised bounded count and request
approval before any expansion. There is no automatic seed increase or rerun.

Retain all 16 Stage 21 accuracy protections: memory vs FS and discounted, all four
context conditions, stationary all-origin test MSE upper ratio <1.01 and recurrence
upper ratio <1.01 except clean recurrence requires <.99. Original gates/results
remain rejected even if this new comparison happens to pass. Also report MPP
stationary/remapped relative losses; no omission of earlier failure conditions.
No simultaneous/joint 80% power claim for all protections or resource endpoints.

Resources: original component CPU cap upper paired ratio <=2 vs BOTH FS/discounted,
using common timing definitions and matched seeds. Report end-to-end CPU/wall,
construction, prediction, update/drain, snapshot/hash, scoring, serialization/write,
actual bytes, retained posterior/history memory and a clearly separate instrumented
Python allocation peak. Normal timing repeats=3, deterministic method rotation;
median per episode. A full generator/forecast-contract cost is charged to each
method's end-to-end total even when common immutable inputs are shared. Component
cost excludes that common generation, scoring and file I/O, matching old gate intent.
No claim of inference savings: synthetic specialist forecasts are precomputed,
with construction cost measured and charged. Instrumented memory probes use only
first design seed/abrupt/clean and are not mixed into normal timing ratios.

## Bounds, evidence and stopping

Per phase: 384 cases x 6 methods x 3 timing repeats = 6,912 complete method episodes.
Design additionally has six instrumented memory probes. CPU-only single BLAS thread,
45-minute wall cap per phase, 2 GB local compressed evidence cap and minimum 5 GB
free disk; stop and preserve partial evidence on exceeded bounds or failed identities.
Each case keeps all first-repeat prediction/weight traces, immutable synthetic inputs,
output hashes and ALL timing repetitions locally; no losing trial suppression.
Compact complete per-case summaries/manifest in Git <=1 MB/file and <=5 MB/run;
complete local archive with SHA-256/inventory/restore verification, no raw bundle push.
No external service/data cost, network disabled inside runner.

Before design: exact arithmetic, alpha=0/1, first step, masks/all-missing, identical/
extreme, fixed-share equivalence, late/duplicate feedback, JSON checkpoint restart,
future-label invariance and independent runner metric checks. Before primary:
published code/protocol/seeds/design gate and source identities; no code semantic
change after design without explicitly invalidating the preregistration. Primary
CLI must fail closed on missing/failed gate or manifest/source mismatch.

If informative primary fails meaningful superiority, close this competence-memory
line for this roadmap cycle. A wide/inconclusive interval is not equivalence or
permanent impossibility. If it passes, report all protections/cost and stop; no
promotion, financial integration, tuning or follow-up is authorized. If planning
fails, stop before primary and continue only unrelated authorized packages.
