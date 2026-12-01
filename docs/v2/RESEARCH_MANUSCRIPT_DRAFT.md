# PopAgent: evidence-gated expert research for native perpetual contracts

Research manuscript draft, December1,2026. Prepared for internal review; no journal submission, peer review, independent external replication, novelty certification or trading recommendation is claimed. Authorship and venue decisions remain with the owner. This draft synthesizes frozen studies, including negative results; it is not a new experiment.

## Abstract

PopAgent studies whether expert specialization, adaptation and retained knowledge improve forecasts and risk decisions for perpetual contracts. We implement a modular research pipeline separating information availability, prediction targets, causal feedback, independent risk and simulated accounting. Controlled synthetic experiments identify failures of a specified hierarchy and resource/context limitations of a memory candidate. In exploratory native-market studies, simple pooling is useful on a young-contract cohort, but its extra specialist increment is inconclusive. Two subsequent fixed information tests use an options-derived index and taker flow: neither establishes incremental risk-forecast value on its matched date sample. Seventeen synthetic integration cases reconcile exactly, while missing settlement references, historical metadata and unresolved rights prevent venue-exact TradFi backtesting. The contribution is a reproducible implementation and bounded empirical assessment, not a demonstrated new learning algorithm or profitable strategy. Forward operation remains disabled.

## 1. Research question and prior work

A useful expert population needs distinct information, a learning rule that exploits it, and a decision process that preserves any gain after constraints and costs. These are separate empirical questions. Organizing experts by economic domain does not itself increase predictive expressiveness; retaining more history does not establish useful recurrence; estimating variance does not predict return direction.

Expert tracking and sharing are established methods [Herbster and Warmuth,1998](https://mwarmuth.bitbucket.io/pubs/J39.pdf). Mixing past posteriors explicitly targets recurrence among a small expert pool [Bousquet and Warmuth,2002](https://www.jmlr.org/papers/v3/bousquet02b.html). Accordingly, recurrence comparisons need conventional sharing and past-posterior controls, not only a deliberately forgetful baseline. A result against a weaker control is insufficient evidence for a novel memory mechanism.

For market risk, heterogeneous autoregressive volatility models combine information from multiple horizons [Corsi,2009](https://academic.oup.com/jfec/article-abstract/7/2/174/856522?login=false). Our 1/7/30-day log-variance implementation is a declared adaptation, not an exact replication of every specification in that paper. Evaluation against imperfect realized proxies requires assumptions; loss-ranking robustness does not follow from the name of a score alone [Patton,2011](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf). No claim of exhaustive literature coverage or algorithmic priority is made.

## 2. Objects, chronology and mathematical assumptions

At decision time t, an expert emits a forecast f_j,t with explicit asset, venue, target, horizon, units and information cutoff. The target y_t becomes learnable only after its maturity time. Archive download time, source event time and modeled historical availability are stored separately. Future outcomes cannot update a gate before maturity, and each forecast is scored once even if no trade occurs. Missing experts are masked; missing values do not become zero observed flow.

For D domains with n_d experts, let b in the D-dimensional probability simplex and a_d in the n_d-dimensional simplex. A nested scalar prediction is

\[
\hat y=\sum_{d=1}^{D}b_d\sum_{j=1}^{n_d}a_{dj}f_{dj}
       =\sum_{d,j}w_{dj}f_{dj},\qquad w_{dj}=b_da_{dj}.
\]

Because b_d and a_dj are nonnegative and sum to one in their respective simplexes, w is nonnegative and its total is sum_d b_d(sum_j a_dj)=1. Conversely, for any flat simplex w, choose b_d=sum_j w_dj and a_dj=w_dj/b_d when b_d>0; when b_d=0 any local simplex gives the same zero contribution. Thus factorization alone adds no expressive power. A meaningful hierarchy hypothesis concerns update clocks, regularization, context or information/computation budgets. The actual M4 candidate used local shrinkage and slower contextual domain updates, fully specified in [LEARNING_SPEC](LEARNING_SPEC.md).

This identity is not a regret theorem for the implementation. Classical expert bounds require their own loss, feedback and comparator assumptions. Our delayed labels, missing experts, clipped update losses and contextual gradients need explicit analysis before transferring a bound. Current guarantees concern tested normalization, causality, exact aggregation equivalence and deterministic replay.

For positive realized proxy y and variance forecast f, normalized QLIKE is

\[
Q(y,f)=y/f-\log(y/f)-1.
\]

Expanding the logarithm gives Q=y/f+log(f)−log(y)−1. Raw loss L=log(f)+y/f therefore satisfies Q=L−log(y)−1. For two forecasts on the **same** y, their Q difference equals their L difference because the target-only term cancels. This does not justify comparing unmatched target samples, treating zero proxies without the frozen numerical rule, or interpreting a low variance loss as positive expected return. Native trade-close realized variance is a proxy and is not a historical mark/oracle path.

## 3. Implementation and experimental design

The implemented route is typed source evidence → compatible forecasts → causal aggregation → allocation proposal → independent risk → later simulated fills → quantity/cashbook reconciliation → mature feedback. A capability registry separates source status, software validation, model evidence, research enablement and promotion. Risk may reject an allocation independently of the forecasting model. Collateral/venue/currency identities stay explicit. Journal replay reconstructs checkpoints rather than trusting stored balances.

The target architecture has price, funding/positioning, microstructure, liquidation, options and cross-market domains. Current default research operation enables only price EWMA risk and holds cash; unavailable or failed domains remain disabled. Synthetic mappings are not empirical evidence for a domain. [Runtime/capacity report](FULL_RUNTIME_AND_CAPACITY.md) and [integration report](M8_INTEGRATED_EVALUATION.md) define the implemented scope.

Synthetic controls use paired streams/seeds, evaluator-only latent regimes and delayed full-information feedback. Market comparisons use frozen settings, common masks, strict feature cutoffs and matured training outcomes. The XV configuration fixes one-hour feature lag, five-minute modeled publication delay, 1/7/30-day features, training-only scaling, ridge penalties and smearing. Actual calendar samples already inspected are exploratory. Date-block uncertainty keeps correlated assets together; synthetic uncertainty uses seed clusters. Bootstrap sensitivity is descriptive where promotion criteria were not fully powered, and no post-result variant becomes an untested winner.

## 4. Data provenance and usable support

[Native price acquisition](XV_DATA_COVERAGE.md) contains229,739 hourly bars across13 identified Binance USDT perpetuals. The cached daily panel has9,577 candidate asset-dates; SF3 counts9,076 with valid features and mature targets, and178 common candidate dates across all13 assets. These are panel-eligibility counts, **not** an expanded forecast test: XP's joint score still uses123 dates after its additional prediction/accounting requirements. Current-source selection, young listings, prelaunch exclusions and no-activity masks constrain generalization.

The options-index study uses13,751,226 events across160 BTC files to form159 eligible daily snapshots; its matched evaluation contains98 dates and two assets. The index is a shared BTC-derived factor, not ETH IV or contemporaneous option-chain exposure. Separately,11,738 BTC/ETH chain rows describe one2023 date:242 OI values are absent and224 quotes are crossed. SF1 establishes that current2026 specifications cannot certify the historical multiplier, Greek derivative basis or OI release clock. No chain row earns exposure eligibility.

The flow study uses35,088 native hourly bars from2024–2025, with365 evaluation dates in2025. Its feature is absolute24-hour taker imbalance from base-volume fields. One separate day of band-depth/OI samples is descriptive; band aggregates cannot reconstruct price-level OFI or a queue. Liquidation snapshots lack necessary original publication/version and matched mark/event evidence. US option/off-exchange entitlements are not inferred from a public index or delayed aggregate report.

Native-data research permissions and attribution are source-specific. Raw bundles remain local, with small derived summaries/manifests published under applicable terms. Public accessibility does not confer unrestricted vendor-mark reuse. [SF1](FREE_OPTIONS_CLARIFICATION.md), [SF2](FREE_SETTLEMENT_CLARIFICATION.md) and [readiness matrix](FREE_READINESS_CHECKPOINT.md) retain unknowns explicitly.

## 5. Results and negative findings

| Study | Observed result | Interpretation |
|---|---|---|
| M3 controls |96 paired main cases and144 sensitivity cases; adaptive methods respond to the constructed regimes | Control/engineering validation, not a universal winning gate |
| M4 specified hierarchy | Macro MSE24.74% worse than fixed-share, paired95% interval[20.87%,29.14%]; CPU4.42× contextual | Candidate rejected; no hierarchy promotion |
| Memory and MPP design | Clean recurrence memory versus uniform-past MPP: +0.065% MSE, interval[−1.794%,1.820%]; remapped-context and resource protections fail | Primary12-seed comparison stopped before opening; not evidence of definitive equivalence |
| XV young contracts | V4 versus local normalized Q reduction22.50%, paired difference−0.196286,14-day interval[−0.454687,−0.008811]; versus simpler V3 only0.46% improvement with interval crossing zero | Exploratory sharing lead; extra specialist increment unsupported;28-day local sensitivity also crosses zero |
| XP13-asset joint risk | EWMA/HAR/age-switched Q:0.456574/0.401833/0.401046 over123 dates | Extra policy difference−0.000787, interval[−0.005943,+0.004130]; no clear increment |
| O1 index, local/pooled versus price | Differences+0.029296/+0.017450; intervals[−0.063110,+0.187930]/[−0.017903,+0.067810] | Candidate closed without incremental-information support |
| Flow, local/pooled versus price | Differences−0.007002/−0.006672; intervals[−0.032943,+0.012542]/[−0.030629,+0.011794] | Small point improvements remain inconclusive |
| C6 integration |17 known-truth cases, zero independent cashbook discrepancy | Scoped engineering validation, not17 historical backtests |

Full model families, own-lag/static/context controls, resource definitions, multiplicity/decision rules and adverse results remain in [M3](M3_SYNTHETIC_REPORT.md), [M4](M4_HIERARCHY_ABLATION.md), [M5 resource](M5_MEMORY_RESOURCE_REPORT.md), [MPP](M5_MPP_REPORT.md), [XV](XV_VOLATILITY_RESULTS.md), [XP](XPR_CHECKPOINT.md), [O1](OPTIONS_INTELLIGENCE_RESULTS.md) and [flow](FLOW_RISK_AND_SOURCE_RESULTS.md). These are heterogeneous studies with different targets and samples; their numbers are not pooled into a single aggregate effect.

The39 XP portfolio combinations and585,232 stored states reconcile under their declared execution/accounting assumptions. Returns are mixed and cost-sensitive: the cross-asset P2/HAR example changes from+1.518% at base costs to−0.364% at doubled costs. The weekend candidate has a negative base mean and is closed. Neither accounting reconciliation nor a positive inspected return establishes out-of-sample utility. All variants and original sample boundaries remain preserved.

## 6. Settlement feasibility and statistical sensitivity

All9,039 retained TradFi funding records lack exact event references and verified Regular/Special classification. Four refreshed June archive objects are unchanged and still omit the known nominal events. Current published dividend expressions and parts of the event schedule disagree across official source documents; no dated historical reconciliation establishes the governing rule. The conditional identity −qMf=qD holds if f=−D/M is independently verified for that linear contract/event. It cannot fill missing evidence or authorize a mark-data download. Exact settlement remains blocked while separately labeled price-proxy results remain available.

SF3 reports ten prespecified contrast-level dependence diagnostics from existing O1/flow Q differences, without refitting or new hypothesis tests. Equal-weight averaging across assets occurs before time-series analysis. With N dates, demeaned differences z_t and lag L=13, gamma_k=N^−1 sum_{t=k+1}^N z_t z_{t−k}. Bartlett long-run variance is gamma_0+2 sum_{k=1}^L(1−k/(L+1))gamma_k. The diagnostic N_eff=N gamma_0/LRV compares the estimated mean variance with an IID reference. Weak stationarity, finite moments and adequate truncation are assumptions; this is not an exact independent-observation count. Negative autocorrelation may make it exceed N. Numerically zero static-control contrasts are undefined, not infinite evidence. These diagnostics do not override the original block intervals, reopen candidates or justify reducing a confirmation sample.

## 7. Reproducibility, limitations and decision

Protocols, code, hashes, attempted runs and small summaries are versioned. Larger complete evidence has local archives and tested fresh restores; a manifest does not make unavailable raw data publicly reproducible or independently backed up. Software tests include independent accounting references, future mutation, immutable timing, missing-domain behavior, unit checks and deterministic recovery. The final SF3 receipt records exact suite/commit/archive versions. Reproduction by the same implementation agent is distinguished from external replication.

Limitations include current-source survivorship, retrospective modeled availability, short option-chain history, uncertain publication and unit metadata, sparse independent listing/recurrence episodes, source-right restrictions, incomplete exceptional-event inventories, synthetic-versus-market transport and incomplete sustained capacity validation. No theorem proves the contextual implementation optimal; no proper-score fixture proves learned calibration; no GEX scenario identifies dealer inventory. Observed CPU/RAM measurements certify only their declared workload. The study is not a claim of operational reliability under live failures.

The evidence supports maintaining simple research controls and resolving lawful, historically applicable source evidence before another information hypothesis or larger model. Jan–Mar2027 and MPP9400–9411 reservations remain unopened. No scheduler, logger or live/test order transport is activated. Independent review, external reproduction, authorship and any submission/public distribution beyond this repository draft remain separate decisions. The manuscript-preparation task is complete; scientific, source, capacity and deployment gates retain their existing outcomes.
