# XA6 — cross-asset shared/specialist extension

**Design only; F1 remains deferred.** Preserve the original
[MoE plan and verified literature map](MOE_RESEARCH_PLAN.md) byte-for-byte. Current
cross-asset evidence verifies product identities and one-day price schemas, not
complementary experts, predictive transfer or an inference bottleneck. More asset
classes do not repair the negative M4/M5/M7 results automatically.

## Two distinct future hypotheses

An **accuracy/transfer** hypothesis can be useful even when inference is cheap:
does sharing compatible target information across eligible assets improve a fixed
forecast beyond matched-capacity pooled and asset-specific controls? A **resource**
hypothesis instead needs measured costly computation and asks whether pre-inference
selection saves total resources while preserving declared accuracy/protections.
Choose one primary objective in a separately approved protocol. Do not claim CPU
savings from the tiny regressions proposed in the [risk draft](CROSS_ASSET_EXPERT_PROTOCOL_DRAFT.md).

Asset class (crypto/equity/ETF/index/metals/energy) and information domain
(price/positioning/microstructure/liquidation/options/cross-market) are separate
metadata axes. They can motivate priors or eligibility, not a compulsory product
of experts. Unsupported domains remain disabled. Class diversification is not
algorithmic skill and is not counted as evidence of conditional competence.

## Shared and residual predictions

For a compatible scalar target on asset a, the conceptual prediction is

```math
\widehat y_{a,t}=f_{shared}(x_{a,t})+g_{s(a,t)}(x_{a,t}).
```

The shared function can condition on asset identity/class and causal state, so it
need not output an identical forecast for all assets. A residual specialist is
trained against **past-only prequential shared predictions**, not residuals of a
shared fit that saw those same labels. Generate each training residual before
fitting on its target; retain fold/fit/version hashes. Positive variance targets
need a compatible positive-link construction (e.g. additive correction in a
declared log-mean link); simply adding an unconstrained signed residual can produce
an invalid variance. That link and loss must be fixed before a risk-specialist study.

Required comparison ladder: independent asset-specific models; pooled model;
pooled model plus class/asset indicators; dense shared+specialist; sparse
shared+specialist. Include a matched-capacity shared-only model. Match allowed
information, total/trainable parameters, fit opportunities, search and inference
budgets or disclose the precise difference. Distinct own-history vs cross-asset
feature value should be established before attributing a gain to a router.

## Real conditional execution and feedback

```mermaid
flowchart TD
    Cheap["Causal cheap common inputs + eligibility"] --> Shared["Shared prediction"]
    Cheap --> Router["Select before costly features or models"]
    Router --> Chosen["Compute selected specialist inputs + inference"]
    Shared --> Output["Valid compatible output or abstention"]
    Chosen --> Output
    Output --> Mature["Wait for mature target"]
    Mature --> Loss["Score executed predictions only"]
    Loss --> Update["Budgeted learning / observed feedback"]
    Update --> Router
```

Post-hoc masks over precomputed forecasts do not save inference. Log inclusion
decisions before specialist-specific computation, causal router features, all calls,
timeouts and fallback. Charge shared/router/feature/model/training/evidence/shadow
costs and wall time, not just selected model calls. Shadow evaluation consumes both
compute and observations. Cheap common features cannot include work whose avoidance
is being claimed. No artificial sleeps to manufacture a costly expert.

Sparse policies see only actually computed mature losses. Uncomputed losses are
unobserved, not mixture-loss proxies. Compare simple observed-past-loss K=1 and
random/round-robin K=1 at the same observation budget. Dense/full-information
controls must be labeled. Stochastic exploration/IPS would require logged inclusion
probabilities, positive support, causal sampling and variance control; deterministic
top-1 offers no unbiased counterfactual-loss guarantee. No exploration algorithm or
large top-K sweep is approved here.

## Forgetting, protections and research gates

Selection forgetting (router loses a useful specialist), parameter forgetting
(specialist weights degrade) and population removal are distinct interventions.
If recurrence is the future question, compare ordinary refits/replay, fixed-share,
MPP, a global fallback and protected-regime outcomes under equal budgets. Include
rare assets, missing/stale inputs, irrelevant/noisy/remapped context and structural
rule changes. Do not reuse MPP's untouched primary seeds or revive rejected memory
variants merely by adding class labels.

For an accuracy study require an eligible target, complementary-information premise,
meaningful score boundary and full-decision power. For a resource study additionally
measure actual workload first. The earlier possible 20% total-CPU reduction and
accuracy noninferiority margins remain **proposals**, not accepted/powered gates.
An accuracy gain is not a resource gain, and synthetic resource success is not
financial skill. Freeze one hypothesis, controls, protections, sample/budgets and
error rule before primary outcomes; defer if informative precision is infeasible.

The established literature already covers shared experts, specialization and sparse
routing; no novelty claim is made for those components. Financial application does
not inherit the continual-learning paper's assumptions/guarantees. No neural network,
GPU/cloud/API spend, GAUSE dependency, population growth or F1 execution occurs.
XA60–XA64 design complete; the original F1 decision remains unchanged.
