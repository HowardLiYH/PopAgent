# PopAgent: adaptive expert populations for perpetuals research

PopAgent asks whether specialized predictors, adaptive learning and reusable knowledge
can improve financial forecasts and risk decisions. The long-term target remains a
six-domain, multi-asset research system with a coordinated portfolio view, separate
collateral ledgers, independent risk controls and causal execution. Only supported components should earn inclusion.

**Status: December 1, 2026, New York; repository checkpoints use UTC.**
The V2 offline foundation is integrated into `main`. The examined ensemble,
hierarchy and memory candidates have **not established a robust trading advantage**.
The [reconciled bounded package](docs/v2/WORK_PACKAGE_20261201.md) has reached its
[final checkpoint](docs/v2/WORK_PACKAGE_CHECKPOINT_20261201.md): governance and expert
diagnostics complete; MPP primary stopped as underpowered; liquidation acquisition
stopped on source/timing feasibility; operations reported; MoE design complete with
implementation deferred. **66/126 master tasks are validated.** No candidate is promoted.

**Current stage: [XV exploratory pilot completed](docs/v2/XV_VOLATILITY_RESULTS.md).**
The free native-price study used **229,739 hourly bars across 13 contracts**.
On 383 matched genuinely young-contract observations, V4 reduced normalized QLIKE
by **22.50% versus local HAR**, but its **0.46% increment over simpler V3 pooling
was inconclusive**. The 28-day uncertainty sensitivity also weakens the local-HAR
comparison. Prefer simple pooling as the research baseline; retain local HAR for
mature crypto. This is a variance-forecast result, not profitability or confirmation.

- [x] XV0: freeze the exploratory scope/settings and preserve prior evidence.
- [x] XV1: acquire and verify native hourly histories; 152 requests, $0.
- [x] XV2: implement causal models and inference; 179 offline tests pass.
- [x] XV3: complete 4,730 fits and all four history-cap diagnostics.
- [x] XV4: publish all comparisons, uncertainty, exclusions and the decision.
- [ ] Independent confirmation: design-only draft deferred on precision/feasibility.
- [ ] Specialist/MoE expansion and financial efficacy: not promoted by this pilot.

```mermaid
flowchart LR
 H[13 native price histories] --> T[Past-only monthly risk forecasts]
 T --> E[Matched exploratory comparisons]
 E --> P[Simple pooling: promising for young contracts]
 E --> L[Local HAR: strong mature-crypto baseline]
 E --> D[Extra specialist slopes: inconclusive]
 P --> G[Independent design gate remains closed]
```

[Coverage and source rights](docs/v2/XV_DATA_COVERAGE.md) ·
[Implementation and restore procedure](docs/v2/XV_ENGINEERING.md) ·
[Completed XV checklist](docs/v2/XV_WORK_PACKAGE.md).
**66/126 canonical tasks remain validated. Schedules stay cancelled.** XV stops here;
there is no automatic new data purchase, confirmation run or model search.

The earlier [XA audit/design package](docs/v2/CROSS_ASSET_CHECKPOINT.md) is complete:
24 verified current identifiers, three absent aliases; [architecture](docs/v2/CROSS_ASSET_ARCHITECTURE.md),
[risk-study draft](docs/v2/CROSS_ASSET_EXPERT_PROTOCOL_DRAFT.md),
[solver ADR](docs/v2/CROSS_ASSET_OPTIMIZER_DESIGN.md) and
[shared/sparse expert design](docs/v2/CROSS_ASSET_MOE_EXTENSION.md).
Broader implementation and scientific promotion remain deferred.
[Additive roadmap](docs/v2/CROSS_ASSET_ROADMAP.md).

[Scope decision](docs/v2/SCOPE_DECISION_20261201.md) ·
[Evidence index](docs/v2/EVIDENCE.md) ·
[Canonical V2.2 roadmap](docs/v2/MASTER_ROADMAP.md) ·
[Implementation checklist](docs/v2/PROGRESS.md) ·
[Acceptance gates](docs/v2/GATES.md)

## What exists and what the evidence says

| Area | Established result | Remaining limit |
|---|---|---|
| Engineering | Versioned contracts, mature-only learning, signed-quantity accounting, independent risk, simulated OMS and shared BTC/ETH/SOL replay | Approximate execution/margin; no capacity certification |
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

This is the target architecture. The current offline reference covers price/perpetual
experts and portfolio infrastructure. Liquidation is a feasibility track; options,
cross-market, dynamic populations, scale certification and final integration are
deferred. [Eight detailed diagrams](docs/v2/ARCHITECTURE.md) distinguish implemented,
experimental and planned components. A future sparse MoE must route **before**
expensive inference; masking precomputed forecasts does not demonstrate compute savings.

## Cross-asset checklist and next decision

- [x] **XA0:** reconcile main, baseline tests, frozen evidence and cancelled schedules.
- [x] **XA1:** verify 24 current native identifiers and retain three absent aliases.
- [x] **XA2:** verify the free five-reference native-bar sample and publish use-specific data blockers.
- [x] **XA3–XA6:** write instrument/account, risk-study, solver and shared/sparse designs; implementation remains deferred.
- [x] **XA-LIQ:** documentary clarification and unsent provider questions; source/timing block retained.
- [x] **XA-FINAL:** publish the [checkpoint](docs/v2/CROSS_ASSET_CHECKPOINT.md), update evidence/checklists and stop.
- [x] **XC1:** clarify [contract units and dated rules](docs/v2/CONTRACT_RULES_XC.md), including unresolved historical parameters.
- [x] **XC2:** verify [September native history](docs/v2/HISTORY_AUDIT_XC.md): 3,600 matched-panel bars and 640 funding records; event/mark limitations retained.
- [x] **XC3:** publish the [minimal backtest route and readiness decision](docs/v2/BACKTEST_READINESS_XC.md).
- [ ] **Next implementation:** causal five-contract panel and target fixtures; then preregister a study. This is a separate work package.

These are completed **audit/design** deliverables, separate from the unchanged
66/126 master implementation count. XA: **15 requests / 1,507,068 bytes**; XC:
**21 requests / 188,096 bytes**; external cost **$0**. The latest sample spans
30 matched dates; this establishes coverage, not alpha or statistical power.
No fresh efficacy backtest or financial promotion.

```mermaid
flowchart LR
    Catalog["DONE: native instrument catalog"] --> Sample["DONE: five-contract September history audit"]
    Sample --> Plans["DONE: architecture and research designs"]
    Plans --> Clarify["DONE: contract clarification and readiness decision"]
    Clarify --> Approval["NEXT: causal panel and target fixtures"]
    Approval --> Future["LATER: frozen protocol and authorized study"]
```

The next prerequisite is a free authoritative answer on exact contract units,
reference definitions, historical rule versions and mark/index/funding use and
completeness. No purchase, collector, schedule, fitting or implementation follows
automatically. The native trade-variance draft remains non-runnable until its causal
coverage and precision prerequisites are resolved.

## Completed bounded checkpoint

- [x] **A:** evidence, scope, README, artifact budgets and research rules merged in [#10](https://github.com/HowardLiYH/PopAgent/pull/10).
- [x] **E:** [existing-expert diagnostic](docs/v2/EXPERT_QUALITY_DIAGNOSTIC.md) merged in [#11](https://github.com/HowardLiYH/PopAgent/pull/11); no reliable zero-control advantage.
- [x] **C:** [MPP design and precision check](docs/v2/M5_MPP_REPORT.md) merged in [#12](https://github.com/HowardLiYH/PopAgent/pull/12); primary underpowered and not run.
- [x] **B−1:** [free-source feasibility](docs/v2/L_LIQUIDATION_FEASIBILITY_FULL.md) and [conditional acquisition plan](docs/v2/RESERVOIR_ACQUISITION_PLAN.md); spend $0, stop on timing/version/mark-data blockers.
- [x] **D:** [dated operations checkpoint](docs/v2/OPERATIONS_CHECKPOINT_20261201.md); existing pilot configuration retained.
- [x] **F0:** [conditional MoE design](docs/v2/MOE_RESEARCH_PLAN.md); **F1 deferred**, no MoE experiment or implementation.

[Package checklist and stopping points](docs/v2/WORK_PACKAGE_20261201.md) govern this
sequence. The next useful step is free source clarification on original snapshot
versions/availability and compatible marks; a larger archive alone does not resolve
those gaps. Paid access, new collection, held-out outcomes, prospective activation and
MoE implementation require their own stated decisions. The January–March 2027
[confirmation reservation](configs/v2/experiments/confirmation_reservation.json)
remains disabled. No work package silently opens it or promotes a candidate.

## Current operations

**All app schedules were cancelled at the user's request.** The Binance paper schedule
and Hyperliquid health schedule remain absent; this XA package does not restart them.
The last local Binance export at **November 30, 23:49 EST / December 1, 04:49 UTC**
records a successful refresh, 4,617 observations, six missed decisions and no
predictions/fills. This is dated evidence, not current connectivity or a future run.
[Reconciliation receipt](artifacts/v2/xa0-reconcile-001/reconciliation.json).

Hyperliquid's existing collector has a **5 GB cap** and requires **5,000 usable
matched hourly rows** before its full frozen model can run. Its cancelled health
schedule stays cancelled. [Published status](pilots/hyperliquid/results/status.json)
is dated evidence, not verified live uptime. The [December 1 operations receipt](docs/v2/OPERATIONS_CHECKPOINT_20261201.md)
records recent collector activity and about 194 MB local evidence; current usable
hours were not recomputed. No collector/settings change is made here.

The prior research checkpoint and its authorized paper refresh remain historical
evidence. XA makes no operational change and preserves frozen pilot settings.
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
