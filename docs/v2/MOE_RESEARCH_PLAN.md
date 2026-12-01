# MoE research checkpoint: F0 design, F1 deferred

**Keep conditional computation as an optional research direction; defer F1 execution.**
The existing four financial experts do not establish reliable incremental signal,
and their modest inference cost has not been shown to justify routing overhead.
A genuinely complementary, costly expert pool could change that conclusion. No
MoE implementation, extra experiment, GPU, paid API or population expansion is
started by this design checkpoint. [Liquidation feasibility](L_LIQUIDATION_FEASIBILITY_FULL.md) is a separate question.

## Verified prior work and limits

| Primary source/version | Relevant mechanism | Limit for this project |
|---|---|---|
| Jacobs, Jordan, Nowlan & Hinton, [Adaptive Mixtures of Local Experts](https://www2.bcs.rochester.edu/sites/robbie/jacobs.j.n.h.nc91.pdf), Neural Computation 3(1), 79–87, 1991 | Input-dependent expert responsibilities and specialization | Contextual weighting is established; a two-level factorization is not itself novelty |
| Shazeer et al., [1701.06538v1](https://arxiv.org/html/1701.06538v1), January 23, 2017; ICLR 2017 paper | Noisy top-K gating, conditional expert execution, utilization and systems costs | Neural language/translation experiments do not establish financial skill or speed for small Ridge models |
| Dai et al., [DeepSeekMoE](https://aclanthology.org/2024.acl-long.70/), ACL 2024, 1280–1297, DOI 10.18653/v1/2024.acl-long.70 | Fine-grained segmentation and shared-expert isolation | The financial shared/residual idea below is an adaptation, not a reproduction of transformer feed-forward layers |
| Li, Lin, Duan, Liang & Shroff, [2406.16437v3](https://arxiv.org/html/2406.16437v3), February 19, 2025; arXiv reports ICLR 2025 Spotlight | MoE specialization and forgetting under structured overparameterized linear tasks; eventual router stopping | The theory assumes a specific recurring task distribution and feature signal; its convergence/forgetting guarantees do not transfer to market time series |
| Bousquet & Warmuth, [MPP](https://www.jmlr.org/papers/v3/bousquet02b.html), JMLR 3, 363–396, 2002 | Reusing past weighting posteriors when experts recur | A dense recurring-expert control, not pre-inference routing or parameter retention |

The Li et al. theoretical construction draws tasks from a finite pool, uses
s<d linear-regression samples, a task-specific signal among otherwise Gaussian
features, and noiseless targets Xᵀw under stated scale assumptions. Its expert/router
training and stopping rule are materially different from delayed market forecasting.
We checked the arXiv version/full text and conference-paper search record; OpenReview
forum pages returned a browser-verification page. Jacobs et al. was checked against
the authors' paper copy and Hinton's publication listing; its publisher DOI endpoint
returned 403. No universal router-freezing rule
or “more experts always improves learning” conclusion is warranted.

## Four separate decisions

| Decision | Existing code / evidence | Status |
|---|---|---|
| Aggregate compatible forecasts already computed | `learning.py`, `hierarchy.py`, new `mpp.py` | Implemented experimental controls; no robust financial promotion |
| Choose experts before costly inference | `competence.py` archive uses already-computed generator predictions | Future mechanism; current masks do not measure avoided inference |
| Choose parameters/experts to train | Prior parameter/replay/transfer experiments; `experts.py` frozen cached fits | Selective training/GAUSE allocation deferred |
| Admit, grow, retire or archive model populations | Fixed-registry reversible archive; no justified dynamic population | Deferred |

The source audit covered learning, competence/archive, fixed fitted experts,
synthetic generation and forecast contracts. M4 was dense aggregation; M5 competence
memory reweighted fixed forecasts. Their negative results do not test genuine
shared-specialist conditional computation. Conversely, relabeling their masks as
sparse neural inference would not supply a new mechanism or compute evidence.

## One conditional future hypothesis

If expensive complementary predictors can be justified, propose one CPU study of
**a shared predictor plus one routed residual specialist** against matched controls.
Use six small experts total (one shared plus five specialists), with K=1 fixed in
advance. No top-K sweep. Frozen pretrained experts keep this an aggregation/inference
question; selective parameter updates and new population members remain out of scope.

Let x_t contain only inputs actually available before decision t. A cheap router
chooses S_t before any specialist-specific expensive feature/model computation:

```
S_t = top1(score_i(x_t), eligible specialists)
yhat_t = f_shared(x_t) + sum_(i in S_t) a_i(x_t) * g_i(x_t)
```

Here g_i predicts a residual, trained on **prequential or time-ordered out-of-fold** shared-model
errors, using only earlier training observations in each fold, not in-sample errors from a shared model fitted on the same targets. For
K=1 the selected a_i is one. A normalized shared-plus-specialist mixture is a
separate control; it is not algebraically the same as adding residual predictions.
Compatible targets/units/horizons remain mandatory. Do not combine liquidation
probabilities, funding charges and return forecasts as if they were one quantity.

```mermaid
flowchart LR
    Input["Available common inputs"] --> Router["Cheap eligibility + router"]
    Input --> Shared["Shared predictor"]
    Router --> Select["Choose K before specialist work"]
    Select --> Specialist["Compute selected features + residual expert"]
    Shared --> Combine["Compatible prediction / abstention"]
    Specialist --> Combine
    Combine --> Risk["Mandatory independent risk gate"]
    Combine --> Mature["Mature labels"]
    Mature --> Observed["Only executed expert losses observed"]
```

With no eligible specialist use the shared predictor; with no valid shared predictor,
abstain unless a separately validated compatible fallback is specified. Existing
risk admission is never bypassed by a router confidence score.

## Design conditions before any F1 approval

A candidate would need a common-signal/complementary-specialist generator and
redundant, stationary, rare, abrupt, recurring, irrelevant/remapped-context and
missing-expert protections. Include truly measured cost differences: do not add
sleep loops or call synthetic operation counters real CPU savings. Training and
inference feature sets, total capacity, fit opportunities and search budget must be
matched or their unavoidable differences stated explicitly.

Required controls: dense fixed-share and contextual with full information; MPP when
recurrence is the question; random/round-robin K; simple observed-past-loss K;
sparse without shared; and shared-plus-sparse. The dense controls have more observed
losses, so also compare deployable sparse policies with the same observation and
active-call budgets. A shared/residual model must not get extra training data or
parameters absent from controls. Shadow calls count as execution and consume budget.

Only predictions actually computed can be scored when their labels mature.
Unexecuted losses stay unobserved. The old missing-mixture-loss proxy is prohibited
as purported feedback here. Deterministic top-K supplies no counterfactual support.
If a future study uses exploration/IPS, freeze stochastic inclusion probabilities,
log them, require positive support for evaluated actions and bound/check variance;
no unbiasedness claim without those assumptions. No IPS method is selected here.

A possible single go/no-go decision is at least 20% lower **total** CPU than the dense
control with upper relative-MSE bound below +1%, plus no degradation against the
budget-matched simple router beyond a prespecified margin. These are proposed
thresholds, not accepted or powered gates. Include input/features, routing, expert
calls, feedback, logging, shadow evaluation, memory, wall time and training costs.
Report rare-condition counts and effective seed clusters; freeze the appropriate
all-must-pass/multiple-comparison rule before primary outcomes.

A later proposal should start with at most eight design seeds and propose at most
24 independent primary seed clusters across eight fixed scenarios, <=45 minutes
CPU-only wall time and <=2 GB complete local evidence. These are ceilings to review,
not an approved experiment or justified sample size. Design-only paired variance
and cost profiling must show that the final bounded sample can answer the stated
trade-off; otherwise defer without opening primary seeds. No seed reservation,
training, profiling or primary run has been executed for F1 in this package.

## Why defer now

[Package E](EXPERT_QUALITY_DIAGNOSTIC.md) establishes neither a profitable real-data specialist population nor
stable conditional competence for the four cached experts. [Package C](M5_MPP_REPORT.md)
found no clear development-sample separation between memory and uniform-past MPP
(+0.065% MSE, descriptive CI −1.794% to +1.820%), with MPP cheaper in that benchmark.
Its primary was stopped as underpowered, so this is not confirmation or equivalence.
MPP belongs among future dense recurrence controls; it supplies no sparse-inference
result and does not reopen rejected memory tuning. No real specialist inference bottleneck or
informative sparse-feedback study has yet been demonstrated. The cost break-even
condition is simply that avoided feature/expert computation must exceed routing,
extra bookkeeping and any shadow-call cost; those quantities are currently unknown.

Thus F0 is complete as a mechanism/literature boundary and conditional design;
**F1 is deferred pending an explicitly reviewed, informative proposal.** No direct
financial integration follows from synthetic success. If a future approved single
study fails, archive and stop; if it passes, return for a new decision. Training
allocation, fine-grained expansion, GAUSE, dynamic populations and scale remain
optional later work, not dependencies of liquidation research.
