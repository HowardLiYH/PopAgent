# XA5 — separate N-asset solver ADR, design only

**Status: proposed; no solver implementation, benchmark or new portfolio study.**
The five-reference panel exceeds the validated three-asset grid's shape, which
justifies documenting an extension. Data/forecast eligibility does not yet justify
running it. Preserve [portfolio.py](../../trading_agents/v2/portfolio.py) and its
exact reference fixtures. Follow the [account design](CROSS_ASSET_ARCHITECTURE.md).

## Objective and units

Let w∈Rᴺ be signed *reporting-equity-normalized* notionals at one decision, w₀ the
current weights, μ and f∈Rᴺ expected compatible price return and funding payment
per unit signed notional over the **same** horizon, and Σ∈Rᴺˣᴺ the PSD covariance
over that horizon. E₀>0 is a fixed reporting-equity snapshot. λ≥0 is fixed risk
aversion. C is a nonnegative convex trading-cost function of Δw=w−w₀, e.g.
Σᵢcᵢ|Δwᵢ| with cᵢ≥0. Rates, covariance horizon, reporting FX and signed funding
must match; a funding probability or annual rate cannot enter unchanged.

```math
\max_w J(w)=(\mu-f)^\top w-\frac{\lambda}{2}w^\top\Sigma w-C(w-w_0).
```

Positive fᵢ is a long-side payment, so −fᵢwᵢ credits shorts when appropriate.
Do not replace it by −fᵢ|wᵢ|. Funding event expectations require the correct
settlement reference and event schedule, including special cash flows where relevant.
If rates/payoffs depend nonlinearly on the chosen position, this simple formulation
no longer covers them. Quanto/options and unverified account-netting rules are excluded.

The quadratic Hessian is −λΣ, negative semidefinite because Σ is PSD. Linear terms
are both convex and concave; subtracting convex C preserves concavity. Therefore
maximizing J over a convex feasible set is a convex optimization problem (equivalently,
minimize −J). Strictly positive definite risk gives uniqueness when other terms
permit it. PSD is sufficient for convexity, not uniqueness or numerical stability.

## Constraints and account separation

| Constraint | Convex continuous form / limitation |
|---|---|
| Gross and per-asset | ‖w‖₁≤G; |wᵢ|≤uᵢ |
| Net / sector / asset class | L≤Aw≤U; sector gross constraints Σᵢ∈sector|wᵢ|≤G_sector |
| Turnover / liquidity | ‖w−w₀‖₁≤T; |wᵢ−w₀ᵢ|≤vᵢ with conservative known bounds |
| Fixed stress scenarios | sₖᵀw≥−bₖ; FX/depeg and reference-reopen shocks included only with declared units |
| Account collateral | For each j, conservative convex requirement Rⱼ(w, pending)+fee/funding buffers≤eligible account collateral Cⱼ; fixed FX used only for unit conversion |
| Pending fills | Envelope includes intermediate signed exposures and worst-case remaining fills; no collateral release on unconfirmed cancel |

Use a documented convex *upper bound* on account requirements where justified.
Actual tiered/portfolio margin, discontinuous liquidation rules, nonlinear fees,
integer contracts or min-order disjunctions are not automatically convex. A conservative
1x envelope is a simulation assumption, not a claim of exchange accuracy. No optimizer
can pool one account's USDT and another's USDC simply because both convert to USD.

```mermaid
flowchart LR
    Inputs["Compatible forecasts + fresh account vector"] --> Validate["Dimensions / units / PSD / rules"]
    Validate --> Solve["Continuous convex proposal"]
    Solve --> Check["Independent status + residual + objective checks"]
    Check --> Round["Instrument-specific quantity/grid conversion"]
    Round --> Recheck["Independent account / aggregate / pending checks"]
    Recheck --> Admit["Risk admission with expected versions"]
    Validate --> Stop["No new risk on invalid or unknown state"]
    Check --> Stop
    Recheck --> Stop
```

Proposed `SolveRequest` carries instrument/spec IDs, account version vector, horizon,
μ/f/Σ units, E₀, FX snapshots, constraints and solver tolerances. `SolveResult` carries
status, proposal, primal residuals, objective, dual bound/gap when meaningful,
iterations, numerical warnings and reason. It is never an order or authorization.
No new dependency or solver backend is selected/installed under this package.

## Independent mathematical reference cases

These values are synthetic design expectations; they do not certify future code.

1. One asset, C=0, μ=.03, f=.01, λ=2, σ²=.04. Differentiating gives
   J′=.02−.08w, hence w*=.25 when bounds allow it; J=.0025. With cap |w|≤.10,
   w*=.10 and J=.0016. Verify against a fine feasible grid and exact arithmetic.
2. Same case with w₀=0 and C=.01|w|: soft threshold gives
   w*=sign(μ−f) max(|μ−f|−.01,0)/(.08)=.125 and J=.000625.
   If μ−f=.008, the optimum is zero. A short-side case must preserve the funding sign.
3. Three independent assets, Σ=diag(.04,.09,.01), λ=2, μ−f=(.02,−.018,.004),
   C=0: unrestricted w*=(.25,−.10,.20), J=.0038. Gross .55 and net .35;
   choose bounds that admit it, then tighten a bound and check the changed optimum.
   A continuous optimum cannot underperform the feasible old grid under *identical*
   objective/constraints beyond declared numerical tolerance. Equality is not required.
4. Quantity rounding: in case 2, E₀=1,000, price=40, multiplier=1, lot=.1 gives
   q*=3.125→3.1, weight=.124 and J=.00062496. Recompute all constraints after
   rounding. Rounding can increase turnover or violate a net bound; it is not
   universally feasibility-preserving. Do not claim rounded global optimality.
5. Reject Σ with eigenvalue −.01, stale FX, missing account collateral, NaN inputs,
   incompatible horizons, stale expected versions and infeasible constraints.
   Non-unique PSD cases require a deterministic tie rule, not an unsupported unique
   optimum claim. Pending reserve in an insolvent account cannot be offset elsewhere.

For continuous synthetic acceptance, proposed absolute feasibility tolerance is 10⁻⁸
in normalized weights and objective tolerance 10⁻⁸ after scale checks. Exact Decimal
quantity/cash checks remain separate. Tolerances must be verified against the selected
backend and data scale before implementation acceptance; a solver's `optimal_inaccurate`
label is not sufficient. Re-evaluate independently, including matrix symmetry and
PSD tolerance, and retain infeasible/unbounded/failure evidence.

On failure, return no new risk proposal. Revalidate existing positions and known
reduce-only options through independent risk; do not translate a zero-vector fallback
into blind flattening. An unknown state requires reconciliation, not optimization.

## Later bounded profiling proposal

Only after contracts/fixtures and a justified workload pass: local serial 1-, 3-, then
5-instrument decision workloads, same event traces and output hashes, ≤45 minutes,
CPU only and ≤2 GB local evidence. Measure full decision p50/p95/p99 latency, peak
memory, fitting/inference/solver/ledger costs, backlog, replay equality, checkpoint
restore and duplicate-event behavior. Include stale inputs, failed convergence,
partial fills and restart, with exact hardware/versions and frozen deadlines.
Numeric capacity budgets must be proposed before the profiling run, not learned
from its best timing. C0/C1 certification is separate; no C2–C4, Kubernetes, Kafka,
distributed jobs or production claims. XA50–XA51 design complete, implementation deferred.
