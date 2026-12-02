# Four-slide content and speaking notes

## Slide 1 — Prediction is only the first step

- Question: does learned specialization add risk-decision value beyond conventional predictors?
- Diagram: inputs → shared/specialist forecast → covariance → constraints → fills/funding → equity.
- Separate information sharing, routing and decision quality.

**Speaker notes (45–60 seconds).** Explain why variance prediction does not predict return direction. State the narrow empirical contribution early. Cite existing residual MoE and forecast-to-portfolio work instead of claiming the combination is new. The six domain interfaces are extensible; only observed, eligible inputs justify empirical claims.

## Slide 2 — The trainable model and two evaluators

- Shared HAR plus three independently parameterized bounded residual heads; softmax context gate.
- B4 has 43 correction parameters, MR-S42; uniform B5 has 12.
- Fixed basket: h=b′Σb, s(h)=min(.75,τ/√h), τ=.10/√365.
- Excess proxy loss: J(s(h);y)−min_s J(s;y). Separate operational inverse-volatility allocation.

**Speaker notes (60–75 seconds).** Point to the router gradient `(1−y/v) g_j(ρ_j−δ)c̃`. Explain that shared predictions for residual training are chronological OOF. Derive the scalar minimizer by differentiation, then check the cap. The hindsight y enters evaluation only. Dense training and genuine top-1 inference are distinct; no MPC is implemented.

## Slide 3 — Strong controls change the conclusion

- Synthetic: learning on separable regimes; top-1 accuracy loss and recurrence harm retained.
- PC:364 joint dates in2025; primary effect−.000668,95%CI[−.003251,+.001852].
- Pooled HAR wins the descriptive basket diagnostic; no forecast cap binds.
- All 12 risky account paths lose money; MR-S 9803.37 USDT, B4 9820.33 at base costs.

**Speaker notes (60–75 seconds).** Do not call the interval evidence of equality. Show the all-model plot and explain that MR-S's lowest marginal point loss on this subset does not carry through to the best basket score or final equity. Distinguish historical P&L from an alpha test. The empirical result is a limitation, not a failed implementation.

## Slide 4 — Reproducibility and the research connection

- Frozen models; zero new market requests/fits/spending; all 13 journals reproduce exactly.
- Limitations: reused data, modeled clocks, incomplete rules/depth and liquidation modeling.
- Learning Allocation: modular learning; PopAgent: financial decision evidence; InformationEfficientControl: forward physical control.
- Endpoint: author-reviewed empirical technical report, no deployment claim.

**Speaker notes (45–60 seconds).** Explain what is public versus local and why local reproduction is not external replication. Identify your own contributions accurately after owner review. The forward research question is how representations affect decisions; no private physical-control result or GAUSE mechanism validates these financial results.

# Ten likely technical questions

**1. What exactly is predicted?** Next 24 hour native trade realized variance: sum of24 squared hourly log returns using 25 valid endpoints. It is a proxy for risk, not a mean-return prediction, mark path or exact rebalanced-wealth variance. Features stop one hour before the daily origin.

**2. Why HAR and pooling?** HAR combines persistence at daily, weekly and monthly scales. Here the inputs are log means of lagged daily RV at1/7/30 origins, with training-only scaling, ridge and smearing. V3 shares slopes and adds penalized asset intercepts. Pooling can reduce estimation noise, especially with little local history, but finite-sample gains are an empirical question.

**3. How does the router learn?** Let δ=Σ_k g_kρ_k and a_j be a gate logit. Softmax gives ∂g_k/∂a_j=g_k(1{k=j}−g_j). Substitution yields ∂δ/∂a_j=g_j(ρ_j−δ). Since log v=log v₀+δ away from clipping, ∂ℓ/∂a_j=(1−y/v)g_j(ρ_j−δ). Multiply by the augmented context for the parameter gradient; add regularization and the clipping derivative. Different gate weights alone do not demonstrate useful specialization.

**4. Why chronological OOF?** Residuals against an in-sample shared fit exaggerate the quality of the base the specialist will see. Each OOF base is trained before its forecast fold; a later residual fit uses only strictly mature outcomes. Final monthly shared fits are then used at inference. No future test loss chooses a head or seed.

**5. Why QLIKE, and is the decision loss proper?** Absolute QLIKE is log h+y/h for h>0,y≥0. Its conditional expectation is minimized at h=E[Y|information] under finite-moment conditions; identifying that mean with latent variance requires proxy assumptions. PC's nonlinear risk-target deviation generally has a different expected optimum, so it is not asserted proper for conditional variance.

**6. Why is the covariance valid?** Every realized matrix is a sum of outer products, hence PSD. Their average and positive-diagonal correlation normalization preserve PSD. Adding .2 I makes R positive definite. For any z, z′DRDz=(Dz)′R(Dz)≥0. That is coherence, not calibration.

**7. Derive the scale and explain the cap.** Differentiating `(s√h/τ−1)²` gives `2√h/τ(s√h/τ−1)`. The unconstrained minimum isτ/√h; strict convexity and the interval [0,.75] give the clipped solution. Equal basket weights and per-asset.25 imply.75 gross. At zero realized proxy the evaluator objective is constant. No model forecast cap binds in actual PC data; cap-equivalence is a tested mathematical possibility.

**8. Why can better forecasts give worse outcomes?** Marginal losses do not include all covariance cross terms; the operational allocator also changes relative holdings. Admission, quantities, costs, funding and a realized return path further intervene. These are distinct objects. PC observes ranking differences, but does not run a causal decomposition to assign the P&L gap to one mechanism.

**9. Why block dates rather than bootstrap rows?** The three assets share market shocks and there is serial dependence. One basket per origin is one joint observation; contiguous calendar blocks preserve some local time dependence and retain gaps. The 364 dates give 26 primary 14 dayblocks, not 1092 independent trials. Bootstrap uncertainty does not undo earlier model/sample inspection or prove equality when its interval crosses zero.

**10. What is controlled, and what was actually validated?** The portfolio state is controlled through orders; market observations are exogenous. Mark valuation, later trade execution and effective-time funding are separate. Decimal accounting and a second cashbook reconcile 174060 states and restored source inputs reproduce 13 journals. This validates the declared simulation, not live liquidity, liquidation safety, MPC, market dynamics or profitable deployment. Mature feedback interfaces are implemented, but periodic refitting is not a continual-retention result.
