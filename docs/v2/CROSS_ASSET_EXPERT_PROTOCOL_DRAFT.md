# XA4 — native trade-variance study draft

**DRAFT / NOT RUNNABLE. No fit, feature search or efficacy evaluation is authorized
or executed.** One primary question is proposed; a basis/mean-return study is not
added while its reference inputs are unresolved. [Feasibility](CROSS_ASSET_DATA_FEASIBILITY.md)
establishes only one day of native bars. That supports this draft, not a powered study.

## Decision and target

Question: does a fixed cross-asset volatility context improve **next-day native
trade-price variance** forecasting beyond a matched-capacity own-history control?
A positive result would justify investigating risk information in these markets.
It would not establish directional alpha, mark-price risk, executable PnL, liquidation
risk or the value of a portfolio optimizer.

Candidate universe is the five exact Binance IDs in the disabled
[panel](../../artifacts/v2/xa-feasibility-001/candidate_panel.json). The first study
requires all five to pass source/target eligibility. Do not replace a failing asset
after seeing losses; revise the design and obtain approval before fitting if needed.

At daily decision t, define the subsequent 24 hourly native trade-price log returns
from exact closes P_a,t+h for asset a. The target is

```math
y_{a,t}=\sum_{h=1}^{24}\left[\log(P_{a,t+h}/P_{a,t+h-1})\right]^2.
```

It is nonnegative, in squared log-return units, and uses 25 boundary prices. The
one-day schema sample alone is not a complete target panel. No annualization or
cash-reference substitution. All endpoints must exist; missing and no-trade hours
are recorded separately and are not forward-filled into zero risk. This is a
coarse trade-price variability measure, subject to illiquidity and microstructure;
call it neither continuous integrated variance nor exchange mark variance.

The prediction h_a,t is positive. Use the QLIKE-equivalent score

```math
L(h,y)=\log h+y/h,\qquad
\frac{d}{dh}E[L(h,y)\mid\mathcal I_t]
=\frac{h-E[y\mid\mathcal I_t]}{h^2}.
```

Thus the expected score is minimized by the conditional mean of y when it is positive.
Zero observed y is allowed; require a fixed positive forecast floor 10⁻¹², recorded
as a numerical convention. Do not take log(y) without a defined zero treatment.
Loss *differences* are meaningful and invariant to a common positive rescaling of
y and h; percentage changes in possibly negative average log scores are not.

## Information, timing and fitting budget

Every feature and training label needs exact source-version availability and a
completed processing time strictly before t. Decisions are proposed at 00:00 UTC;
features use the latest fully eligible prior days, not an unfinished bar. A historical
archive's next-day schedule is insufficient to certify intraday real-time access.
Before execution choose and justify either a delayed archive-based information set
or an independently evidenced historical live feed. If only a hypothetical historical
latency assumption is available, label the study retrospective and stress the frozen
assumption; it cannot be promoted as an observed receipt-time forecast.

Proposed model family: small pooled log-link variance regression, h=exp(xᵀβ), fitted
by average L(h,y) plus a fixed L2 penalty 0.5‖β‖² on non-intercept coefficients.
This directly models the variance mean; exponentiating a fitted log-target without
correction would instead target a different quantity. Standardize predictors using
training-only means/scales; zero-scale features receive a fixed zero encoding and mask.
Clip numerical linear predictors to [−27.6310211159, 10] for reported forecasts;
record clipping rates and reject a numerically dominated study before primary release.

Freeze one candidate/control pair with equal added feature count:

| Component | Candidate and matched control |
|---|---|
| Common inputs | Own eligible 1-, 5-, 22-day realized-variance summaries, fixed asset indicators and UTC day-of-week indicators |
| Four added candidate columns | Mean log variance of the *other* eligible assets over 1, 5 and 22 days, plus cross-asset dispersion of 1-day log variance |
| Four added control columns | Own log variance at fixed additional lags 2, 3, 4 and 6 days |
| Normalization | Same fixed 10⁻¹² feature floor and train-only per-asset transforms; moments available before each fit |
| Fits/refits | Expanding past-only weekly refit; same solver, penalty, convergence rule and ≤200 iterations per fit; no hyperparameter grid |
| Data/search | Identical eligible decision/target masks; one feature-group proposal, no asset/horizon/feature sweep |
| Compute cap to freeze before approval | CPU only; ≤45 minutes per design execution phase, ≤2 GB complete local evidence; a runtime overrun stops without simplification selected on outcomes |

The extra own lags are a capacity control, not proof the models have identical
effective complexity. Report effective degrees of freedom, optimizer convergence,
parameter count and total training/inference cost later. Asset-specific fits, pooled
shared-only, pooled+asset-indicator and fixed EWMA/HAR-style controls are prespecified
diagnostics/benchmarks. They do not create a post-hoc winner search. EWMA proposed
daily decay is 0.94; initialize only from eligible training variance. All diagnostics
use the same labels; changed information/compute budgets must be disclosed.

Corporate-action or contract-regime changes can create native price jumps. Do not
adjust native prices with cash-stock split factors. Include a frozen venue-event
mask based on notices known at the decision, and report exclusions and residual
event exposure. If exact rules are unavailable, the affected days/assets fail
eligibility. This is another reason the current panel is not execution-ready.

## Chronological design and confirmation boundary

Possible development envelope is April 7–November 30, 2026, **subject to actual
coverage and eligibility**. All of it is development/inspection territory, including
the October 1 schema day; no part is claimed untouched. Require at least 60 eligible
daily decisions for initial fitting after 22-day feature warm-up, then successive
28-day validation blocks. Purge any training label whose closed outcome interval
touches a validation start, and exclude labels not mature at fit time. Apply a
24-hour boundary embargo; the final start/end/maturity convention must be frozen.
No random row-level split or cross-asset mixing across the time boundary.

Independent confirmation dates, allowed training history, information-lag contract,
exact missing/event masks and source hashes remain **UNSET**. These are blocking
fields, not discretion for a runner. Propose an unused future period only after
design precision supports it, with separate human authorization. The existing
January–March 2027 reservation stays disabled; this draft creates no reservation
and does not consume it. MPP primary seeds 9400–9411 remain untouched.

## Precision and the single promotion decision

For each common eligible date, average candidate-minus-control loss across the
five assets with equal fixed weights. Let Δ be the mean of those date-level
differences. The proposed meaningful boundary is Δ<−0.01 natural-log score units;
this is a scientific design choice, not a proven economic value. Do not divide it
by an arbitrary negative baseline loss. Freeze this threshold with justification
before the next approved design calculation.

Plan power using only development paired losses, resampling whole date blocks
across every asset together. Compare 7-, 14- and 28-day blocks and drift sensitivity;
use the most conservative justified planning result. One sampled date cannot supply
these variances. A rough independent-block approximation for true Δ=−0.02 is

```math
n_{blocks}\gtrsim\left[(z_{0.95}+z_{0.80})s_{block}/0.01\right]^2.
```

This is a planning approximation, not a computed sample requirement; dependence,
finite-block inference and joint protections need simulated operating-characteristic
checks. **Require ≥80% power for the full decision**, not just one marginal test.
If no feasible unused sample meets it within budget, stop as underpowered before
opening primary outcomes. No outcome-driven enlargement or threshold relaxation.

Proposed all-must-pass decision:

1. One-sided 95% upper bound for Δ is below −0.01 against the matched-capacity control.
2. Upper loss-difference bounds versus prespecified EWMA and HAR-style controls are
   below +0.01, and each asset's candidate/control bound is below +0.02.
3. Source/timing/numerical eligibility and declared budget protections all pass.

This conjunctive promotion uses intersection-union logic: every component must pass
its level-0.05 test to claim the combined result. Do not label every benchmark or
asset an independent confirmed superiority. If a later proposal instead claims
several separate superiority discoveries, freeze that family and use Holm (or a
justified alternative) before primary outcomes. Rare/session slices remain descriptive
unless separately powered; zero observations is unknown, not a passed protection.

Report confidence intervals, date/block counts, attrition, missingness, conditional
competence and all controls, including failures. Forecast diversity alone is not
incremental skill; residual correlation partly reflects a shared target. Separate
risk scoring from directional returns and subsequent portfolio utility. A portfolio
study needs its own cost/risk-matched protocol and verified accounting/execution.

**XA40–XA44 design draft complete; scientific go/no-go remains UNKNOWN.** No results
or numerical power are invented. Implementation/fit approval requires the unset
source/timing/sample/confirmation fields and an informative design to be resolved.
