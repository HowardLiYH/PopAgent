# PopAgent: Modular Financial Risk and Control

**Research question:**  does shared-and-specialized variance prediction improve constrained portfolio decisions beyond strong conventional predictors?

**Current stage — December 2, 2026:**  the bounded **PC0–PC4 research package is complete for author review**. The [paper](docs/v2/paper_completion/paper.pdf), [supplement](docs/v2/paper_completion/supplement.pdf), [editable sources and reproduction](docs/v2/paper_completion/BUILD_AND_REPRODUCE.md), and [interview brief](docs/v2/paper_completion/INTERVIEW_RESEARCH_BRIEF.md) are available. Proposed paper title: *From Modular Risk Forecasts to Constrained Portfolio Decisions: An Empirical Study of Mixture-of-Experts in Perpetual Futures Markets*. Repository naming and authorship remain for owner review; no submission or preprint upload has occurred.

The implemented contribution is a trainable shared HAR/residual-expert/router system, controlled conventional comparisons, and a reproducible connection to covariance, independent risk and continuous account simulation. **This exact router has not demonstrated incremental financial value.** This is an empirical technical report, not a new-controller or alpha claim.

- **Primary final result:** 364 paired BTC/ETH/SOL dates in 2025; MR-S minus B4 excess risk-target loss **−0.000668**,95% interval **[−0.003251,+0.001852]**. Pooled HAR is descriptively better on joint-risk losses.
- **Operational result:** all 12 fixed long-only risky paths lose money. At base costs MR-S ends **9803.37 USDT**, B4 **9820.33 USDT**, from 10000; cash stays 10000. No forecast-scale cap actually binds in this sample.
- **Reproduction:** all 13 compressed journals and diagnostic scores reproduced byte-for-byte from a fresh 312-member source/input extraction, with no new fits. All 174060 account states reconcile independently. Public derived tables are available; complete inputs/checkpoints/journals stay local.
- **Limits:** reused development data, selected contracts, modeled historical availability, incomplete dated rules, assumed hourly-open liquidity and no intrahour liquidation model. No deployment or reliable-alpha claim.

[Complete results](docs/v2/paper_completion/PC_CONTROL_RESULTS.md) · [Final checkpoint](docs/v2/paper_completion/PAPER_COMPLETION_CHECKPOINT.md) · [Literature/read-depth register](docs/v2/paper_completion/PRIOR_ART_MATRIX.md) · [Claim audit](docs/v2/paper_completion/CLAIM_EVIDENCE.md) · [Slides and technical Q&A](docs/v2/paper_completion/INTERVIEW_SLIDES_AND_QA.md)

- [x] PC0: primary-source literature, claim boundaries and committed analysis before scores.
- [x] PC1: archive/model identity and common causal sample; January 1 retained as shared hold.
- [x] PC2: all diagnostic/account cells, complete loss paths, independent reconciliation and source reproduction.
- [x] PC3: self-contained LaTeX paper, supplement, reproducible figures/tables and rendered PDFs.
- [x] PC4: interview materials, evidence audit, documentation and author-review checkpoint.

Canonical implementation remains **78/126**, with **48** external, optional or scientific tasks unchecked. Paper completion does not certify those gates. OI remains blocked before acquisition; FI was not started. No new market-data/account requests, refits or external spending. **Schedules, logging and live/test trading remain disabled.** Prior studies, source locks and evaluation reservations are preserved; no next experiment starts automatically.

![Forecast-to-decision architecture](docs/v2/paper_completion/figures/architecture.png)

```mermaid
flowchart LR
 A[Archived forecasts: six fixed arms] --> B[Same causal covariance]
 B --> C[Fixed equal basket and risk scale]
 C --> D[364 paired proxy-loss dates]
 B --> E[Existing inverse-volatility policy]
 E --> F[Dated rules and independent risk]
 F --> G[Later fills, marks and funding]
 G --> H[365-day continuous account]
 D --> I[Inconclusive router increment]
 H --> J[All risky paths lose money]
```

![Matched marginal and basket forecast losses](docs/v2/paper_completion/figures/forecast_losses.png)
![Paired decision loss and scale comparison](docs/v2/paper_completion/figures/control_diagnostic.png)
![Actual account risk, exposure and costs](docs/v2/paper_completion/figures/execution_risk_cost.png)

The records below retain historical architecture, roadmap stages and research decisions. Their old next-step notes do not reopen completed or blocked studies; the final bounded checkpoint above governs current work.

**Completed MR architecture:** [MR0–MR5](docs/v2/MR_FINAL_CHECKPOINT.md) delivered a working CPU MoE: an always-on shared predictor, three independently trainable specialists, a learned context router, dense and genuine top-1 inference, separate learning states, mature feedback and existing portfolio/risk/ledger integration. **48 synthetic cases and 549 historical fits** are complete; all forecast rows reproduce from restored source/checkpoints and **337 offline tests** pass at that checkpoint. The price-only router increment remains inconclusive and opt-in.

- [x] MR0: freeze source, models, controls, seeds and budgets.
- [x] MR1: working trainable MoE and lifecycle/integration tests.
- [x] MR2: actual controlled synthetic experiments.
- [x] MR3: actual historical comparison against strong baselines.
- [x] MR4: subordinate bounded source sample and external decisions.
- [x] MR5: integrated demonstration, reproducible results and decision.

### Working MoE architecture

The CPU prototype is implemented and trainable. The current experiments use price
features; the other domain interfaces are ready for progressively eligible inputs.
The router's added forecasting value remains inconclusive.

```mermaid
flowchart LR
 X[Causal price features] --> S[Always-on trainable shared HAR]
 C[Observable context] --> G[Learned softmax router]
 X --> E1[Specialist 1: own parameters and Adam state]
 X --> E2[Specialist 2: own parameters and Adam state]
 X --> E3[Specialist 3: own parameters and Adam state]
 G --> M[Dense weights or pre-compute top-1 selection]
 E1 --> M
 E2 --> M
 E3 --> M
 S --> V[Positive native-price variance forecast]
 M --> V
```

```mermaid
flowchart LR
 P[Price: implemented and measured] --> I[Typed domain contracts]
 F[Funding: future eligible specialist] -.-> I
 U[Microstructure: future eligible specialist] -.-> I
 L[Liquidation: future eligible specialist] -.-> I
 O[Options: institutional permission confirmed] -.-> I
 C[Cross-market: future eligible specialist] -.-> I
 I --> A[Explicit opt-in research adapter]
 A --> R[Existing capability registry and portfolio]
 R --> K[Independent risk admission]
 K --> E[Simulated OMS and separate ledgers]
 E --> Q[Cashbook reconciliation and exact checkpoint restore]
```

```mermaid
sequenceDiagram
 participant D as Causal data
 participant M as Shared predictor and specialists
 participant P as Portfolio and simulated execution
 participant F as Mature feedback store
 D->>M: Features known before decision
 M->>P: Typed variance forecast and selected-head IDs
 P->>P: Risk checks, later simulated fills
 D->>F: Outcome after strict maturity
 F->>F: Record losses only for executed experts
 F-->>M: Records available for future learning policy
 Note over M,F: Frozen experiment refits only on its declared schedule
 Note over P: Live orders and schedules remain disabled
```

**Historical ER package (completed):**

- [x] ER0: reconcile status, verify inputs and freeze protocol.
- [x] ER1: validate the additive rule-aware execution adapter.
- [x] ER2: run all 13 cases for both frozen scenarios.
- [x] ER3: archive, restore, reproduce and document backup dependencies.
- [x] ER4: clarify free/academic data access using documentation only.
- [x] ER5: record the conditional scientific next step.
- [x] ER6: reconcile the remaining tasks and close the package.

[All-case results](docs/v2/ER_RULE_AWARE_RESULTS.md) · [Source-access decisions](docs/v2/ER_DATA_ACCESS_DECISIONS.md) · [Scientific decision](docs/v2/ER_SCIENTIFIC_DECISION.md) · [Archive and backup procedure](docs/v2/ER_BACKUP_AND_REPRODUCTION.md)

```mermaid
flowchart LR
 W[Frozen model weights and 13 cases] --> B[Dated rules plus named assumptions]
 W --> C[Current rules as counterfactual]
 B --> R[Round deltas and independently admit risk]
 C --> R
 R --> F[Later native fills, actual funding, mark ledger]
 F --> J[All 26 journals and independent cashbooks]
 J --> V[Fresh restore and byte-exact source reproduction]
 V --> G[Historical depth and complete rules still required]
```

**Next concrete dependency:** an entitled institutional delivery of the fixed **2026** surfaces with usable identifier/unit/release metadata and permitted local processing. Login is resolved; no market-data query was submitted. [Exact request and source constraints](docs/v2/OPTIONS_INFORMATION_EXPORT_REQUEST.md). Do not download the known nonoverlapping 2025 history or upload restricted rows into this chat/GitHub. An independent backup destination remains unselected; the earlier quote attempt is closed. [All 48 remaining dependencies](docs/v2/MR_REMAINING_TASKS.md).

[Live checklist](docs/v2/PROGRESS.md) · [ER protocol and limits](docs/v2/ER_EXECUTION_PLAN.md) · [All 48 remaining dependencies](docs/v2/MR_REMAINING_TASKS.md)

<details>
<summary>Historical checkpoints and results (counts below describe those earlier stages)</summary>

**Status: December 1, 2026, New York; repository checkpoints use UTC.**
The V2 offline foundation is integrated into `main`. The examined ensemble,
hierarchy and memory candidates have **not established a robust trading advantage**.
The [reconciled bounded package](docs/v2/WORK_PACKAGE_20261201.md) has reached its
[final checkpoint](docs/v2/WORK_PACKAGE_CHECKPOINT_20261201.md): governance and expert
diagnostics complete; MPP primary stopped as underpowered; liquidation acquisition
stopped on source/timing feasibility; operations reported; MoE design complete with
implementation deferred. **78/126 master tasks are validated.** No candidate is promoted.

**Historical completed stage: [RA0–RA4 execution audit and final archive](docs/v2/RA_FINAL_CHECKPOINT.md).** **78/126 master tasks validated; 48 remain with explicit dependencies.** All fixed-model serial/two-process runtime outputs match exactly; full-cycle p99 is at most 0.211s. The fresh archive restore verifies complete readiness inputs and reproduces all 4 runtime files byte-for-byte. **297 offline tests pass on Python3.11 and3.12.** Models stay fixed; schedules and live trading remain disabled.

- [x] RA0–RA2: freeze scope and audit historical fees, rules and all 12,946 orders.
- [x] RA3: complete readiness/collector measurements and serial/parallel comparison.
- [x] RA4: archive, restore, reproduce and reconcile the final checklist under the approved3GB/150MB envelope.

**RA2 complete:** [All-case execution audit](docs/v2/FROZEN_EXECUTION_AUDIT_RESULTS.md):12,946 orders, exact fee/inventory reconciliation; material minimum-size/step scenario gaps. Prior-hour volume is small but spread/impact unverified. No model changes or trading promotion; RA3/RA4 verification is complete.

[RA remaining task dependencies](docs/v2/RA_REMAINING_TASKS.md) · [Live checklist](docs/v2/PROGRESS.md).

```mermaid
flowchart LR
 F[Frozen2025 models and all13 cases] --> A[Fee and complete-order audit]
 S[Dated notices and current snapshot] --> A
 V[Strictly available native hourly volume] --> A
 A --> R[Rule-scenario flags and explicit unknowns]
 R --> N[Future frozen rule-aware replay]
 H[Verified old pilot lineage] --> D[Readiness register complete]
 C[Read-only collector and host snapshot] --> M[Measured growth, rates and gaps]
 M --> B[Fixed-model serial versus parallel benchmark]
 B --> W[Exact equivalence; verified archive and source reproduction]
 L[Historical depth and complete rule history missing] -. blocks certification .-> N
```

**Previous completed stage: [EF0–EF3 crypto execution-fidelity upgrade completed](docs/v2/EXECUTION_FIDELITY_RESULTS.md).** All 13 frozen 2025 BTC/ETH/SOL cases ran and reproduced exactly from restored source evidence. **283 offline tests pass; $0 spent; no model refits.** Native marks now value inventory and size orders; native trades supply fills; actual event references supply funding. The master remains **74/126 validated, 52 unchecked**. Schedules/loggers/live trading remain disabled.

- [x] EF0: freeze models, original outputs, full comparison family and source/budget scope.
- [x] EF1: audit free mark history (28,512 rows; complete required hourly coverage).
- [x] EF2: validate separate mark/trade/funding accounting and causal replay.
- [x] EF3: run all cases, reconcile 178,698 states, restore and reproduce all results.

| Frozen directional policy | Base-cost return | Double-cost return |
|---|---:|---:|
| P2 / EWMA sizing | +3.9762% | +2.9327% |
| P2 / HAR sizing | +4.2116% | +2.7087% |

R2 repeats HAR on mature crypto. Cash returns zero; all long-only cases lose money. For P2/HAR at base cost, BTC contributes +275.95 USDT, ETH +532.27 and SOL −387.07; the portfolio gain is not a gain in every asset. The largest final-equity change from the original trade-valued benchmark is only **$0.19 per $10,000**. [All 13 cases, cost components and equity charts](artifacts/v2/ef3-replay-001/RESULTS.md) · [Archive reproduction](docs/v2/EXECUTION_FIDELITY_REPRODUCE.md).

This supports the result's stability to hourly mark valuation, not robust alpha or exact venue execution. Historical fees/filters, depth/liquidity and intrahour liquidation remain unvalidated. The completed RA audit identifies material order-size assumptions; see its results before interpreting these returns as executable performance.

```mermaid
flowchart LR
 W[Frozen 2025 model weights] --> A[Mark-based sizing and risk admission]
 M[Native hourly mark history] --> A
 A --> O[Research orders]
 T[Later native trade open] --> O
 O --> L[Quantity and fee ledger]
 F[Actual event-specific funding reference] --> L
 M --> L
 L --> C[Independent cashbook]
 L --> R[Complete traces and exact source reproduction]
 OLD[Original simulated fills] --> V[Fixed-fill mark valuation control]
 M --> V
```

**Previous completed stage: [SF1–SF3 free follow-up completed](docs/v2/FREE_READINESS_CHECKPOINT.md).**
**271 V2 tests pass; $0 spent.** Historical options metadata remains incomplete; refreshed funding archives retain four gaps and published settlement rules disagree. Exact TradFi backtesting remains blocked. Cached readiness now includes usable counts and dependence diagnostics; [research manuscript draft](docs/v2/RESEARCH_MANUSCRIPT_DRAFT.md) preparation (P94) is complete. No scientific or trading promotion.

- [x] SF1: [audit cached options metadata and quality](docs/v2/FREE_OPTIONS_CLARIFICATION.md).
- [x] SF2: [reconcile settlement rules and refresh four funding archives](docs/v2/FREE_SETTLEMENT_CLARIFICATION.md).
- [x] SF3: [audit readiness, prepare the manuscript and archive the checkpoint](docs/v2/FREE_READINESS_CHECKPOINT.md).

[Remaining52 task conditions](docs/v2/FREE_REMAINING_TASKS.md) · [Live master checklist](docs/v2/PROGRESS.md). Schedules/loggers and live trading remain disabled.

```mermaid
flowchart LR
 A[Free cached sources] --> B[Source date and units]
 B --> C[Rights and historical timing]
 C --> D[Matched usable observations]
 D --> E[Fixed comparison and uncertainty]
 E --> F[Independent risk and accounting]
 B -. missing metadata .-> G[Blocked source fields]
 C -. unresolved rights or rules .-> G
 G --> H[Preserve narrower exploratory results]
 F --> I[Confirmation remains locked]
```

**Completed baseline: [C0–C7](docs/v2/FULL_PIPELINE_CHECKPOINT.md).**
C0 reconciled all 60 remaining canonical tasks and froze the free-data envelope.
C1 acquired actual options data and completed a [frozen comparison](docs/v2/OPTIONS_INTELLIGENCE_RESULTS.md):
98 dates, no established incremental risk information; tested candidate disabled. [Settlement clarification](docs/v2/FULL_SETTLEMENT_READINESS.md) preserves exact-data blockers.
[C3 flow-risk comparison](docs/v2/FLOW_RISK_AND_SOURCE_RESULTS.md) is inconclusive across365 dates;
no learning expansion. [C4 runtime and recovery](docs/v2/FULL_RUNTIME_AND_CAPACITY.md) are implemented;
C0 serial capacity passes its frozen workload, full C1 remains partial. [C5 defers learning expansion](docs/v2/FULL_LEARNING_DISPOSITION.md); [C6 offline release](docs/v2/M8_INTEGRATED_EVALUATION.md) passes 17 synthetic integration cases and 252 V2 tests. C7 readiness checks pass; the final suite has **257 passing tests**. Logger activation remains blocked.
[All 60 original remaining-task dispositions](docs/v2/FULL_REMAINING_TASKS.md) · [Task crosswalk](docs/v2/task_crosswalk.json). No schedules, orders or holdout opening.

The completed execution package is separate from the 126-task master checklist:

- [x] C0: audit protected evidence and freeze free-data/resource scope.
- [x] C1: acquire eligible options samples and close the fixed information test.
- [x] C2: audit settlement completeness and document exact-data blockers.
- [x] C3: test flow-risk information and inspect depth/OI source limits.
- [x] C4: integrate contracts, risk/ledger, recovery and measured serial capacity.
- [x] C5: record conditional learning deferral after the information tests.
- [x] C6: validate the bounded offline release and reconcile canonical tasks.
- [x] C7: verify synthetic prospective readiness; keep activation disabled.


</details>

### Implemented route and target architecture

The six-domain architecture remains the target. Only price risk is enabled in the default
release; failed or unavailable modules retain explicit status and missing-data masks.
Risk forecasts do not supply trading direction. The default stays in cash.

```mermaid
flowchart TB
 subgraph Domains[Six economic domains]
 P[Price: EWMA research control]
 F[Funding and positioning: candidate closed]
 M[Microstructure: flow inconclusive; L2 unavailable]
 L[Liquidation: timing and mark labels blocked]
 O[Options: O1 closed; chain metadata incomplete]
 C[Cross-market: source rights and clocks blocked]
 end
 P --> R[Typed capability registry]
 F -. disabled .-> R
 M -. disabled .-> R
 L -. disabled .-> R
 O -. disabled .-> R
 C -. disabled .-> R
 R --> J[Compatible risk forecasts and joint covariance]
 J --> A[Central allocation proposal]
 A --> I[Independent risk and pending-order reserves]
 I --> E[Later simulated fills and quantity ledger]
 E --> V[Reconciliation and mature evidence]
 V --> G[Confirmation gate: locked]
```

```mermaid
sequenceDiagram
 participant S as Source
 participant F as Features
 participant D as Decision
 participant L as Ledger
 participant O as Outcome
 S->>F: Event, release, actual receipt, processing clocks
 F->>D: Only available data and mature training labels
 D->>D: Validate registry, risk, account version and deadline
 D->>L: Immutable approved intent or abstention
 L->>L: Later partial fill, fees, funding and reconciliation
 L->>O: Score once after horizon and availability delay
 Note over S,O: Historical modeled clocks and synthetic clocks are labelled separately
```

```mermaid
flowchart LR
 Q[Bounded queue] --> T[Transactional processing]
 T --> H[Hash-linked journal]
 H --> W[Atomic checkpoint write]
 W --> R[Restart: replay and verify]
 R --> A[Compare account and independent cashbook]
 A --> D[Static evidence report]
 B[Pending upstream input] -. explicit replay .-> Q
 X[Corruption or stale writer] --> S[Stop new risk; preserve evidence]
```

**Capacity:** the frozen serial C0 workload passes. The larger C1 serial workload was
measured; the full tier remains partial. C2–C4 and capital capacity are unvalidated.
The 13-instrument fixture does not certify large-scale deployment.

**Completed baseline: [XP-R bounded offline integration](docs/v2/XPR_CHECKPOINT.md).**
XV completed 229,739 hourly bars, 13 contracts and 4,730 fits. Simple pooling is an
exploratory young-contract lead; local HAR is the mature-crypto reference. The tested
V4 incremental specialist is closed for this cycle; no model earned promotion.

- [x] XP0: reconcile archives, source rights and fixed research settings.
- [x] XP1: reusable risk forecasts and matched joint-risk results.
- [x] XP2: N-asset allocator, independent risk and 5/13-asset accounting fixtures.
- [x] XP3/XP4: historical fixed-policy replay and exact/proxy funding audit.
- [x] XP5: one fixed weekend signal diagnostic.
- [x] XP6: disabled prospective logger, synthetic tests only.
- [x] XP7: planning sensitivity, restored evidence and final bounded checkpoint.

```mermaid
flowchart LR
 H[Pinned native prices and funding] --> F[Archived EWMA / local HAR / simple pooling]
 F --> C[Past-only covariance and fixed direction]
 C --> W[N-asset target proposal]
 W --> R[Independent account risk]
 R --> X[Later simulated fills]
 X --> L[Explicit proxy or verified-funding accounting]
 L --> E[Reconciliation and matched evidence]
 E --> G[Independent confirmation remains locked]
```

**Results:** 39 historical combinations and 585,232 states reconcile to an independent
cashbook; synthetic 1/3/5/13-instrument replays pass. Risk forecasting improves under
simple controls, but the age-switched policy has no clear incremental portfolio
advantage. The weekend strategy loses after costs and is closed for this cycle.
[All portfolio results](docs/v2/XPR_PORTFOLIO_RESULTS.md) ·
[Risk results](docs/v2/XPR_RISK_RESULTS.md) ·
[Reproduce locally](docs/v2/XPR_REPRODUCE.md).

**Still blocked:** full-original-period 13-contract accounting, exact TradFi settlement
references/classification and dated exchange rules. The historical replay uses explicit
proxies and excludes incomplete source periods. Confirmation is deferred; the logger
is disabled. No model is promoted and no new study starts automatically.

[Completed XV results](docs/v2/XV_VOLATILITY_RESULTS.md) ·
[Source coverage](docs/v2/XV_DATA_COVERAGE.md) ·
[XP-R frozen protocol](configs/v2/xpr_frozen.json).
**Current canonical progress: 73/126. Schedules stay cancelled.**

The earlier [XA audit/design package](docs/v2/CROSS_ASSET_CHECKPOINT.md) is complete:
24 verified current identifiers, three absent aliases; [architecture](docs/v2/CROSS_ASSET_ARCHITECTURE.md),
[risk-study draft](docs/v2/CROSS_ASSET_EXPERT_PROTOCOL_DRAFT.md),
[solver ADR](docs/v2/CROSS_ASSET_OPTIMIZER_DESIGN.md) and
[shared/sparse expert design](docs/v2/CROSS_ASSET_MOE_EXTENSION.md).
The later C0–C7 package implemented the bounded offline pipeline. Remaining real-data domains, advanced learning and scientific promotion remain gated.
[Additive roadmap](docs/v2/CROSS_ASSET_ROADMAP.md).

[Scope decision](docs/v2/SCOPE_DECISION_20261201.md) ·
[Evidence index](docs/v2/EVIDENCE.md) ·
[Canonical V2.2 roadmap](docs/v2/MASTER_ROADMAP.md) ·
[Implementation checklist](docs/v2/PROGRESS.md) ·
[Acceptance gates](docs/v2/GATES.md)

## What exists and what the evidence says

| Area | Established result | Remaining limit |
|---|---|---|
| Engineering | Versioned contracts, mature-only learning, signed-quantity accounting, independent risk, simulated OMS and shared BTC/ETH/SOL replay | Approximate execution/margin; scoped serial C0 capacity only |
| Price/funding/flow pilots | The attractive BTC window reproduced; ETH/SOL and broader periods did not establish transferability | Retrospective, inspected data and modeled fills |
| M2 forecast controls | Equal forecasts have worse MSE than zero in all six asset/year slices | Most descriptive intervals include zero; no proof that all ensembles fail |
| M4 hierarchy | Synthetic loss worsened; longer utility passed 0/8 continuation contrasts | Tested candidate closed, broader MoE question remains open |
| M5 memory/transfer | Some synthetic error gains, no component passed all criteria | MPP design completed; primary underpowered and not run |
| Memory speed follow-up | Exact predictions, 17.14% less CPU than original memory | Discounted-control cost and context-remapping protection still fail |
| M7 portfolio | 54 trials repeated/restored; 433,512 hourly states independently reconciled | No robust ensemble edge; independent human replication remains open |
| Liquidation | Free sparse maps support schema/prototype checks; public-source audit complete | Exact historical version availability and mark/OI history unresolved; spend $0 now |

Numerical effects, uncertainty, run IDs and limitations are in the
[evidence index](docs/v2/EVIDENCE.md). Passing tests, completed tasks and synthetic
results do not establish market profitability. Previous negative reports stay intact.

## Full target, bounded current scope

```mermaid
flowchart LR
    Price["Price/statistics"] --> Contract["Compatible forecasts or risk scenarios"]
    Perp["Funding/positioning"] --> Contract
    Micro["Microstructure"] --> Contract
    Liq["Liquidation intelligence"] --> Contract
    Options["Options/hedging"] --> Contract
    Cross["Cross-market"] --> Contract
    Contract --> Learn["Eligible aggregation / optional learning"]
    Learn --> Portfolio["Shared portfolio allocation"]
    Portfolio --> Risk["Independent risk admission"]
    Risk --> OMS["Simulated OMS + reconciled ledger"]
    OMS --> Feedback["Mature outcomes + immutable evidence"]
    Feedback --> Learn
```

This is the target architecture. The current offline reference includes the integrated
risk/OMS/ledger route, six-domain contracts, real options/flow information tests and
local recovery. Liquidation and broad cross-market data remain feasibility tracks;
dynamic populations, learned distributions and higher capacity tiers remain deferred. [Eight detailed diagrams](docs/v2/ARCHITECTURE.md) distinguish implemented,
experimental and planned components. A future sparse MoE must route **before**
expensive inference; masking precomputed forecasts does not demonstrate compute savings.

## Historical cross-asset deliveries and unresolved gates

- [x] **XA0:** reconcile main, baseline tests, frozen evidence and cancelled schedules.
- [x] **XA1:** verify 24 current native identifiers and retain three absent aliases.
- [x] **XA2:** verify the free five-reference native-bar sample and publish use-specific data blockers.
- [x] **XA3–XA6:** write instrument/account, risk-study, solver and shared/sparse designs; implementation remains deferred.
- [x] **XA-LIQ:** documentary clarification and unsent provider questions; source/timing block retained.
- [x] **XA-FINAL:** publish the [checkpoint](docs/v2/CROSS_ASSET_CHECKPOINT.md), update evidence/checklists and stop.
- [x] **XC1:** clarify [contract units and dated rules](docs/v2/CONTRACT_RULES_XC.md), including unresolved historical parameters.
- [x] **XC2:** verify [September native history](docs/v2/HISTORY_AUDIT_XC.md): 3,600 matched-panel bars and 640 funding records; event/mark limitations retained.
- [x] **XC3:** publish the [minimal backtest route and readiness decision](docs/v2/BACKTEST_READINESS_XC.md).
- [x] **XV implementation:** causal 13-contract panel and frozen exploratory forecasts completed.
- [x] **XP-R integration:** bounded risk-to-portfolio implementation, results and restores complete; see [checkpoint](docs/v2/XPR_CHECKPOINT.md).
- [ ] Exact TradFi settlement and full-period funding/account-rule eligibility.
- [ ] Independently justified confirmation design and human replication.
- [ ] Separately authorized M8/M9 prospective validation; logger remains disabled.
- [ ] Broader six-domain intelligence and scale/recovery acceptance.

XA/XC were audit/design stages; XV and XP-R now add implemented offline research
and actual exploratory results. Their checkpoint retained **66/126** canonical tasks;
C0–C7 later reached **73/126**. These are historical counts; the current total is **78/126**. New XP funding acquisition: **132 requests / 71,877 bytes / $0**.
The source batch is closed. Forecast and financial confirmation remain deferred.

```mermaid
flowchart LR
    Catalog["DONE: native instrument catalog"] --> Sample["DONE: five-contract September history audit"]
    Sample --> Plans["DONE: architecture and research designs"]
    Plans --> Clarify["DONE: contract clarification and readiness decision"]
    Clarify --> Approval["DONE: XV native panel and risk study"]
    Approval --> Future["DONE: XP-R bounded offline integration"]
    Future --> Review["STOP: review evidence and unresolved gates"]
```

XV resolved the native trade-price panel prerequisites. XP-R connects those
forecasts to explicit exploratory accounting. Exact TradFi settlement references,
exceptional-event completeness and dated account rules remain unresolved.

## Current implementation and remaining gates

```mermaid
flowchart TD
 P["Native trade prices + timestamped rates"] --> R["Archived variance forecasts"]
 R --> A["N-asset inverse-volatility proposals"]
 A --> G["Independent margin / pending / concentration guards"]
 G --> F["Next-hour simulated fills"]
 F --> L["Decimal quantity ledger"]
 V["Separate funding modes: verified crypto / explicit proxy"] --> L
 L --> C["Independent cashbook + deterministic restore"]
 C --> E["Engineering passes; exploratory results retained"]
 E --> B["Exact TradFi references / event rules still blocked"]
 E --> Q["Independent confirmation and prospective validation deferred"]
```

```mermaid
flowchart LR
 S["Synthetic logger fixtures: PASS"] --> D["Actual logger: DISABLED"]
 D --> U["Future explicit activation decision"]
 U --> O["Observed receipt + processing clocks"]
 O --> J["Durable predictions before origin"]
 J --> M["Strictly mature outcomes"]
 M --> N["Separate approved confirmation protocol"]
 X["Jan–Mar 2027 reserve: LOCKED"] -.-> N
```

The historical C0–C7 suite passed **257 V2 tests**. The ER suite now passes **320 offline tests**. Earlier migration/pilot baselines were
24 and 44 passes; the legacy baseline had 40 passes and one known transfer-timing
failure. Those historical suites were not rerun or altered by this final stage.
Complete archive/restore receipts are linked in the [historical C0–C7 checkpoint](docs/v2/FULL_PIPELINE_CHECKPOINT.md).

## Historical bounded checkpoint

- [x] **A:** evidence, scope, README, artifact budgets and research rules merged in [#10](https://github.com/HowardLiYH/PopAgent/pull/10).
- [x] **E:** [existing-expert diagnostic](docs/v2/EXPERT_QUALITY_DIAGNOSTIC.md) merged in [#11](https://github.com/HowardLiYH/PopAgent/pull/11); no reliable zero-control advantage.
- [x] **C:** [MPP design and precision check](docs/v2/M5_MPP_REPORT.md) merged in [#12](https://github.com/HowardLiYH/PopAgent/pull/12); primary underpowered and not run.
- [x] **B−1:** [free-source feasibility](docs/v2/L_LIQUIDATION_FEASIBILITY_FULL.md) and [conditional acquisition plan](docs/v2/RESERVOIR_ACQUISITION_PLAN.md); spend $0, stop on timing/version/mark-data blockers.
- [x] **D:** [dated operations checkpoint](docs/v2/OPERATIONS_CHECKPOINT_20261201.md); existing pilot configuration retained.
- [x] **F0:** [conditional MoE design](docs/v2/MOE_RESEARCH_PLAN.md); **F1 deferred**, no MoE experiment or implementation.

[Package checklist and stopping points](docs/v2/WORK_PACKAGE_20261201.md) govern this
sequence. The [ER execution plan](docs/v2/ER_EXECUTION_PLAN.md) governs the current stopping
point. Original liquidation snapshot availability and compatible marks remain
unresolved; a larger archive alone does not resolve those gaps. Paid access, new collection, held-out outcomes, prospective activation and
MoE implementation require their own stated decisions. The January–March 2027
[confirmation reservation](configs/v2/experiments/confirmation_reservation.json)
remains disabled. No work package silently opens it or promotes a candidate.

## Current operations

**All app schedules were cancelled at the user's request.** The Binance paper schedule
and Hyperliquid health schedule remain absent; ER does not restart them.
The last local Binance export at **November 30, 23:49 EST / December 1, 04:49 UTC**
records a successful refresh, 4,617 observations, six missed decisions and no
predictions/fills. This is dated evidence, not current connectivity or a future run.
[Reconciliation receipt](artifacts/v2/xa0-reconcile-001/reconciliation.json).

Hyperliquid's existing collector has a **5 GB cap** and requires **5,000 usable
matched hourly rows** before its full frozen model can run. Its cancelled health
schedule stays cancelled. [Published status](pilots/hyperliquid/results/status.json)
is dated evidence, not verified live uptime. The [dated RA3 snapshot](docs/v2/FREE_CAPACITY_READINESS.md)
records 444.120 MB at December 1, 22:07 UTC and the remaining matched-flow/history
blockers. ER performs no fresh collector read or setting change; these are dated
observations, not a claim about its current size or connection.

The prior research checkpoint and its authorized paper refresh remain historical
evidence. ER makes no operational change and preserves frozen pilot settings.
No real orders, exchange credentials, paid data or
cloud services are enabled. Current external data/API spend is $0; local compute,
storage and existing app capacity are resources.

## Run the offline checks

Use Python 3.11 or 3.12 in an isolated environment, from the repository root:

```sh
python -m pip install -r configs/v2/requirements.txt
python tools/v2/check.py
python -m ruff check trading_agents/v2 tools/v2 tests/v2
python -m ruff format --check trading_agents/v2 tools/v2 tests/v2
```

The V2 runner denies network access and order transport. The
[reviewer package](docs/v2/REPRODUCIBILITY_PACKAGE.md) gives baseline CI, pilot/migration
commands, representative fixtures, expected outputs and the known legacy failure.
Do not rerun a frozen efficacy study merely to check the installation.

[Artifact policy](docs/v2/ARTIFACT_POLICY.md): future research files ≤1 MB each and
≤5 MB per run in Git, in decimal units. Existing evidence is grandfathered unchanged.
Complete larger bundles stay local with hashes/restore instructions until separately
approved for publication; losing trials are never dropped to meet the budget.

## Repository and maintenance

`trading_agents/v2/` is the validated offline foundation; `pilots/` contains distinct
historical and frozen forward experiments. Legacy `trading_agents/` paths remain
explicitly isolated synthetic/proxy research, not the V2 trading runtime.

Keep the [126-task register](docs/v2/PROGRESS.md), gates and package checklist aligned.
Check a box only when its acceptance evidence exists. Publish each completed package
and merge after scoped checks under the user's standing instruction; no personal PR
review queue is required. Preserve source locks, journals, calendars and old findings.

The repository builds on TradingAgents (Apache-2.0) and population-based learning
research. Dataset access and redistribution permissions are source-specific.
