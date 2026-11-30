# PopAgent V2.2 — Final Master Implementation and Research Roadmap

**Target:** Hyperliquid perpetual derivatives research, simulation, and eligible shadow/test execution  
**Repository:** [`HowardLiYH/PopAgent`](https://github.com/HowardLiYH/PopAgent)  
**Historical reference snapshot:** `main`, tree reported as `ad6a20f9807b2eeb28008b444a07fec4b0b620be` in the November 29, 2026 source review; current repo status must be reconciled in M0.  
**Status:** Consolidated implementation specification; current branch, tests, data coverage and runtime status must be reconciled before execution.  
**Version:** 2.2 · 2026-11-30 · supersedes V2.1 and the original V2 execution roadmap; preserves their technical specifications and historical evidence.

> **Core decision:** preserve PopAgent's population-learning research question, but rebuild the trading foundation. Predictive experts should estimate economically meaningful quantities and their uncertainty. A centralized portfolio optimizer and independent deterministic risk engine should control exposure, leverage, and orders. Start with a minimal reliable BTC perpetual simulator. Test core adaptive population learning as soon as a small compatible expert pool is available, with synthetic learning experiments and read-only data feasibility in parallel. Expand toward the full six-domain, multi-asset workflow through independently gated modules.

## Start here — Codex handoff and executive decision

**This document is the single authoritative prospective roadmap.** Preserve the original V2 specification and V2.1 roadmap in history; do not maintain competing active phase sequences. The consolidated plan incorporates the original detailed technical specification, both roadmap reviews, the R1–R11 experiment sequence, the independent data workstream, early joint portfolio development, the L1–L8 liquidation program, and measured scaling. Stable V2.1 task/milestone IDs are retained to avoid breaking progress tracking; the dependency graph, not numerical order, determines execution.

### Step 0 — documentation first; separate from implementation

- [ ] **DOC00** Inspect current `main`, active branches, open PRs and latest checked-in evidence. Reconcile the dated status in §2.3; do not mark unmerged or unverified tasks complete. Preserve the frozen historical reports, manifests, tests and protocols unchanged.
- [ ] **DOC01** Commit this document as `docs/v2/MASTER_ROADMAP.md`. Archive/supersede previous planning documents with a pointer, without rewriting historical experiment evidence. Use the documentation structure in §18 and the IDs in §12 as the canonical dependency/acceptance register.
- [ ] **DOC02** Update root `README.md` **first**: vision, six-domain target architecture, concise current status with dated evidence and branch links, next two acceptance milestones, five parallel tracks, milestone/scale summary, blockers and links to the master roadmap. Distinguish capacity targets from deployed capabilities. Do not make README a duplicate of this specification.
- [ ] **DOC03** Create/update `docs/v2/PROGRESS.md` and `GATES.md`, mapping every task to real evidence and distinguishing implementation, software validation, data readiness and scientific promotion. Add a concise current priority list and named blockers. Review for contradictory sequencing and broken internal links.
- [ ] **DOC04** Present the documentation diff, evidence used, open issues and next implementation PR. Commit documentation separately from code. Once the user directs execution, follow §13; do not implement new mechanisms in the README-only change. Do not automatically merge open PRs, alter collectors/automations, purchase data, sign orders or enable trading on the basis of this document.

### Immediate priorities after documentation

1. Reconcile and reuse the validated pilots; create a reliable integrated BTC replay (M0 → M1). A cash and one price-only policy are enough to pass the first hard engineering gate, not enough to claim alpha.
2. In parallel, start a controlled synthetic benchmark (M3) and independent data feasibility/collection planning (D0). Preserve the existing free-data collection and storage guard; do not bypass it. Start permitted bounded prospective collection for later domains only after coverage, retention, access and budget are understood.
3. Build **miniature PopAgent (M2)**: BTC, two economic domains, four genuinely distinct compatible mean-return experts, baseline aggregation, centralized target sizing/risk, simulated execution, ledger and matured feedback. Prove this vertical slice before adding many models. Run R1–R2; perform R3–R4 in M4 using strong flat controls.
4. **Start joint BTC/ETH/SOL portfolio development (M7) as soon as M2 interfaces are stable**. Portfolio correctness is needed for definitive multi-asset financial evaluation, not for BTC/synthetic learning studies. Develop it independently of M4/M5/M6.
5. Test specialist retention, memory, archive and compatible validated transfer (M5 / R5–R8) using the strongest validated simple or hierarchical gate. Dynamic expert admission (R9) and budget-aware learning (R10) are independent later extensions, not prerequisites for the core.
6. Expand positioning, microstructure, liquidation (L1–L8), crypto options and external derivatives (M6a/b/c) as data and evidence justify. These research branches can proceed in parallel; no costly dataset is required to develop the basic PopAgent mechanism.
7. Progressively validate the scaling track (§17), then assemble the full modular architecture (M8 / R11), test against simple strong baselines, and conduct prospective shadow evaluation (M9). Keep real order access outside the research definition of done.

**Core thesis:** investigate whether specialization-preserving adaptive populations improve non-stationary sequential prediction and decision-making, with liquidity-aware derivatives portfolio management as the application. Do not confuse the result of a single BTC strategy or data-source ablation with evidence for or against PopAgent's central learning rule.

**Full ambition vs. enabled configuration:** support six parallel predictive domains, a versioned expert registry, contextual and hierarchical aggregation, memory/transfer, calibrated forecasts, joint portfolio optimization, independent risk, realistic simulation, durable feedback and scalable operations. Only evidence-supported modules belong in the default configuration. Every hypothesis should be investigated or explicitly deferred with evidence; successful system integration does not imply all optional mechanisms work. No live execution, purchases or calendar commitments are authorized here.

**Read in this order:** §2.3 for dated status, §12 for dependencies and task IDs, §13 for the immediate sprint, §17 for scaling, §18 for documentation and execution handoff. §§1–11 and 14–16 preserve the detailed technical specification and reference material. The earlier source audit and external references are inherited; no new repository test runs, fresh live status check, provider verification or financial results were performed for this consolidation.

## Contents

1. [Objectives and scope](#1-objectives-and-scope)
2. [Audit and migration of the existing project](#2-audit-and-migration-of-the-existing-project)
3. [Full target architecture](#3-full-target-architecture)
4. [Repository structure and module boundaries](#4-repository-structure-and-module-boundaries)
5. [Data acquisition and point-in-time storage](#5-data-acquisition-and-point-in-time-storage)
6. [Derivatives and market intelligence](#6-derivatives-and-market-intelligence)
7. [Hierarchical expert population](#7-hierarchical-expert-population)
8. [Online learning, memory, and knowledge transfer](#8-online-learning-memory-and-knowledge-transfer)
9. [Portfolio construction, leverage, and risk](#9-portfolio-construction-leverage-and-risk)
10. [Simulation and execution](#10-simulation-and-execution)
11. [Research evaluation and ablations](#11-research-evaluation-and-ablations)
12. [Master implementation roadmap, task IDs and gates](#12-master-implementation-roadmap--from-small-scale-research-to-the-full-system)
13. [Immediate sprint: PRs, exact next actions and golden fixture](#13-immediate-implementation-sprint--exact-next-actions)
14. [Testing, reproducibility, and operations](#14-testing-reproducibility-and-operations)
15. [Research direction and decision gates](#15-research-direction-and-decision-gates)
16. [References and documentation](#16-references-and-documentation)
17. [Systems, scaling and operational reliability](#17-systems-scaling-and-operational-reliability)
18. [Documentation and Codex execution handoff](#18-documentation-and-codex-execution-handoff)

---

## 1. Objectives and scope

### 1.1 What PopAgent V2 should do

At each decision timestamp, using only information then available, the system should:

1. Observe multi-market prices, liquidity, derivatives positioning, and market state.
2. Estimate potential liquidation pressure, dealer-hedging pressure, carry, and price-impact conditions, together with uncertainty.
3. Produce per-asset, per-horizon probabilistic forecasts from multiple economically distinct predictive domains.
4. Adaptively combine experts according to their demonstrated competence in the current context; preserve inactive specialists for future recurring regimes.
5. Determine which eligible assets to hold, signed exposure (long, short, or flat), target position quantity and notional, and permissible leverage/margin settings.
6. Evaluate mandatory portfolio-wide risk constraints, then generate execution instructions through a venue-independent interface.
7. Reconcile simulated or authorized test fills, mark-to-market equity, funding, fees, margin, and realized PnL.
8. Update models and expert evidence only once the associated outcomes are observable; record all decisions, including abstentions and failures.

### 1.2 Research questions (stable IDs; RQ4–RQ5 prioritized on the core learning track)

| ID | Question | Minimum convincing evidence |
|---|---|---|
| RQ1 | Do perpetual positioning and microstructure features provide incremental predictive information beyond price and volume? | Matched chronological feature ablations and predictive metrics |
| RQ2 | Do point-in-time liquidation maps improve estimates of cluster-hit risk, cascade risk, or tail losses? | Comparison against distance/volatility/OI-only baselines, coverage reporting, prospective evaluation |
| RQ3 | Do options positioning proxies add information, particularly through interactions with liquidity and liquidation exposure? | Robustness to alternative dealer-inventory assumptions; incremental held-out value |
| RQ4 | Does hierarchical contextual aggregation outperform a flat ensemble or single model? | Equal data, budget, forecast targets and risk policy; paired comparisons |
| RQ5 | Can specialization-preserving memory and gated transfer improve recovery under recurring regimes without introducing selection bias? | Controlled recurring-regime experiments, ablations, and prospective observations |
| RQ6 | Does the complete system improve net risk-adjusted portfolio utility under realistic costs and constraints? | Realized equity-return metrics, risk-matched benchmarks, robust simulation and shadow evidence |

These are hypotheses, not established advantages. In particular, do **not** claim that large liquidation concentrations attract price, that market makers deliberately target specific accounts, or that public options flow reveals a particular dealer's net inventory. The market-information questions are descriptive/predictive; causal claims would require a separate identification strategy. The original IDs are retained for traceability; implementation order follows §12, not the numerical order of RQ IDs.

### 1.3 Initial boundaries

| Dimension | Small research sandbox (M2–M4; M1 is narrower) | Later, subject to evidence |
|---|---|---|
| Execution instrument | BTC linear perpetual, Hyperliquid main perp market data | ETH, SOL, then liquid eligible assets; HYPE and other instruments after independent validation |
| Environment | Local historical replay and paper simulator; read-only data | Prospective shadow monitoring and authorized test environment; live deployment only after eligibility/compliance and independent review |
| Decision horizons | 1h and 4h return forecasts; 5–15 min liquidation event forecasts when data supports them | Multiple horizons; event-driven short-horizon execution and MPC |
| Portfolio | One asset initially; signed quantity and equity ledger | Joint multi-asset optimization and correlation-aware risk |
| Expert models | Price-only baseline; funding/OI; book/flow models; liquidation model if point-in-time data exists | Crypto options, cross-market US derivatives, richer specialist models |
| Learning | Equal weight, fixed-share, discounted/contextual baseline | Hierarchical gating, memory, and validated transfer |
| LLM | Offline hypothesis generation and optional timestamped text extraction | Proven incremental utility only; never final authority over order routing, risk, or numeric leverage |

**Safety and access boundary:** public data access and order-routing authorization are different. Confirm current exchange terms, applicable derivatives laws and eligibility before enabling any signed order endpoint. The plan defaults to `replay` and `shadow` with no credentials or order submission. No circumvention of geographic or regulatory restrictions. Testnet access is not assumed to be universally authorized. This specification is research engineering, not a recommendation to take leveraged positions.

## 2. Audit and migration of the existing project

### 2.1 Source-review findings

The following issues were identified in the inspected repository. They concern specific code paths; a fresh audit of all active entrypoints and tests is required before claiming every path is affected. Existing v1 results should be treated as exploratory, not reliable financial evidence.

| Priority | Existing location | Finding | Required action |
|---|---|---|---|
| P0 | [`population/selector_workflow.py` L543–674](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/population/selector_workflow.py#L543-L674) | Surrogate PnL uses recent price return, hardcoded method-synergy bonuses, artificial risk clipping, positive reward for abstention, random noise | Remove from financial experiments. If retained, label as synthetic mechanism smoke test. Compute outcomes from precommitted forecasts/actions and subsequent observations. |
| P0 | [`population/selector_workflow.py` L449–542](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/population/selector_workflow.py#L449-L542) | Optional real pipeline executor; fallback evaluation may use proxy/expected PnL | Eliminate silent fallback. Missing implementation or data must yield explicit unavailable state. |
| P0 | [`backtesting/engine.py` L370–443, L800–900](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/backtesting/engine.py#L370-L443) | Pipelines evaluated and winner selected before submission; reward semantics and timing conflate prediction and outcome | Replace with deterministic event sequence. No realized current/future reward can select a decision for an earlier timestamp. |
| P0 | [`backtesting/engine.py` L609–649, L1272–1309](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/backtesting/engine.py#L1272-L1309) | Direction derived from pipeline PnL; positive short-strategy PnL can map to long; multi-asset leverage hardcoded to 3 | Explicit signed targets based on prospective forecasts and optimizer. Never infer direction from realized reward. |
| P0 | [`backtesting/executor.py`](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/backtesting/executor.py) | Simplified liquidation; touch-to-fill limits; ambiguous OHLC TP/SL ordering; PnL uses capital at close, not entry quantity; missing funding and fees in inspected close logic | Quantity-based event-driven ledger, realistic fills, exchange-specific risk and funding, conservative ambiguity policy. |
| P0 | [`models.py`](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/models.py), [`services/order_manager.py` L103–153](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/services/order_manager.py#L103-L153) | ExecutionSummary lacks explicit symbol; position_size is used as capital fraction in one path and order quantity in another; direction/order-type normalization concerns | Replace with typed units, instrument IDs, validated enums, explicit target and delta quantity; no default asset. |
| P0 | [`backtesting/engine.py` L159–245, L1055–1080](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/backtesting/engine.py#L1055-L1080) | Trade/pipeline PnLs used as inputs to Sharpe or drawdown; not regular marked portfolio returns | Calculate metrics from audited portfolio equity time series and separately report expert forecast scores. |
| P0 | [`inventory/researcher/forecasting.py`](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/inventory/researcher/forecasting.py), [`inventory/researcher/calibration.py`](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/inventory/researcher/calibration.py) | ARIMAX/TFT and conformal methods are surrogates; forecast shrinkage is not fitted conformal calibration | Rename proxies transparently or implement actual algorithms and calibration with held-out/prequential residuals. |
| P1 | [`population/selector.py` L267–390](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/population/selector.py#L267-L390) | Shared pipeline reward updates every method; binary success/pseudo-counts obscure payoff size; multi-step credit assignment not tied to stable decision/outcome IDs | Use typed prediction tasks, proper scoring rules, explicit delayed feedback and independently evaluated experts. Retain original selector as baseline. |
| P1 | [`population/selector.py` L453–490, L642–656](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/population/selector.py#L453-L490) | Soft transfer of preference and Beta parameters from global best can spread correlated evidence and erase specialists | Remove unconditional transfer from default; test gated parameter transfer against no transfer and hierarchical pooling. |
| P1 | [`optimization/inventory_pruning.py`](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/optimization/inventory_pruning.py) | Usage/success thresholds can remove under-observed methods | Freeze registry in primary experiments. Replace outcome-based permanent deletion with reversible archive and shadow evaluation. |
| P1 | [`population/inventories.py`](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/population/inventories.py) | Features, forecasting, execution and safety mixed as selectable methods; inventory names may not map to actual implementations | Introduce typed registry by domain and prediction contract; mandatory risk checks are not expert arms. |
| P1 | [`agents/trader.py`](https://github.com/HowardLiYH/PopAgent/blob/main/trading_agents/agents/trader.py) | Natural-language proposal and confidence-driven size/leverage; fallback can imply short if not BUY | Replace numerical trading decisions with optimizer; explicit FLAT; validate all quantities and confidence semantics. |
| P2 | `data_pipeline/`, `services/`, `dashboard/`, `paper/` | Existing useful infrastructure but coupled to old interfaces | Reuse adapters, logging and UI selectively, after causality and schema review. Update paper claims only after valid experiments. |

### 2.2 Migration strategy

- [ ] Tag the reviewed v1 state or record exact commit/tree identifiers; preserve configs and original experimental artifacts for reproducibility.
- [ ] Create a separate implementation branch such as `v2/derivatives-foundation`. Do not overwrite published results.
- [ ] Freeze the original algorithm as `legacy_popagent` (explicitly labeled) and disable legacy simulated reward in the default financial CLI.
- [ ] Introduce a new `trading_agents/v2/` namespace initially. Migrate modules once interfaces and tests stabilize; avoid a big-bang rewrite.
- [ ] Record an ADR (architecture decision record) for signed quantity accounting, event timing, exchange adapters, and the expert interface.
- [ ] Keep only genuine, causally evaluated implementations in the v2 registry. Feature-aligned online learning can be tested, but feature variability alone does not prove that faster refitting improves forecasts.
- [ ] Run legacy unit tests for regression information, not as proof that v2 is economically correct. Add dedicated v2 invariants and integration tests.

### 2.3 Dated pilot status and migration decisions

**Evidence basis:** the previously retrieved November 30 README on `main` (blob `60afa6103d773905c9131b76ce9b3893c386cc7b`), [PR #4](https://github.com/HowardLiYH/PopAgent/pull/4), [PR #5](https://github.com/HowardLiYH/PopAgent/pull/5), and the supplied reviews. This is a snapshot, not a live status claim. Re-fetch the current README/PRs and latest run artifacts in DOC00/F00. PR #4 was open against `main`; PR #5 was open and stacked on the PR #4 branch. The inspected `main` had no integrated `trading_agents/v2/` runtime. Do not infer pilot code is merged.

| Pilot/evidence | What was reported | Implication for V2 |
|---|---|---|
| Corrected free historical pilot | Signed-quantity, chronological price/funding/flow evaluations with fees and funding; primary flow-addition gate did not pass | Reuse audited primitives and negative evidence, not an alpha claim |
| BTC/ETH/SOL robustness | Encouraging BTC window replicated, broader asset robustness did not; sensitivity to costs/delay | Keep independent asset tests distinct from joint portfolio construction |
| Liquidation feasibility | 13 sparse snapshot dates; timestamp/availability and coverage insufficient for credible daily predictive research | Preserve prototype as feasibility, not historical signal proof |
| Binance forward runner | Setup validation recorded 28 relevant tests; HTTP 451, automation paused at user request | Do not resume, circumvent access restrictions or combine with Hyperliquid results |
| Hyperliquid collector | Read-only BTC/ETH/SOL trades/contexts, candle/funding refresh; setup recorded 4,987 candles and 4,989 funding events per asset; 16 tests; a sampled minute reconciled trade counts/volumes | Preserve raw files, hashes, coverage and source locks; verify current collection independently |
| Hyperliquid diagnostic | 359 matched 4h decisions per asset; tested models slightly worse than zero-return MSE; six adjusted intervals included zero | Negative/inconclusive predictive evidence, not a test of hierarchy or model memory |
| Frozen full Hyperliquid candidate | Requires 5,000 **usable matched** rows and three price/price+funding/price+funding+flow forecasts; diagnostic used separate 3,000-row training minimum and two forecasts | Preserve both experiments as different protocols; no lowering threshold or retrospective model substitution |
| Storage and runtime | Local collector depends on host awake/connected, 5 GB stop limit, existing hourly supervision; external pilot spend reported $0 | Retention, backup and recovery planning is a P0 parallel task; no unapproved spending or cap changes |

Sources: [README](https://github.com/HowardLiYH/PopAgent/blob/main/README.md), [free pilot results](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/results/STAGE2_RESULTS.md), [robustness report](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/equal_robustness/results/FINAL_ROBUSTNESS.md), [liquidation audit](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/results/STAGE3_LIQUIDATION.md), [Hyperliquid setup](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/SETUP_REPORT.md), [coverage checkpoint](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/status.json). One supplied review reports a later checkpoint of 5,002 candles/5,004 funding events per asset and zero matched hourly flow/forward predictions; that checkpoint was not independently refreshed for V2.2. Do not substitute those counts for current observations.

**Migration checklist:**

- [ ] **F07** Review PR #4 against the actual base, tests and evidence; resolve conflicts without rewriting frozen reports or raw data. Preserve immutable commit references and source locks. Review PR #5 against its stacked parent; after approved integration of PR #4, reconcile/rebase/retarget PR #5 in a way that preserves history and evidence. No automatic merge or force push. If already merged or superseded, update the migration map instead.
- [ ] **F08** Map each pilot artifact/component to its destination contract: data adapter, point-in-time feature generation, label queue, signed ledger, costs, risk/OMS, forecasting and evaluation. Classify `reuse unchanged`, `wrap`, `port + test`, `retain only as pilot`, or `reject`; link tests for each. Use adapters and regression fixtures rather than duplicate business logic. Verify v2 and legacy defaults cannot cross-call synthetic reward or order endpoints.
- [ ] **F09** Establish distinct configurations/run IDs for (a) tiny engineering replay, (b) exploratory learning/development, (c) confirmatory historical test, (d) existing frozen forward experiment, and (e) later prospective shadow. Do not change old protocols to accelerate activation. A separately registered simpler BTC experiment can use a justified sample size and available price/funding data; it is not a replacement for the frozen three-component candidate.

## 3. Full target architecture

```mermaid
flowchart TD
    subgraph D[1. Multi-market data]
        HL[Hyperliquid perps and position snapshots]
        SP[Spot and cross-venue perps]
        OP[Crypto options and CME derivatives]
        US[US equity/index options, ETF flows, off-exchange trades]
        NEWS[Optional macro and news]
    end
    HL --> ING
    SP --> ING
    OP --> ING
    US --> ING
    NEWS --> ING
    ING[2. Event ingestion, UTC alignment, point-in-time storage]
    ING --> QC[Quality, freshness, metadata and coverage checks]
    QC --> FS[3. Feature and state store]
    FS --> LIQ[Liquidation dynamics]
    FS --> HEDGE[Options and hedging]
    FS --> MICRO[Microstructure]
    FS --> CARRY[Funding and positioning]
    FS --> CROSS[Cross-market]
    FS --> PRICE[Statistical price]
    LIQ --> DOMAIN[4. Domain predictions and within-domain aggregation]
    HEDGE --> DOMAIN
    MICRO --> DOMAIN
    CARRY --> DOMAIN
    CROSS --> DOMAIN
    PRICE --> DOMAIN
    DOMAIN --> POP[5. PopAgent contextual global aggregator]
    POP --> JOINT[6. Return distributions, covariance, tail scenarios and costs]
    JOINT --> OPT[7. Portfolio optimizer: signed exposures]
    STATE[Reconciled equity, positions, pending orders] --> OPT
    OPT --> RISK[8. Independent deterministic risk engine]
    STATE --> RISK
    RISK -->|Approved intent| OMS[9. Order management and venue adapter]
    RISK -->|Rejected or stale| HOLD[No new risk / predefined safe action]
    OMS --> SIM[Replay simulator or eligible test adapter]
    SIM --> LEDGER[10. Immutable event and evidence ledger]
    LEDGER --> STATE
    LEDGER --> LABELS[11. Mature outcomes and attribution]
    LABELS --> DOMAIN
    LABELS --> POP
    LABELS --> MEMORY[Versioned specialist evidence and archive]
    MEMORY --> POP
    subgraph OFF[Offline research loop]
        IDEA[Hypotheses and candidate models] --> VALID[Prospective sandbox and frozen validation]
        VALID --> REG[Approved expert registry]
    end
    REG --> DOMAIN
    LEDGER --> VALID
    OPS[Shared operations: durable storage, bounded scheduling, monitoring and recovery] -.-> ING
    OPS -.-> POP
    OPS -.-> STATE
    OPS -.-> LEDGER
```

There are **six parallel predictive domains**, not six serial stages. Each domain can contain several models. Data ingestion, accounting, risk control, portfolio optimization, and execution are centralized modules with tests, not competing autonomous agents. Domains may output different intermediate quantities; the global aggregator may pool only predictions of compatible targets or use a separately trained, causal downstream mapping.

### 3.1 Runtime clocks

| Clock | Proposed cadence | Role |
|---|---|---|
| Market ingestion | Event-driven | Raw trades, book updates, context and account state |
| Risk and reconciliation | Event-driven | Observe own positions, outstanding orders, margin and stale feed state |
| Microstructure aggregation | 1s/1min where history supports it | Build depth, flow, spread and impact features |
| Liquidation prediction | 5–15min initially | Cluster proximity, hit and conditional cascade probabilities |
| Return / portfolio decision | 1h/4h initial research configuration | Predict and rebalance at fixed decision times |
| Model update | When label matures; scheduled refits by model | Prevent future-label leakage and repeated correlated updates |
| Structural learning | Slower; predeclared admission windows | Expert versions, archive and transfer experiments |

These frequencies are implementation defaults, not empirically optimal. Do not force every signal to be recomputed or traded at the same rate.

### 3.2 First integrated vertical slice: miniature PopAgent (M2)

```mermaid
flowchart TD
    B[BTC price volume and funding] --> PIT[Point-in-time feature snapshot]
    PIT --> P1[Price Ridge]
    PIT --> P2[Momentum or reversal mean-return model]
    PIT --> F1[Price plus funding Ridge]
    PIT --> F2[Distinct funding or carry-conditioned return model]
    P1 --> A[Price domain aggregation]
    P2 --> A
    F1 --> C[Positioning domain aggregation]
    F2 --> C
    A --> G[Global aggregation]
    C --> G
    G --> O[Single-asset signed target optimizer]
    O --> R[Mandatory deterministic risk]
    R --> S[Simulated OMS and fills]
    S --> L[Reconciled ledger]
    L --> Y[Mature outcome and forecast scoring]
    Y --> G
    Y --> A
    Y --> C
    Y --> REG[Versioned expert evidence and optional updates]
    REG --> P1
    REG --> F1
```

The minimum integrated runtime uses the same contracts and orchestration as the full architecture. Begin with equal weights, then Hedge/fixed-share; context and hierarchical learning are controlled R3/R4 comparisons, not mandatory complexity for M2. Every expert emits the same BTC simple 4h mark-to-mark return estimate (unless explicitly using a separate target contract). A pure expected funding cost is passed to the optimizer, not averaged with return. Funding/positioning experts may use funding as a predictive input, but forecast price return and estimate funding separately. At first, freeze base models or match refit schedules across gates. If mark history or positioning features are inadequate, block the corresponding real-data test; run a price-only vertical slice and synthetic two-domain version instead. Do not mislabel two copies of the same model as independent specialists.

### 3.3 Optional modules and control plane

The six domains operate in parallel; target-specific masks and freshness limits determine eligibility. Versioned registry admission, inference scheduling and model updates belong to a control plane that cannot bypass independent risk. A model registry publishes only validated, versioned artifacts; a decision snapshot pins a data watermark, model versions, eligible forecast IDs and account state version. Evidence from every matured forecast is recorded even for unselected experts when computed within the declared budget. If all predictions are unavailable or invalid, use an explicit no-new-risk policy, not an arbitrary default direction. Storage, queues, supervision and recovery are shared supporting infrastructure (§17).

## 4. Repository structure and module boundaries

Proposed layout (new paths, not existing files):

```text
trading_agents/v2/
  config.py                   # Validated, immutable run configuration
  contracts.py                # Typed market, forecast, order and outcome schemas
  clock.py                    # Event-time and availability-time ordering
  data/
    adapters/
      hyperliquid.py          # Read-only REST / WebSocket
      hyperliquid_archive.py
      deribit.py
      cross_venue.py
      traditional.py
    catalog.py                # Instrument metadata and versioned units
    store.py                  # Arrow/Parquet partitions and manifests
    quality.py                # Gaps, duplicates, staleness, coverage
    point_in_time.py          # Availability-time as-of joins
    replay.py                 # Deterministic feed merge
  features/
    price.py
    perps.py                  # Funding, OI, basis, mark/oracle
    microstructure.py
    liquidation.py
    options.py
    cross_market.py
    regime.py
  experts/
    base.py                   # Predict / observe / snapshot / restore
    registry.py               # Versioned candidate/active/dormant registry
    price/
    carry/
    microstructure/
    liquidation/
    options/
    cross_market/
  learning/
    fixed_share.py
    contextual.py
    hierarchy.py
    memory.py
    transfer.py
    calibration.py
    attribution.py
  portfolio/
    state.py
    covariance.py
    scenarios.py
    optimizer.py
    leverage.py
  risk/
    margin.py
    liquidation.py
    limits.py
    stress.py
    circuit_breaker.py
  execution/
    intents.py
    oms.py
    ledger.py
    simulator.py
    adapter.py
    hyperliquid_readonly.py
    hyperliquid_testnet.py     # Disabled by default; eligibility gate
  evaluation/
    splits.py
    labels.py
    metrics.py
    baselines.py
    ablations.py
    report.py
  cli.py
configs/v2/
  btc_replay.yaml
  multi_asset_replay.yaml
  synthetic_regimes.yaml
  shadow.yaml
  experiments/
tests/v2/
  unit/
  integration/
  leakage/
  golden/
  research/
docs/v2/
  ARCHITECTURE.md
  DATA_DICTIONARY.md
  EXPERIMENT_PROTOCOL.md
  ADR/
artifacts/v2/                 # Run manifests and reports; large data excluded from Git
```

Use the existing Python project, with incremental dependencies: NumPy, pandas or Polars (choose one primary frame API), PyArrow/Parquet, DuckDB for research queries, Pydantic or frozen dataclasses with runtime validation, scikit-learn, SciPy, CVXPY, pytest and property-based tests. Add LightGBM, statsmodels, or other libraries only when the corresponding expert enters a planned experiment. Pin dependency versions; keep optional data and model extras separate. Start on one machine, not a distributed streaming stack.

### 4.1 Typed contracts

Canonical timestamps are UTC milliseconds or nanoseconds with explicit schema units; all prices, base quantities, quote notionals and returns have defined units. Store exact exchange decimals at ingestion and round order quantities/prices only using current instrument precision. Numerical research may use float64; exchange/accounting tests must specify tolerances.

```python
@dataclass(frozen=True)
class InstrumentKey:
    venue: str
    market: str            # perp, spot, option, future
    instrument_id: str    # venue-native identifier, never guessed
    underlying: str
    quote_currency: str
    settlement_currency: str

@dataclass(frozen=True)
class MarketEvent:
    event_id: str
    instrument: InstrumentKey
    event_time_utc: datetime
    available_at_utc: datetime
    received_at_utc: datetime
    source: str
    schema_version: str
    event_type: str
    payload: Mapping[str, Any]
    quality_flags: tuple[str, ...]

@dataclass(frozen=True)
class Forecast:
    forecast_id: str
    expert_id: str
    expert_version: str
    instrument: InstrumentKey
    asof: datetime
    target_id: str         # e.g. mark_return_4h, cluster_hit_15m
    horizon_seconds: int
    distribution: Mapping[str, Any]  # typed by target registry
    uncertainty: Mapping[str, float]
    feature_snapshot_id: str
    data_coverage: float | None
    valid_until: datetime

@dataclass(frozen=True)
class PortfolioTarget:
    decision_id: str
    asof: datetime
    instrument: InstrumentKey
    target_quantity_base: Decimal   # signed, positive long / negative short
    target_notional_usd: Decimal    # signed; mark/reference defined
    target_weight: float            # signed notional / equity
    leverage_setting: int           # exchange setting, not effective leverage
    margin_mode: str                # cross / isolated; validated enum
    forecast_ids: tuple[str, ...]
    risk_snapshot_id: str

@dataclass(frozen=True)
class OrderIntent:
    intent_id: str
    decision_id: str
    instrument: InstrumentKey
    side: str              # BUY or SELL; not inferred from profit
    quantity_base: Decimal # nonnegative; delta from reconciled position
    limit_price: Decimal | None
    time_in_force: str
    reduce_only: bool
    expires_at: datetime
```

Additional required types: `BookSnapshot`, `Trade`, `PerpContext`, `PositionSnapshot`, `OptionQuote`, `FundingEvent`, `Fill`, `PositionState`, `AccountState`, `RiskDecision`, `Outcome`, `ExpertEvidence`, `RunManifest`. Validate schemas at ingestion and at module boundaries. Never pass free-form LLM text directly to OMS. No default asset, direction or quantity on parse failure.

## 5. Data acquisition and point-in-time storage

### 5.1 Source hierarchy and feasibility

| Dataset | Candidate source | Fields | Priority / decision |
|---|---|---|---|
| Hyperliquid asset contexts | Official `metaAndAssetCtxs`, historical asset contexts | mark, oracle, funding, OI, volume, instrument metadata | P0; collect first |
| Hyperliquid trades | WebSocket trades, historical node fills | execution price/size, time, aggressor when documented, IDs | P0; validate dedup and side conventions |
| Hyperliquid L2 books | WebSocket `l2Book`, archive | bid/ask levels, depth, timestamp | P0; distinguish snapshots from true event-level updates |
| Hyperliquid funding settlements | `fundingHistory`; account funding in eligible environments | realized rate, funding time, relevant oracle | P0; hourly accounting |
| Position snapshots | Known-address `clearinghouseState`; indexed historical snapshots or reconstructed state | signed quantity, entry, liquidation estimate, margin mode, account state | P0 data feasibility target, **blocker for historical liquidation modeling only** |
| Cross-venue crypto perps and spot | Exchange public feeds; historical vendors such as Tardis | OI, funding, basis, trades, books | P1; compare coverage, costs and licensing |
| BTC/ETH options | Deribit API and licensed historical archives; CME | instrument/expiry/strike, side, OI, quotes, IV, Greeks | P1; capture entire point-in-time chain |
| US crypto-linked options/ETFs | Unusual Whales, exchange/licensed data, official ETF disclosures | IBIT and other crypto-linked options, flow, OI, ETF flows | P2; verify real-time vs delayed timestamps and coverage |
| Broad US derivatives | CME, Cboe/licensed options feeds, Unusual Whales | SPX/QQQ gamma proxies, VIX, Nasdaq/S&P futures, rates | P2; test incremental crypto information |
| Off-exchange US prints | Licensed trade data / provider | execution time, reported time, price, size, venue flags | P2; no assumption of participant identity or direction |
| Institutional reports | CFTC COT releases | report position, publication time, category | P2; low-frequency only, publication lag |
| News and macro | Existing pipeline, release calendars, licensed feeds | article timestamp/first observed, macro releases | P3; do not make LLM sentiment the first feature investment |

Official Hyperliquid documentation describes archived L2 snapshots, asset contexts and separate historical node-fill datasets, and warns about gaps/delays [1–4]. Querying an address does not create a complete historical market-wide position dataset. Set coverage and feasibility checks before investing in a liquidation model. An archive of fills alone may be insufficient to reconstruct historical cross-margin account state without starting state and collateral/ledger events.

### 5.2 Data feasibility audit — first practical task

- [ ] Fetch a small read-only sample of BTC trades, L2 snapshots, contexts, funding history and instrument metadata. Save raw examples with schema versions.
- [ ] Determine accessible date ranges, sampling intervals, gaps, historical prices and fees (where known), rate limits, and data transfer/storage estimates.
- [ ] Inventory the currently available position-indexing providers or datasets. Request a **sample historical point-in-time liquidation snapshot**, coverage definition, treatment of cross margin and data revision policy.
- [ ] Compare direct exchange-reported liquidation estimates with a sample of provider maps. Record observed, modeled and missing coverage separately.
- [ ] Verify whether historical mark/oracle values at liquidation/funding events are available at adequate resolution. If not, flag simulation fidelity limitations.
- [ ] Audit Deribit historical OI, Greeks, quote/flow availability and unit conventions before adding options data.
- [ ] Decide purchase thresholds only after evidence of data usefulness and licensing terms. No provider subscription or cost commitment is assumed here.

Deliver `docs/v2/DATA_FEASIBILITY.md` with source, required fields, earliest/latest verified timestamp, gaps, resolution, quote units, allowed use, acquisition method and estimated storage/egress. If historical liquidation coverage is unavailable, proceed with a **prospective collector and synthetic liquidation scenarios**, not retrospectively fabricated heatmaps. Begin recording lawful read-only public aggregate observations early because prospective history cannot be recovered later.

### 5.3 Storage and temporal semantics

```text
raw/{source}/{dataset}/date=YYYY-MM-DD/hour=HH/*.parquet
normalized/{dataset}/venue=.../asset=.../date=.../*.parquet
features/{feature_version}/asset=.../date=.../*.parquet
manifests/{dataset_version}.json
runs/{run_id}/{config,metrics,forecasts,decisions,fills,equity,evidence}.parquet
```

Required fields: `event_time`, `available_at`, `received_at`, source/version, instrument ID, sequence or deterministic event identity, original units, quality flags. `event_time` is economic occurrence; `available_at` is when a strategy could reasonably know it; `received_at` records our actual ingestion time. Historical simulated availability must use documented publication latency or an explicitly conservative estimate. Revisions are append-only. Do not use revised values before their original release time.

- Join using `available_at <= decision_time` with per-source staleness limits. Historical normalization, imputation, scaling, PCA, covariance, HMM parameters, and volatility surfaces must be fitted on past observations only.
- Keep raw source payloads for audits, normalized events for replay, and immutable feature snapshots for decision attribution.
- Track sequence gaps and duplicates; reconnect with snapshots and backfill where available; do not pretend missing events are zero flow. L2 snapshots cannot identify all cancellations or queue events. Label book changes as snapshot-derived proxies when applicable.
- Distinguish market calendars: crypto runs continuously; US options/ETFs have exchange hours, holidays, DST, and release delays. Use an explicit session calendar and age-of-last-update feature; do not forward-fill stale signals as though they were fresh.
- Universe membership, contract expirations, delistings, symbol mapping, margin tables, fee tiers and venue changes are versioned point-in-time metadata. Avoid survivorship bias.
- Credential-free read-only collection is separate from any authenticated adapter. Do not store keys, wallet secrets, or unnecessary identity information in the dataset; aggregate position exposure and pseudonymize identifiers for deduplication.

### 5.4 Data acceptance gate

For each dataset, validate timestamp ordering, units, deduplication, instrument coverage and sampling; publish a gap manifest and missingness per feature. Select minimum coverage and staleness thresholds **before** evaluation based on dataset characteristics. If a feature is not available, mark it absent and mask dependent experts. Never silently substitute a random number or oracle label.

### 5.5 Independent data workstream and backlog

No single dataset may silently gate every track. The existing frozen full candidate needs 5,000 usable matched training rows, not 5,000 raw candles. At one complete hourly observation per hour this alone is about 208.3 days, before warm-up, gaps, feature lookback, fitting cutoffs and validation. Keep the candidate frozen and report days/coverage as actual observations accumulate; no calendar guarantee. A separate development baseline and the synthetic learner need not wait.

| Dataset / dependency | Dated status or feasibility | Next bounded action | Unlocks / blocks |
|---|---|---|---|
| Historical OHLCV | Pilot sample reported; verify raw retention | Hash and archive fixture, check gaps, candle completion | Price baseline; smoke test if timing is valid |
| Funding settlements and historical mark/oracle | Funding history reported; settlement reference evidence incomplete | Verify exact settlement-time reference and historical mark, no substitute current values | Funding-enabled accounting and common mark-return target |
| Signed trades / hourly flow | Prospective trades collected; matched hours must be checked | Reconcile counts and volumes with finalized candles, documented units/aggressor side | Frozen three-component candidate only after matched sample gate |
| OI/basis/context | Public contexts collected prospectively | Store timestamped context and gap/age masks; check history | Positioning and regime features |
| L2 | Not complete in reviewed pilot | Bounded read-only sample/coverage audit; log snapshot vs event semantics | Microstructure, impact and better fills |
| Aggregate liquidation snapshots and event labels | Sparse prototypes | Audit legitimate indexing/sample, cross-margin metadata, coverage denominator, timestamps; bounded aggregate collection if feasible | L1–L8 real-data claims only with relevant evidence |
| Crypto options chain | Not implemented in reviewed status | Deribit/CME sample and license audit; record expired contracts, IV/OI/Greeks and availability | Options RQ3; independent of liquidation if needed |
| Crypto-linked ETFs/US options/CME | Not implemented | Prioritize direct exposures; audit sessions, release delays and budget | Cross-market feature groups |
| Broad US options/off-exchange | Not implemented | Only after direct-source hypotheses and licensing/quality checks | Later marginal-value studies |

- [ ] **D05** Maintain dataset-specific readiness matrix: raw rows, usable rows after warmup/masks, common window, mature labels, effective sample count, units, gaps, source version, observed/estimated timestamps, license and cost. Update dated checkpoint without changing frozen lock/config. Missingness stays missing, never zero flow.
- [ ] **D06** Measure bytes/day, peak event rate and host uptime on actual collector; plan capped retention, checksum-verified archival, recovery and capacity review (§17). Preserve existing 5 GB guard until a reviewed replacement is approved. Never silently drop unrecoverable data or delete frozen evidence.
- [ ] **D07** Prepare bounded sampling plans for L2, aggregate liquidation positions and crypto options now, even before their predictors are implemented. Check legal access, rate limits, provenance, storage and user budget first; new recurring jobs, paid data or expanded retention require explicit operational approval. Collect only relevant aggregate research information, not unnecessary individual identities.
- [ ] **D08** Verify historical funding/oracle and matching gate for the original forward candidate. If blocked, keep it inactive, publish coverage, and continue independent studies. Any prospective trial of a simpler model receives a new protocol ID, training minimum justified before evaluation, own immutable journal and no pooling with old pilots.

**Gate GD:** each dataset has explicit `READY`, `PARTIAL`, `BLOCKED`, `DEFERRED` or `REJECTED` status, verified manifests, coverage/licensing/retention checks, and documented downstream dependencies. Partial historical data may support prototypes or synthetic scenario construction but not unsupported empirical predictions.

## 6. Derivatives and market intelligence

### 6.1 Perpetual funding and positioning (first intelligence module)

Compute causally:

- Mark, oracle, last trade, midprice, and mark-to-oracle deviation.
- Funding rate, rolling averages/changes, funding dispersion across venues, cumulative realized funding over a holding interval, and predicted future funding (separate from realized settlement).
- OI in native quantity and normalized notional; relative OI changes, OI relative to volume, and changes adjusted for price. Every open contract has both a long and short; OI does not identify the aggressor or directional conviction alone.
- Perp-to-spot basis, dated futures basis where available, annualized carry only for a well-defined maturity/rate convention, positioning proxies and realized liquidation counts.
- Account-level long/short count ratios, if available, with sampling biases explicitly labeled; do not confuse counts, net exposures and notional.

Features from US/CME and crypto venues must use a common economic convention. A carry model should distinguish predicted directional returns from expected holding costs; a spot/futures basis strategy requires a hedge leg, not merely a leveraged perpetual position. [6, 11]

### 6.2 Market microstructure

| Feature | Implementation | Important caveat |
|---|---|---|
| Spread | `(ask - bid) / mid` | Quote timestamps and crossed books |
| Depth | Cumulative bid/ask USD notional within 10/25/50 bps | Displayed, cancelable liquidity only |
| Book imbalance | `(bid_depth - ask_depth)/(bid_depth + ask_depth)` | Missing or zero denominator handled explicitly |
| Microprice | `(ask * bid_size + bid * ask_size)/(bid_size + ask_size)` | Top-of-book proxy, not guaranteed fair value |
| Signed trade flow / CVD | Signed executed notional using verified aggressor conventions | Do not infer side from unrelated labels |
| OFI | Changes in best bid/ask prices and queue sizes | Event OFI requires sufficiently granular data; snapshot OFI is approximate |
| Book shape | Depth slope, asymmetry, concentration | Normalize by price and traded volume |
| Replenishment | Recovery of displayed depth after aggressive trades | Snapshot frequency and hidden liquidity limitations |
| Cancellation / toxicity | Event-based cancellations and adverse-selection proxies | Do not assert cancellations from snapshots alone |
| Impact | Regression of price changes on normalized signed flow and depth | Estimate causal forecasts, not contemporaneous correlation as tradable alpha |
| Lead–lag | Lagged cross-venue returns/flows | Align actual availability times and common quote units |

Initial predictive model: regularized regression with price-only controls, then LightGBM. Separate short-horizon return forecasts from execution cost estimates. The OFI/price impact literature [10] motivates the features but does not establish a profitable crypto strategy.

### 6.3 Liquidation Dynamics Engine (central research module)

#### What we actually estimate

Distinguish:

1. Resting order-book liquidity (displayed executable orders, subject to cancellation).
2. Conditional stop orders (not comprehensively observable across venues).
3. Potential forced liquidation demand (long closures sell, short closures buy).
4. Realized liquidation events (venue-recorded or inferred with documented evidence).

A large liquidation concentration is not itself a supply of resting liquidity, a guaranteed price target or proof of manipulation. The research objective is aggregate fragility estimation and risk control, not targeting specific traders or deliberately inducing liquidations.

#### A. Construct point-in-time heatmaps

For observed position `j`, let `q_j` be signed base quantity and `ell_j` the time-stamped estimated liquidation mark price. Let `p` be a candidate price and `K_h` a bin indicator or kernel with width `h`:

```math
L_t(p)=\sum_{j:q_j>0}|q_j|p\,K_h(\ell_{j,t}-p),\qquad
S_t(p)=\sum_{j:q_j<0}|q_j|p\,K_h(\ell_{j,t}-p).
```

Use normalized return-distance bins (`log(p / current_mark)`) for cross-asset and cross-regime comparison; also retain actual price bins. With a kernel, specify whether values are per-bin notional or density and normalize accordingly. Store a separate coverage estimate and uncertainty range for each map, including the fraction of total venue OI represented where a comparable denominator exists. Avoid double counting long and short OI.

For cross margin, thresholds are conditional on other positions and collateral. Evaluate a set of joint market scenarios, rather than treating `ell_j` as invariant. Exclude stale or unavailable liquidation estimates from the observed map, quantify excluded notional and use a separately labeled modeled interval if justified. Model potential partial liquidations, not an automatic assumption that 100% of vulnerable notional executes at one price. Exchange mark price, not merely spot last trade, governs liquidation [5, 7].

#### B. Combine with order-book and funding features

For a fixed distance band on one side, let `N_vulnerable` be estimated vulnerable notional and `D_executable` a depth proxy on the side that would absorb forced flow. Define an exploratory pressure feature:

```math
\text{pressure}_{t,b} =
\frac{N_{\text{vulnerable},t,b}}{D_{\text{executable},t,b}+\epsilon}.
```

For long liquidations use bid-side absorption; for short liquidations use ask-side absorption. Select matching price bands and units. Include spread, replenishment, volatility, OI, funding, recent realized liquidations, and distance from mark price. A high ratio is not a calibrated probability. Current displayed depth does not guarantee future depth; report sensitivity to alternative replenishment/impact assumptions.

#### C. Define distinct prediction tasks

| Target | Label (matured in the future) | Baseline | Candidate model |
|---|---|---|---|
| Cluster hit | First mark-price crossing of a frozen predecision zone within horizon | Distance + realized volatility | Logistic / survival model; LightGBM |
| Conditional cascade | Predeclared realized liquidation volume or event intensity above threshold after a hit, within a fixed post-hit window | Hit + volatility + OI | Logistic / LightGBM; marked Hawkes later |
| Impact severity | Signed return, tail quantile or realized slippage conditional on event | Historical conditional quantile | Quantile regression / GBDT |
| Portfolio relevance | Reduction in net utility loss or tail risk from using liquidation forecasts | Same optimizer without map | Matched feature ablation |

Predefine thresholds on training data; avoid defining a cluster using subsequent liquidations. Record target ID, as-of time, event window and label availability. If no venue-confirmed event labels are available, call results **price-zone hits** or **stress proxies**, not verified liquidation cascades. Handle right-censoring and competing up/down hits consistently. Do not combine probabilities for different events as though they were the same target.

#### D. Advanced modeling (after simple evidence)

A marked, potentially multivariate Hawkes model can estimate event intensity:

```math
\lambda_t=\mu(x_t)+\sum_{t_j<t}\alpha m_j e^{-\beta(t-t_j)},
```

where `m_j` is a documented event-size mark and `x_t` contains causal context. Use positivity constraints and a subcritical branching condition for stationary linear Hawkes models (for the unmarked exponential case, `alpha/beta < 1`); do not claim stationarity under changing covariates. Fit only on training events and compare against a time-varying Poisson baseline. If event timestamps or liquidation labels are unreliable, defer Hawkes. [12, 13]

Study recurrence, cascade severity and model calibration, not just price direction. A mechanism is useful even if it improves defensive positioning or reduces exposure during stress rather than generating directional alpha.

#### E. Dedicated liquidation research program (L1–L8)

These experiment IDs are distinct from `Lxx` learning implementation tasks in §12. Advance an empirical stage only with the required data; synthetic mechanisms may be explored separately. A real-map study need not be predictive at all to be useful as a feasibility result.

| Experiment | Objective and concrete deliverable | Required control / evaluation | Dependency and decision |
|---|---|---|---|
| L1 | Reconstruct timestamped aggregate long/short exposure maps; coverage and lineage | Independently reconcile aggregate position totals and sampled estimates; cross-margin scenario audit | Observed position data; otherwise prospective or explicitly modeled |
| L2 | Estimate vulnerable notional by price band and uncertainty | Compare bin/kernel schemes, stale exclusion and alternative cross-margin shocks; separate observed/modeled coverage | L1 for observed maps; no claim of complete market coverage |
| L3 | Predict frozen zone/cluster-hit probability over e.g. 15 min | Distance + volatility + OI baselines, proper loss/calibration and censoring | Verified mark path and zone availability; no directional guarantee |
| L4 | Predict conditional cascade probability/intensity following hit | Hit+vol/OI logistic/Poisson or survival control; event calibration, counts and rare-event PR-AUC | Real confirmed events and post-hit label windows; otherwise proxy only |
| L5 | Estimate forced-flow price impact or tail severity | Historical conditional quantiles, matched signed trade flow/depth model; pinball loss and stress error | Confirmed flow/events; contemporaneous impact is not a causal future forecast |
| L6 | Model absorption/replenishment and interactions with book liquidity | Additive vs interaction features; impact stress sensitivity; distinguish snapshots from true queue changes | Adequate L2/flow timing; synthetic stress allowed separately |
| L7 | Test interactions with scenario dealer gamma | Options-only, liquidation-only, additive and interaction models on common windows; alternative sign assumptions | Independently eligible options data plus liquidation/liquidity inputs; no true dealer-inventory claim |
| L8 | Determine portfolio/risk usefulness | Fixed optimizer/risk policy with vs without map/cascade/tail scenarios; net utility, drawdown, expected shortfall, turnover and opportunity cost | G1/G7 as applicable; no requirement to prove directional alpha |

Map D62→L1/L2, D63–D64→L3/L4, D66→L4/L5/L6, D70→L7, D65→L8. Record all eight status decisions even if data prevents later stages. L5–L7 are predictive or descriptive unless a separate causal identification design is justified. Do not deliberately trigger liquidations or target individual positions; the research is aggregate market fragility and defensive risk management.

### 6.4 Options and Dealer Hedging Engine

Start with BTC/ETH options that have a direct underlying relationship. For each option contract store instrument, strike, expiry, call/put, multiplier, quote/settlement convention, underlying index, bid/ask, mark IV, delta/gamma, OI, trade direction and availability time. Include expired contracts in the historical universe; do not reconstruct historical surfaces from today's chains.

Use a canonical base-unit delta and gamma convention. For a simplified linear exposure calculation, estimated signed dealer inventory `N_j`, multiplier `M_j`, and normalized gamma `Gamma_j` imply dollar gamma per 1% underlying move:

```math
\operatorname{GEX}_{1\%}=0.01 S^2\sum_j N_j M_j\Gamma_j.
```

Under simplified delta hedging, `H = -Delta` and `dH ≈ -Gamma dS`. Positive net dealer gamma may dampen moves; negative net gamma may amplify them when hedging occurs in the underlying and liquidity is limited. The sign and amount of inventory are latent. Crypto inverse/quanto and settlement conventions require explicit conversion; do not reuse equity-contract multipliers blindly.

**Never equate public OI with signed dealer inventory.** Each open contract has two sides. A trade classified as a call sale may be an opening trade, closing trade, multi-leg strategy or hedge. Public flow does not reliably identify Goldman Sachs or any other counterparty, intent, or inventory across venues. Gross volume is not net dealer gamma; alternative instruments and expirations can offset exposures [14, 15].

Implementation:

- [ ] Build OI and unsigned Greek exposure by strike/expiry; mark them observable or model-derived.
- [ ] Build alternative signed dealer-inventory proxy scenarios (e.g. differing sign conventions, customer-flow assumptions). Preserve assumptions and confidence intervals; avoid labeling one proxy ground truth.
- [ ] Build IV/skew/term structure: ATM IV, risk reversal, butterfly and expiry concentrations; track quote quality, stale Greeks, deep OTM and near-expiry instability.
- [ ] Estimate signed option trade pressure using validated aggressor information; separate block and multi-leg transactions where supported.
- [ ] Build scenario-based GEX by strike and spot shock, DEX, and expected incremental hedge flow. Add vanna/charm only with reliable surface estimates and after baseline validation.
- [ ] Fit regularized models to test incremental information for short-horizon returns, realized volatility and tail probabilities.
- [ ] Later: Bayesian/state-space inventory inference with explicit identifiability limitations and posterior uncertainty. No bank-level claim unless independently verified.

### 6.5 Joint gamma–liquidation fragility

Use a stylized mechanism to organize features, not as an assumed structural truth:

```math
\Delta S_t = \kappa_t (Q_t^{\text{organic}}+Q_t^{\text{hedging}}+Q_t^{\text{liquidation}})+\epsilon_t.
```

`kappa_t` is liquidity-dependent impact; the three signed flows may interact. Test interaction terms such as estimated negative gamma × thin depth, downside liquidation exposure × sell imbalance, and crowded funding × widening basis. Evaluate against the same model without the interaction terms. Use only predecision predictors; contemporaneous event flows cannot be used as future labels and predictors for the same interval. Later structural/SDE work must distinguish endogenous feedback from common shocks. This is a potential stochastic dynamics research direction, not required in the MVP.

### 6.6 Cross-market US derivatives and off-exchange intelligence

Priority order:

1. Deribit and CME BTC/ETH futures/options, crypto ETF flows and crypto-linked options (e.g. IBIT): closest economic connection.
2. Index and broad equity derivatives (SPX, QQQ, Nasdaq/S&P futures, VIX), rates and USD: regime or global risk factors.
3. Crypto-linked equities (e.g. COIN and MSTR) and technology-sector signals (e.g. NVDA): test conditional relevance, not assume it.
4. Off-exchange prints/dark-pool data: abnormal executed size, reported-time clustering, price relative to contemporaneous quotes, options/equity flow interactions. Account for delayed reporting and distinguish ATS from other off-exchange trades; neither exact dealer identity nor true direction is generally observable from prints alone.
5. Weekly CFTC COT positioning, macro releases, ETF disclosures and optional news: model slower information with actual publication times, not report-period timestamps.

The Unusual Whales-style idea is valuable as an information-design reference, not evidence that US equity flow predicts every crypto asset. Obtain data only under appropriate licensing and explicitly test marginal value before recurring subscription costs. Market size alone does not establish predictive advantage.

## 7. Hierarchical expert population

### 7.1 Domain architecture: multiple models where useful

Do not implement eighteen models on day one. Use economic domains to constrain the hypothesis space; each model has a versioned executable definition, data dependencies and target contract. Two models per domain is a **candidate later baseline**, not a mandatory quota.

| Domain | First model(s) | Later model(s) | Typical typed output |
|---|---|---|---|
| Statistical price | Fixed momentum/reversal baselines; Ridge on lagged returns | GRU, state-space, nonlinear models | Return distribution, direction probability |
| Funding/positioning | Carry features + Ridge | HMM-conditioned regression, GBDT | Return forecast, expected funding, stress probability |
| Microstructure | OFI regression | LightGBM, DeepLOB, event/point-process models | Short-horizon return and execution-cost forecasts |
| Liquidation | Distance/volatility logistic; GBDT if sufficient data | Survival, marked Hawkes, scenario model | Hit probability, cascade probability, tail quantiles |
| Options/hedging | GEX/IV feature regression; alternative proxy scenario model | Bayesian state space, volatility-surface models | Hedge-flow proxy, return/tail distribution |
| Cross-market | Ridge with lagged external features | VAR, Kalman filtering, GBDT | Return forecast and regime probabilities |

Some candidate models are *components*, not alternative forecasts of identical targets. A Hawkes event-intensity prediction and a 4h return forecast cannot be directly averaged. Convert them through a documented probabilistic mapping fitted on training data, or use them as separate features/scenarios. Only combine estimates of the same asset, target, horizon, information cutoff and unit.

### 7.2 Common interface and target registry

```python
class PredictiveExpert(Protocol):
    spec: ExpertSpec                 # id, version, domain, target(s), required data
    def predict(self, snapshot: FeatureSnapshot) -> list[Forecast]: ...
    def observe(self, outcome: Outcome) -> None: ...
    def snapshot_state(self) -> bytes: ...
    def restore_state(self, state: bytes) -> None: ...
```

`predict` must not update from future outcomes. `observe` must be idempotent by outcome ID and reject incompatible targets or timestamps. `ExpertSpec` includes model family, feature version, fitting schedule, complexity budget, compute cost, target definition, calibration procedure, reproducibility seed and permissible dependencies. Each predictive task declares a proper loss: Brier/log loss for binary events, pinball loss for quantiles, CRPS or log score for distributions, MSE for conditional means. Never use forecast confidence as a substitute for measured calibration.

### 7.3 Within-domain and global aggregation

For a target `k` (e.g. BTC 4h return), expert `m` in domain `d` supplies distribution `F_{d,m,t}^{(k)}`. Among compatible available experts:

```math
F_{d,t}^{(k)}(y)=\sum_m a_{d,m,t}^{(k)}F_{d,m,t}^{(k)}(y),\qquad
F_t^{(k)}(y)=\sum_d b_{d,t}^{(k)}F_{d,t}^{(k)}(y).
```

Weights are nonnegative and normalized among eligible experts. A mixture distribution's variance includes within-expert and between-expert dispersion; do not average standard deviations or quantile endpoints as though that produced the mixture's exact quantiles. Compute mixture quantiles by CDF inversion or weighted samples. Model cross-asset dependence separately (shrinkage covariance, joint historical residual scenarios, or a later multivariate model). Forecasts of different horizons are not exchangeable. If a domain has only one model, its within-domain weight is 1; if a domain is unavailable, mask it and record the reason.

**Architecture comparison:** one model using all features vs equal-weight flat ensemble vs fixed-share flat ensemble vs contextual flat ensemble vs hierarchical mixture vs hierarchy + archive/transfer. Same features and forecast targets, matched compute/training budgets, and identical downstream risk policy. Hierarchy must earn its complexity.

## 8. Online learning, memory, and knowledge transfer

### 8.1 Begin with simple, rigorous baselines

Use full-information shadow predictions whenever inexpensive: every eligible expert emits a forecast before the outcome, and all can be scored once the outcome matures. Only use contextual bandits when feedback is genuinely partial or evaluation is costly; execution counterfactuals are modeled, not realized observations. For expensive experts, log selection probabilities and analyze support; avoid unbiased off-policy claims without valid propensities and assumptions.

For common bounded/appropriately scaled loss `ell_{i,t}`, implement fixed-share exponential weights [16]:

```math
\widetilde w_{i,t+1}=\frac{w_{i,t}\exp(-\eta\ell_{i,t})}{\sum_j w_{j,t}\exp(-\eta\ell_{j,t})},
\qquad w_{i,t+1}=(1-\rho)\widetilde w_{i,t+1}+\rho/K.
```

Use log-sum-exp for numerical stability. `eta` and share `rho` are selected on training/validation only. Update only available, matured forecasts; define missing-label handling, active masks and dormant state explicitly rather than rewarding missing experts. Compare equal weighting, rolling-window weights and discounted Thompson Sampling. Beta-Bernoulli Thompson Sampling is appropriate only for a clearly defined binary success target; a continuous payoff requires a continuous reward model or justified transformed utility. Original v1 preference update remains a comparison, not default.

### 8.2 Contextual reliability (after baseline)

Construct a low-dimensional causal state `x_t`: volatility, trend, funding, OI, liquidity depth, regime probabilities and data-quality indicators. Begin with a shared regularized contextual model or small softmax gate, trained on prequential historical expert forecasts and outcomes. Avoid fitting a separate unrestricted model to every rare regime.

One candidate competence model is `E[loss_i | x_t]` with uncertainty. Map predicted losses into weights using a regularized softmax and fixed-share floor. Fit both flat and hierarchical versions. Compare discounted/sliding-window alternatives and evaluate adaptation under known synthetic shifts. Under nonstationarity, regret guarantees depend on feedback and variation assumptions; do not import theoretical guarantees from a different algorithm [17].

### 8.3 Memory design

| Memory | Contents | Update discipline |
|---|---|---|
| Evidence / episodic | Every forecast, decision, context snapshot, outcome, failure and missing-data flag | Append-only; no selective retention of winners |
| Statistical | Decayed and all-time loss, sample counts, uncertainty, correlations | Per target/horizon/domain; effective sample size and serial dependence |
| Regime | Specialist competence by causal regime representation, with provenance | Shrink sparse estimates to shared prior; no hindsight regime labels as inputs |
| Model registry | Executable expert version, artifacts, training cutoff, config and tests | Immutable version; changes require new ID |
| Dormant archive | State, competence profile, deactivation reason, reactivation criteria | Retain model/evidence; periodically shadow-evaluate if supported |

Lifecycle: `candidate -> sandbox -> active -> dormant -> active` or `rejected`. Permanent removal only for invalid, defective, unsafe or genuinely redundant implementations; retain historical evidence. In primary experiments freeze the available library. A dynamic admission experiment is separate, with a predeclared budget of candidates and independent future evidence. Never repeatedly retune the held-out evaluation until it passes.

Assess diversity using prediction/residual correlation, marginal utility and coverage across regimes, rather than Jaccard distance over method names. Similar experts can share a domain without being counted as independent evidence.

### 8.4 Knowledge transfer and specialization preservation

First run **no-transfer** and **unconditional soft transfer** baselines. Do not average posterior counts as if each population member saw independent observations; experts often share the same market data.

For compatible source/target model families only, propose:

```math
\tau_{i\to j,t}=\tau_{\max}\,S_{ij,t}\,C_{i,t}\,G_{ij,t}.
```

- `S`: similarity of causal contexts or compatible task representations, estimated from past data.
- `C`: source competence confidence, e.g. shrunk estimate accounting for effective sample size.
- `G`: validation gate. Test candidate transfer on a predeclared prospective shadow window or separate past-only validation observations; promote only when it improves a relevant held-out score without excessive degradation in protected regimes.
- `tau_max`: validation-set hyperparameter, bounded in `[0,1]`.

Transfer is not appropriate between arbitrary parameterizations (e.g. a tree and a GRU). Transfer standardized priors, compatible gate parameters or validated shared representations; use hierarchical partial pooling if possible. Preserve pre-transfer checkpoint and rollback. Control repeated gate testing, and log attempted transfers even when rejected. Compare against ordinary regularization and shared hierarchical priors. MAP-Elites and population-based training motivate retaining diverse niches [18, 19], but the proposal needs independent evidence of usefulness.

### 8.5 Candidate strategy admission and credit assignment

A new expert should add conditional value, not just high standalone backtest Sharpe. Measure paired out-of-sample marginal effect `Delta U = U(E ∪ {i}) - U(E)` under matched risk and costs. Account for correlated models, transaction cost, compute cost, complexity, trial count and uncertainty. Avoid reward bonuses for expert names. Use own forecast loss for prediction competence; downstream portfolio utility for aggregation/policy evaluation; separate modeled counterfactual attribution from actual realized PnL. Leave-one-domain-out ablations are a practical first test; Shapley approximations or combinatorial bandits are optional and only justified by genuine interaction questions and suitable feedback.

LLMs may propose economic hypotheses, summarize timestamped documents, generate research code subject to review or suggest candidates in the sandbox. They must not self-approve a strategy, modify risk limits, or access signing keys. Historical LLM evaluation risks memorized future events; prefer numeric-only baselines and prospective text experiments.

### 8.6 Dynamic populations and compute-aware learning (R9–R10)

Start with a fixed registry and full-information forecast evaluation; only later impose real compute constraints. Separate candidate admission (new model IDs), activation/dormancy (which existing experts can predict), and retraining (which model versions receive an update). A fixed archive size is not the same as a compute budget. Do not treat all retraining as beneficial or reward unused compute.

For R10, let `a_i ∈ {0,1}` select a retraining opportunity, `c_i` be estimated compute cost, `B` the cycle budget, and `Ghat_i` a past-only estimate of the **incremental prospective improvement** from retraining versus keeping the current version, in common loss/utility units. A first allocation problem is

```math
\max_{a\in\{0,1\}^K}\sum_i a_i\widehat G_i\quad\text{subject to}\quad\sum_i a_i c_i\le B.
```

This additive knapsack is a tractable starting approximation, not the exact portfolio value of interacting experts. Gains may be negative or uncertain; estimate from past randomized or matched retraining opportunities, use validation/uncertainty penalties if justified, and never use future realized gains at allocation time. Record opportunity ID, chosen action, estimated cost/gain, actual wall/CPU/GPU time, previous/new checkpoint, validation result and mature performance. If partial feedback, log assignment probabilities and distinguish observed gains from modeled counterfactuals. Compare random, round-robin, uniform-budget, recent-error, gain-per-cost greedy and exact small-knapsack controls, at equal total resources; account for inference, shadow evaluation and maintenance overhead too. A GAUSE-inspired specialization-aware policy is an optional comparator, not an architectural dependency. Keep retraining away from decision-critical inference resources and enforce safe checkpoint promotion. Evaluate loss vs compute frontier, adaptation delay, specialist coverage, selection fairness/under-observation and negative transfer, not simply training frequency.

- [ ] **L59** Register R9 fixed-vs-evolving population study with bounded candidate search, admission/retirement rules, immutable versions, independent future acceptance, archive and complexity costs.
- [ ] **L60** Build R10 scheduler interface and cost/gain logger, using measured local costs and synthetic heterogeneous opportunity budgets; implement conventional controls before any GAUSE-derived policy.
- [ ] **L61** Compare learning allocation policies on paired synthetic episodes, then independently on real-data tasks with fixed budgets and enough mature feedback. Vary resource scarcity, correlation, drift and feedback delay; report overhead and marginal improvement. No claim of GAUSE benefit without direct comparisons.
- [ ] **L62** If R9/R10 earn promotion, integrate the scheduler and versioned admission/rollback as optional features. Keep fixed-library and uniform-budget alternatives runnable.

**Gate GX:** fixed-library core comparisons already completed or transparently documented; search/retraining budgets frozen; same resource accounting and comparison data; promotion requires predeclared improvement or efficiency gain and protected-regime noninferiority. Otherwise retain simple controls, report the study and defer. No dependency on GAUSE, NicheMem or LLM automation.

### 8.7 Explicit LLM boundary and optional research track

PopAgent V2 is a quantitative adaptive expert-population architecture; it is not necessary to put an LLM in each role inherited from the original LLM-oriented application. The central contribution is a testable learning mechanism, not the number of agents or prompts. Statistical/ML models produce numerical forecasts; point-process or scenario models estimate fragility; constrained optimization determines positions; deterministic risk, margin, order handling and accounting remain mandatory. LLMs may assist offline with hypotheses, literature, code proposals, failure analysis, candidate strategy descriptions and specialist summaries, or optionally extract timestamped unstructured news into typed features. They cannot choose numerical leverage, bypass the optimizer/risk engine, approve model admission, alter frozen protocols, access signing credentials or submit orders.

- [ ] **L63** If studying LLM features, register a separate optional comparison: numeric-only vs identical numeric model plus timestamped LLM extraction; record model/version, prompt hash, inference time/cost, source publication/availability and structured output schema. Use prospective evaluation or explicitly address future-knowledge contamination; no historical claims based on memorized future events. Invalid output masks the feature, never produces an order. Require independent validation and budget approval before enabling costly APIs.

## 9. Portfolio construction, leverage, and risk

### 9.1 Signed exposure and explicit accounting

Let `E_t` be positive reconciled account equity, `q_i` signed base quantity, `m_i` mark price, and `w_i = q_i m_i / E_t` signed portfolio weight (consistent USD conversion). `w_i > 0` long, `< 0` short, `= 0` flat. Gross portfolio leverage is `sum |w_i|`; net exposure is `sum w_i`. Exchange leverage setting governs initial margin, not additional PnL on an unchanged quantity. Cross margin shares available equity; isolated margin earmarks collateral. [5–9]

Hypothetical accounting example (not recommended positions):

| Asset | Signed notional | Weight on $10k equity | Exchange leverage setting | Simplified initial margin |
|---|---:|---:|---:|---:|
| BTC | -$3,000 | -0.30 | 2x | $1,500 |
| ETH | -$2,000 | -0.20 | 2x | $1,000 |
| SOL | +$1,000 | +0.10 | 1x | $1,000 |
| Total | -$4,000 net | 0.60 gross | 0.60x effective | $3,500 |

Do not multiply a notional already including leverage by leverage again. Exchange-specific required margin, fees, pending orders, collateral modes and tiers must be modeled separately. The example is only a simplified initial-margin calculation.

### 9.2 First optimizer: single-period, convex

Use expected returns `mu_t`, positive-semidefinite covariance `Sigma_t`, current reconciled exposure `w_prev`, expected funding rate vector `f_t` for the horizon, transaction/impact cost `C`, and risk aversion `lambda`. Baseline [20]:

```math
\max_w \; \mu_t^\top w - \lambda w^\top\Sigma_t w
-C(w-w_{\mathrm{prev}})-f_t^\top w.
```

Choose returns and cost units consistently (fraction of equity per horizon). A positive funding rate paid by longs implies `-f^T w` under this convention. Use convex conservative transaction cost such as `sum_i (spread_i + fee_i)|delta_w_i| + k_i delta_w_i^2`, with calibrated coefficients and no duplication of cost in realized accounting. Use shrinkage covariance/regularization and training-only fitting. `w = 0` is always a candidate when permitted by current positions/risk; a solver failure must not generate new risk.

Constraints:

```math
\|w\|_1\leq L_{\max},\quad |w_i|\leq c_i,\quad
|\mathbf{1}^\top w|\leq N_{\max},\quad
\|w-w_{\mathrm{prev}}\|_1\leq T_{\max}.
```

Add a conservative convex margin bound using fixed admissible leverage settings and liquidity-based maximum trade size. Use joint stress scenarios with losses/maintenance requirements checked by the risk engine. Optimize for bounded scenario CVaR later if baseline is stable; nonlinear tiers and margin-mode choices can be handled by conservative envelopes plus exact post-solve validation, or separately enumerated permitted settings. Do not label the entire exchange margin problem convex without proof. Start with configurable low research exposure ceilings, no aggressive leverage defaults, and explicit scenario budgets; risk parameters require independent approval before real execution. Use the same limits for all compared strategies.

### 9.3 Leverage and margin policy

- Choose target exposure first. Convert target notional to base quantity using an explicit reference price, then round down according to venue precision; reconcile pending orders before computing trade delta.
- Select leverage/margin mode from a policy whitelist and instrument metadata. Default replay baseline can use 1x setting where compatible; leverage experiments are explicitly configured and not automatically increased by expert confidence.
- Validate initial margin, maintenance margin tiers, collateral, fees, open orders and stress buffer at rounded target quantities. A requested increase is rejected or conservatively resized if infeasible. Exchange liquidation calculations use actual mark/maintenance conventions, not `entry*(1 ± 0.9/L)`.
- Isolated and cross margin need separate test cases; cross liquidation thresholds depend on account state and correlated shocks. For first MVP implement isolated/single-position assumptions explicitly; do not claim cross-margin fidelity until tested.

### 9.4 Independent risk engine

Risk checks are mandatory, non-learnable constraints; no expert can turn them off. A risk decision is an auditable `APPROVE`, `RESIZE`, `REJECT`, or `HALT` plus reasons, input state ID and expiry. Revalidate resized intents and immediately before eligible submission.

| Check | Response |
|---|---|
| Invalid/stale market, metadata or account state | Block new risk; predefined reconciliation / safe-action policy |
| Gross/net/per-asset/correlated exposure breached | Reject or reduce exposure within policy |
| Insufficient initial or stressed maintenance buffer | Reject or resize |
| Drawdown/daily loss or unexpected liquidation/ADL event | Halt new risk, reconcile, alert; manual review |
| Wide spreads, shallow depth, high modeled cost | Defer/limit trade size; avoid unbounded slippage |
| Unknown order status, sequence gap, duplicate intent | Reconcile before sending further orders |
| Unapproved environment/credentials | Reject all signed actions |

Stops are not guaranteed fill prices, particularly during gaps and liquidation events. Use scenario losses, margin buffers and liquidity-aware constraints instead of assuming stops cap all losses. Design safe failure modes explicitly: blind flattening during a broken connection can be unsafe; only perform a predefined permitted action when account/order state is known and risk checks permit it.

## 10. Simulation and execution

### 10.1 Event-driven replay semantics

At a decision time `t`, process only events whose availability permits them. Define a deterministic tie-break for identical timestamps and explicit modeled execution latency. A feature computed using a completed candle may not fill at that candle's open. Decision record is immutable before any fill or future label.

```python
for event in replay.iter_events():
    market_state.apply(event)
    ledger.apply_observed_fills_funding_marks(event)
    oms.reconcile(event)
    risk.monitor(market_state, ledger.state, oms.pending)

    for outcome in label_queue.matured(event.available_at):
        evidence.append(outcome)
        experts.observe_once(outcome)
        aggregator.observe_once(outcome)

    if decision_clock.is_due(event) and data_quality.passes():
        snapshot = features.asof(event.available_at)
        forecasts = experts.predict_eligible(snapshot)
        distribution = aggregator.predict(forecasts, snapshot)
        target = optimizer.solve(distribution, ledger.state, limits)
        proposal = risk.check(target, ledger.state, oms.pending, market_state)
        audit.append_decision(snapshot, forecasts, proposal)
        label_queue.register(forecasts)
        if proposal.approved:
            simulator.submit_after_latency(oms.build_intents(proposal))
```

The sketch is conceptual: enforce event/fill ordering and separate decision, exchange receipt, fill, settlement and label times in code. Do not double-count the same event across simulator/ledger streams. Outcomes for overlapping horizons must reference specific forecast IDs; a 4h forecast matures later than a 1h forecast.

### 10.2 Ledger invariants

For a linear perp position `q`, price change from `m0` to `m1` gives mark-to-market change `q*(m1-m0)` in the documented settlement convention. Realized PnL derives from closed base quantity and its entry basis. Maintain weighted average entry price, realized PnL, unrealized PnL, collateral and funding/fee cash flows; handle partial closes and reversals explicitly. Positive funding debits long positions and credits short positions under standard convention, using the applicable funding notional/settlement rule [6].

- Equity = collateral/cash balance + unrealized PnL (plus only applicable account components). Deposits/withdrawals are external flows, not investment returns.
- Open/close fees apply to filled notional, not requested quantity; funding is applied once per eligible position/time. No fee on an unfilled order.
- Position quantity changes only via fills or documented exchange adjustments. Do not recompute past quantity from current equity.
- Initial margin is reserved collateral, not an immediate expense. Exposure and available collateral must reconcile after each event.
- Portfolio metrics derive from a fixed-cadence marked equity series, including flat periods and all costs. Use net returns adjusted for external flows, not per-trade or best-pipeline rewards.

### 10.3 Fill and liquidation models

Implement in increasing fidelity:

1. **Bar-only research baseline:** next executable observation with adverse slippage, configurable fee; no optimistic same-bar TP/SL sequencing. If both targets touched with unknown ordering, use pessimistic ordering or report a bounds analysis. Label limits and liquidation timing approximate.
2. **L2 snapshot replay:** consume available opposing displayed depth, model latency and partial fills; no guaranteed queue position. Avoid filling resting limits merely on touch. Use conservative trade-through or calibrated fill probability; separate sensitivity regimes for hidden liquidity/replenishment.
3. **Event-level replay where available:** reconstruct book sequence, use validated execution model and track actual temporal ordering. Historical replay does not capture our own endogenous market impact; constrain simulated trade sizes and run impact stress tests.
4. **Venue margin simulation:** read versioned tiers and mark/oracle; implement applicable maintenance requirements, partial liquidations, fees and backstop/ADL treatment or explicitly mark unsupported. Compare with official examples and independently calculated cases. Never assume liquidation price is always achievable as fill price.

### 10.4 Exchange adapter and OMS

Design `ExchangeAdapter` with read-only `get_market_state`, `get_metadata`, `get_account_state` when eligible, and simulation/test-only `submit`, `cancel`, `reconcile`. Official Hyperliquid docs describe `meta`, `metaAndAssetCtxs`, `clearinghouseState`, `fundingHistory`, WebSocket subscription formats, and the signed exchange endpoint [1–9]. Asset IDs, size decimals, max leverage, margin mode and order requirements come from current metadata; do not hardcode them. API changes need contract tests.

Order state machine: `CREATED -> APPROVED -> SUBMITTED -> ACKNOWLEDGED -> PARTIALLY_FILLED -> FILLED` or `CANCELED / REJECTED / EXPIRED / UNKNOWN`. Use unique client order IDs where supported, durable intent IDs and idempotency. Reconcile exchange acknowledgements, user fills, account positions and outstanding orders. Retry unknown outcomes only after reconciliation, never blindly resubmit. Reduce-only orders must not increase absolute exposure. Reversals may require separate close/open intents with intermediate reconciliation.

Environment config: `replay`, `shadow`, and disabled-by-default `authorized_test`. Add a hard guard so replay/shadow cannot call signing or order endpoints. A production/live adapter is outside the initial implementation scope. Use test credentials only if permitted; secrets are never committed, logged or exposed to LLMs.

## 11. Research evaluation and ablations

### 11.1 Experimental protocol

1. Freeze data versions, candidate registry, targets, risk constraints, optimizer, cost model, test windows, metric definitions and evaluation rules in a manifest.
2. Chronological train/validation/test: fit only on prior data. Purge training labels that overlap evaluation windows and embargo where necessary. Model updates inside evaluation are allowed only via the predeclared online rule after each outcome matures. No test-dependent retuning.
3. Use multiple rolling-origin periods, recurring regimes and multiple eligible held-out assets when data permits. Keep one final evaluation period untouched until design choices are frozen. Do not treat correlated assets or overlapping labels as independent samples.
4. Align all compared strategies on the same usable dates, features and missing-data policy. Report full coverage as well as matched intersection; missing data may favor a model if ignored.
5. Report all tested model/feature combinations and seeds. Use block bootstrap or suitable dependence-robust intervals and paired tests for performance differences; use multiple-testing-aware diagnostics (PBO, Deflated Sharpe where applicable). Do not use randomized time-series folds as the primary final test [21].
6. Archive configs, predictions, decisions, fills, costs, risk rejections and raw metrics. Report negative results and model instability, not just the best run.

### 11.2 Experiment A: data information ladder

Same forecasting model, prediction horizon, optimizer and risk budget; only data changes. For options/cross-market additions use comparable common periods and prove that features were available at each decision.

| Variant | Information set |
|---|---|
| A0 | Price-only (returns, volume and simple technical features) |
| A1 | A0 + perpetual funding, OI, basis and mark/oracle |
| A2 | A1 + order-book/trade microstructure |
| A3 | A2 + point-in-time liquidation maps and coverage |
| A4 | A3 + crypto options/IV/GEX proxy scenarios |
| A5 | A4 + CME/US crypto-linked options and ETF data |
| A6 | A5 + broad US derivatives and off-exchange data |

Also perform leave-one-feature-group-out ablations to separate effects from ordering. Compare hit prediction with distance/volatility-only controls and stress outcomes with and without liquidation data. Evaluate incremental information for forecasting, tail risk and execution cost independently of PnL. If A3 data is unavailable, defer the liquidation step and any interactions requiring it; test options and cross-market groups independently against the strongest eligible A0–A2 baseline on common periods rather than fabricate A3 or block the remaining domains. Add realistic fee/slippage/funding and latency sensitivity.

### 11.3 Experiment B: synthetic recurrence and population learning (start early in M3)

Create a synthetic environment with known, time-varying specialist utility; include A→B→A recurrence, gradual drift, abrupt shift, rare regimes, shared/common noise, redundant experts, and unavailable experts. Use observable noisy context, not future regime labels. Separate full-information and partial-feedback versions.

| Baseline / ablation | Purpose |
|---|---|
| Equal weighting | No adaptation |
| Best fixed expert chosen on training | Static benchmark |
| Original selector / discounted TS | Legacy and stronger adaptive comparison |
| Fixed-share | Strong expert-tracking baseline |
| Flat contextual aggregation | Context without hierarchy |
| Hierarchical aggregation, no transfer | Domain specialization |
| Unconditional best-agent transfer | Tests negative transfer |
| Permanent pruning vs frozen registry | Tests forgetting |
| Reversible archive | Tests recurrence recovery |
| Validated gated transfer | Isolates transfer value |
| Full mechanism | Combined performance; only if components justify it |

Report cumulative loss/utility, switching or dynamic regret against a comparator with explicit switching/variation budget, recovery time after regime changes, protected-regime degradation, transfer acceptance/rejection, utilization entropy, residual correlations and compute cost. Compare equal resources and matched seeds; report uncertainty. Oracle is a synthetic diagnostic, not an executable trading benchmark.

### 11.4 Experiment C: multi-asset financial portfolio (M7–M8)

Add ETH and SOL after BTC accounting gates. Compare cash, passive long benchmark (clearly specified exposure), static momentum/reversal, simple risk-scaled portfolios, best fixed expert selected on training, equal weight, fixed-share, flat contextual, single model on all features, hierarchy and full PopAgent. Risk-match gross/net exposure and turnover policies where possible; report both matched and natural passive benchmarks. Evaluate systematic BTC/crypto beta and factor-adjusted results using predeclared factor models and dependence-aware uncertainty; do not equate high leverage or rising-market beta with alpha.

### 11.5 Experiment D: prospective shadow evaluation

Record real-time or delayed public data with actual arrival times; publish immutable forecasts before outcomes. Simulate fills and costs conservatively; monitor coverage, stale data, drift, margin stress and any safety halts. Separate historical experiment tuning from shadow results. Require a predeclared minimum number of relevant independent periods/events and acceptance criteria; a duration alone does not guarantee enough evidence. No real-money deployment follows automatically from positive shadow results.

### 11.6 Metrics and go/no-go rules

| Category | Metrics |
|---|---|
| Mean/distribution forecasts | MSE/MAE, CRPS, quantile pinball loss, interval coverage and width |
| Events | Brier/log loss, PR-AUC for rare events, calibration/reliability, base rate, event count, censoring |
| Portfolio | Net equity return, annualized Sharpe with explicit sampling convention, Sortino, max drawdown, turnover, net/gross exposure, factor beta |
| Tail/risk | CVaR or expected shortfall, stress losses, margin utilization, liquidation count, risk rejections, outage behavior |
| Execution | Fill rate, slippage, fees, funding, delay, rejected/canceled orders, reconciliation discrepancies |
| Learning | Regret under declared comparator, recovery time, specialist retention, loss after transfer, diversity, effective sample size |
| Reliability | Paired uncertainty across periods/seeds, data coverage, sensitivity to impact and proxy assumptions, number of search trials |

Set minimum economically meaningful improvement and noninferiority bounds for risk/compute **before** looking at held-out performance. Compare with confidence intervals, not arbitrary universal Sharpe thresholds. If a proposed module does not improve its own forecast target, downstream utility, safety, or compute efficiency beyond a simpler alternative, remove or defer it. Report ambiguous evidence as inconclusive. Adaptive conformal methods may help calibration under shift [22]; their coverage guarantees do not automatically imply conditional tail-risk guarantees or profitable trading.

## 12. Master implementation roadmap — from small-scale research to the full system

### 12.1 The dependency graph and sequencing decision

This roadmap supersedes the former Phase 0–7 sequence. It does not discard the original architecture. The core change is that **RQ4–RQ5 (adaptive expert learning and continual specialization) begin early, without expensive liquidation/options data or a joint portfolio prerequisite.** RQ1–RQ3 remain independent market-intelligence investigations; RQ6 is an integration question. M7 portfolio development starts after M2, in parallel with M4–M6, and must pass before definitive multi-asset financial comparisons. The stable numeric milestone IDs are not a sequential calendar.

```mermaid
flowchart TD
    M0[ M0: Audit and freeze contracts ] --> M1[ M1: Small BTC causal replay ]
    M0 --> M3[ M3: Synthetic population benchmark ]
    M0 --> D[ D0: Read-only data feasibility and prospective collection ]
    M1 --> M2[ M2: BTC predictive baselines and small fixed expert pool ]
    M2 --> M4[ M4: BTC flat vs hierarchical learning ]
    M3 --> M4
    M3 --> M5[ M5: Memory and continual learning experiments ]
    M4 --> M5
    D --> M6A[ M6a: Perp microstructure and liquidation ]
    D --> M6B[ M6b: Crypto options and joint fragility ]
    D --> M6C[ M6c: Cross-market and US derivatives ]
    M2 --> M6A
    M2 --> M6B
    M2 --> M6C
    M2 --> M7[ M7: Early joint BTC/ETH/SOL portfolio and risk ]
    M5 --> GX[ GX: Optional R9/R10 dynamic population and compute allocation ]
    M0 --> SCALE[ S: Continuous measured scaling and reliability ]
    M2 --> SCALE
    M7 --> SCALE
    GX -. eligibility decision .-> M8
    SCALE --> M8
    M5 --> M8[ M8: Integrate evidence-supported domains and learning ]
    M6A --> M8
    M6B --> M8
    M6C --> M8
    M7 --> M8
    M8 --> M9[ M9: Prospective shadow and research release ]
```

Arrows from M6a–c into M8 mean *evaluate eligibility and integrate validated modules*, not that every candidate data source must be acquired or every feature must be kept. A missing or negative domain is represented by an explicit exclusion decision. M6a–c may be investigated independently using a common baseline. M7 can be developed before M5 finishes, but integration must use a stable learning interface. No signed-order endpoint is needed to complete any scientific milestone.

| Track | Purpose | Critical dependencies |
|---|---|---|
| Shared foundation (F) | Causal contracts, accounting, execution, risk, evidence | DOC00–04 → M0 → M1 → M2 |
| A — Learning (L) | R1–R11, specialization-preserving adaptive populations | M0 → M3; M2 + M3 → M4; M4 → M5; optional GX |
| B — Data acquisition (D) | Independent historical coverage, prospective observations, licensing, retention | D0 starts with M0/collector audit; per-dataset GD |
| C — Financial intelligence (D) | Positioning, microstructure, liquidation L1–L8, options, cross-market | M2 + individual data gates → independent M6a/b/c |
| D — Portfolio optimization (P) | Joint signed allocation and portfolio-wide risk | M1/M2 stable interfaces → M7; no dependency on advanced learning/data |
| E — Systems and scale (S) | Workload, throughput, storage, concurrency, recovery, budgets | §17 begins at M0; capacity stages depend on measured capability, not number of models |

**Integration order, not strict waterfall:** M0/M1 reliable loop → M2 miniature → M4 core learning and M7 joint portfolio (parallel) → M5 continual learning, M6 market intelligence, GX optional lifecycle/allocation (parallel where eligible) → M8 integrated evaluation and M9 prospective validation. M3 and D0 begin before the tiny runtime is complete. M5 uses the strongest validated base gate, which may be flat. R5–R8 synthetic work need not wait for multi-asset financial tests; promotion into the complete system requires their own evidence. An M6 gate can be a documented deferral rather than an artificial requirement to buy data. GX is optional; R9–R10 should receive an explicit research/deferral decision, not be forced into production.

**Resource policy:** initially focus the integration engineer on M0–M2, run M3 and D0 in small independent branches, and start M7 as soon as the miniature contracts are stable. Do not let vendor procurement, dashboards, advanced neural architectures or exchange execution delay the first valid learning result. Complete reviewable PRs with gate evidence. Keep frozen evaluation isolated; cap concurrent work and resource spending. No signed-order endpoint is needed for any scientific milestone.

### 12.2 Milestones, scope and definition of done

| Milestone | Scope added | Research question | Required evidence / release artifact |
|---|---|---|---|
| M0 — Foundation audit | Legacy snapshot, contracts, data feasibility and run-mode guards | Prerequisite | Audit/status ledger, ADRs, documented dataset coverage and test plan |
| M1 — Tiny BTC replay | One instrument, one simple strategy, no-trade control | Prerequisite | Golden accounting fixtures + reproducible historical run and reconciled ledger |
| M2 — Miniature PopAgent | BTC, two domains × two compatible experts, aggregation, centralized optimizer/risk, execution, ledger and mature feedback | RQ1 (initial), R1–R2 | Chronological baseline report, runnable vertical slice, forecast/equity artifacts, optional-domain removal tests |
| M3 — Synthetic mechanism benchmark | Known recurring regimes, fixed experts and delayed feedback | RQ4/5 (mechanism) | Generator, seeded experiments, fixed-share/contextual controls, recovery metrics |
| M4 — Core PopAgent experiment | Flat versus structurally constrained hierarchical aggregation on BTC | RQ4 | Matched-budget predictive comparison, ablations and paired uncertainty |
| M5 — Continual specialization | Context memory, reversible archive, compatible gated transfer | RQ5 | Recurrence/forgetting experiments, transfer controls, independent financial confirmation |
| M6a — Market microstructure & liquidations | Order flow, depth, positioning and conditional liquidation risk | RQ1/2 | Point-in-time coverage + incremental forecast/risk evidence or documented deferral |
| M6b — Crypto options | IV/skew, unsigned exposures, scenario GEX and joint fragility | RQ3 | Unit/proxy audit + independent incremental-value report |
| M6c — Cross-market intelligence | CME, crypto ETFs, crypto-linked options, then broader US markets | RQ3 extension | Point-in-time/license audit + matched-window ablation and cost justification |
| M7 — Early joint multi-asset portfolio (parallel after M2) | BTC → ETH/SOL → other eligible liquid assets after checks | RQ6 (portfolio) | Signed multi-asset optimizer, covariance/stress/OMS tests, risk-matched report |
| GX — Optional dynamic population and learning allocation | R9/R10, bounded candidate search and budget-aware retraining | RQ4/RQ5 extensions | Matched budget and independent promotion decision |
| GS — Scaling track | §17 workload tiers, durable state and fault recovery | Engineering capacity, not alpha | Profile/benchmark reports and tier acceptance |
| M8 — Integrated research system | Eligible six-domain architecture, validated continual learning, adaptive forecasts, portfolio and risk | RQ1–6 integration | Full-system report, component ablations, stress and resource benchmarks |
| M9 — Prospective validation | Read-only shadow, prospective outcomes, operational reliability, research release | RQ6 validation | Frozen prospective protocol, timestamped evidence, final reproducibility package |

Scope tiers are architectural, not percentages of completed work. These S0–S4 research scope labels are **not** the workload capacity levels C0–C4 in §17:

- **Tier S0 (M0–M1):** engineering proof of correctness; no claim of population-learning value.
- **Tier S1 (M2–M4):** minimum viable scientific PopAgent: fixed small expert pool, basic financial data, rigorous flat/hierarchy comparison, known-shift benchmark. M3 can finish independently of M2. If no hierarchy advantage is found, this tier still produces a valid negative or inconclusive result.
- **Tier S2 (M5 + selected M6):** validated or explicitly rejected continual-learning mechanisms, richer derivatives context where available; single asset remains sufficient for many mechanism tests.
- **Tier S3 (M7–M8):** full-scale multi-domain, multi-asset research architecture with only independently validated components enabled; target about two models per compatible domain, not a mandatory model quota.
- **Tier S4 (M9):** prospective reproducibility and operational evaluation. Authorized test execution is optional and separately gated, not automatic live deployment.

### 12.3 Status reconciliation and gate bookkeeping (start here)

The November 30 dated README and pilot status (§2.3) identify working pilot components and M0–M1 as the immediate integration scope, **not** as proven completed V2 milestones. This document does not claim a fresh repository audit. Before implementing new code, inspect the current commit, open PRs, actual modules, available fixtures, and existing run artifacts. Reuse correct code; do not rebuild completed components merely because they are listed below.

Create `docs/v2/PROGRESS.md` and `docs/v2/GATES.md` with one row per milestone/task ID. Use statuses `UNVERIFIED`, `TODO`, `IN_PROGRESS`, `BLOCKED`, `IMPLEMENTED`, `VALIDATED`, `DEFERRED`, `REJECTED`. Mark `IMPLEMENTED` only when code is merged or versioned; mark `VALIDATED` only with the specified test/run evidence. A checkbox below is an action to verify or complete, not a claim it is outstanding in the current repo.

```text
Task ID | Status | Owner | Dependency | Commit / PR | Test or run ID | Evidence path | Blocker / decision | Next action
Gate ID | Protocol version | Dataset hash | Baseline and comparator | Primary endpoint | Acceptance rule | Result with uncertainty | Decision | Reviewer
```

Suggested deliverables live in `docs/v2/`, `configs/v2/experiments/`, `tests/v2/`, and `artifacts/v2/<run_id>/` (paths are proposed). Use one task ID per independently reviewable issue, with dependencies and acceptance criteria copied from this plan. A gate can be `PASS`, `FAIL`, `INCONCLUSIVE`, or `DEFERRED`. Distinguish an engineering gate (must pass) from a scientific comparison (may legitimately be negative). An inconclusive or negative scientific result must never be reclassified as a successful new algorithm; it also need not block unrelated research.

### 12.4 M0 — Audit and scientific infrastructure

**Objective:** preserve original PopAgent, identify what is actually implemented and eliminate ambiguity in timing, units, reward and mode boundaries.

- [ ] **F00** Record current commit SHA, branch, dependency lock, entrypoints, test baseline, artifact inventory and v1 issues from §2. Recheck each issue in the current tree; mark fixed, reproducible, or unverified.
- [ ] **F01** Tag/archive v1 or record immutable snapshot, legacy configurations and known limitations. Keep legacy selector as comparison; prevent legacy synthetic PnL from running in default financial experiments.
- [ ] **F02** Set up isolated `trading_agents/v2/` and config/test directories, or reuse existing v2 structure. Establish code formatting, deterministic tests and CI smoke tests.
- [ ] **F03** Implement immutable market/forecast/outcome/order/portfolio contracts, UTC event/availability/received times, stable IDs, units and versioned instrument metadata. Write contract tests.
- [ ] **F04** Create replay/shadow environment guard: no signed requests or secrets, explicit disabled-by-default test mode. Document allowed modes.
- [ ] **F05** Define `mark_return_4h` as primary initial common return target (simple mark-to-mark return), `mark_return_1h` and direction as secondary targets; freeze timestamps, horizons, outcome maturity and label overlap policy. Event-risk targets remain independent.
- [ ] **F06** Define manifests, experiment configuration schema, deterministic event ordering, chronological splits, artifact format and ADRs for accounting and causality. Define primary metrics and comparison rules before test inspection.
- [ ] **D00** Audit read-only BTC data samples, fee/funding conventions, historical mark/oracle and metadata availability. Produce coverage manifest and sample fixture; report unsupported fields.
- [ ] **D01** Start feasibility work in §12.8; separate raw data from modeled inputs. Do not wait for a liquidation provider to finish M0.

**Gate G0:** DOC00–DOC04 and F07–F09 migration/status decisions documented; current repo status is documented with evidence; contracts/guards tested; small legal read-only fixture reproducible; initial target and timing policies written. No financial performance claim. Deliver `AUDIT.md`, `DATA_FEASIBILITY.md`, `EXPERIMENT_PROTOCOL.md`, `PROGRESS.md`, `GATES.md`, test output and ADRs.

### 12.5 M1 — Current small scope: one reliable BTC perpetual simulation

**Objective:** demonstrate a tiny, correct event loop, not a profitable strategy. Use one instrument, no-trade and one deterministic price-only strategy (e.g. fixed lagged momentum), no population adaptation. Start with a small historical slice and hand-computable synthetic fixtures. A single-position isolated-margin research model is acceptable if its limitations are explicit.

- [ ] **F10** Load fixture and historical BTC observations with immutable manifest, UTC ordering, metadata and source availability; reject duplicates, invalid values and stale data per policy.
- [ ] **F11** Implement deterministic event merge, decision clock and label queue; ensure completed bar observations cannot trade at the same bar's open. Register forecast/decision IDs before outcomes.
- [ ] **F12** Implement signed base quantity and quantity-based position ledger: long/short, entry basis, realized/unrealized PnL, collateral, fees, funding, external flows, partial close, reversal and marked equity.
- [ ] **F13** Implement next-observation conservative fill model, explicit latency/slippage/fee assumptions and no-fill/partial-fill behavior appropriate to data fidelity. No touch-to-fill claim.
- [ ] **F14** Implement minimal signed target policy (flat/long/short and capped exposure), target-to-delta conversion, rounding, risk checks, basic margin bounds and safe failure behavior. Reject stale/invalid state.
- [ ] **F15** Implement simulated OMS/reconciliation and idempotent fills/funding. Document unsupported margin and liquidation mechanics; do not assert exchange-equivalent simulation without data/tests.
- [ ] **F16** Add independent hand-calculated golden cases for long, short, funding sign, fee sign, partial close, reversal, duplicate/restart, margin reserve, external cash flow, no trade and fixed-quantity leverage invariance. Reconcile after every event.
- [ ] **F17** Add future-mutation leakage test, label maturity test, same-bar test, duplicate events, timestamp tie-break tests and replay/shadow no-signing test. Validate missing data handling.
- [ ] **F18** Run tiny BTC historical replay for no trade and one precommitted price-only policy. Export all forecasts/decisions/orders/fills/equity/outcomes, show PnL bridge, and rerun using the same manifest to verify deterministic result (or specified numerical tolerance).

**Gate G1 (hard engineering gate):** all mandatory accounting, chronology, idempotency and mode-guard tests pass; no unexplained reconciliation discrepancy beyond documented numerical tolerance; no-trade control behaves correctly; two runs reproduce artifacts; unsupported fidelity is disclosed. No requirement for positive return or Sharpe. Deliver `M1_SIMULATOR_VALIDATION.md`, test fixtures, manifest and equity reconciliation. If the gate fails, stop financial experiments until repaired; synthetic learning research may continue.

### 12.6 M2 — Small real-data expert sandbox and conventional baselines

**Objective:** build enough heterogeneous predictors to test the learning mechanism without the full six-domain system. Initial proposal: two domains, two genuinely distinct models per domain; add microstructure as a third domain only when reliable data are available. The counts are proposed, not assumed implemented.

| Domain | Initial model candidates | Minimum shared output |
|---|---|---|
| Price / statistical | Lagged-return Ridge; momentum/reversal predictor calibrated to a mean return (fit on training only) | BTC 4h mean simple mark return |
| Funding / positioning | Price + funding Ridge (OI/basis only if causally available); structurally distinct funding-conditioned return model (e.g. training-fitted carry/return regression or shallow nonlinear model) | Same BTC 4h mean return; separately typed expected funding cost |
| Microstructure (conditional) | OFI/depth regularized regression; shallow GBDT when sufficient history | Same BTC 4h mean return; short-horizon targets separate |

If funding/OI history is not adequate, run initial price-only single-domain controls and synthetic two-domain tests while collecting data. Do not claim real-data hierarchical validation with only one populated domain. If the same information is used by multiple models, record overlap and correlations rather than pretending independence. All common-target experts produce identical units and horizons, and optional calibrated distributions can be added after the initial mean-prediction benchmark.

- [ ] **F20** Build past-only lagged returns, trend, volatility, volume, funding, OI, basis and mark/oracle features where available. Check units, availability and coverage; publish feature lineage and masks.
- [ ] **F21** Implement regularized single-model baseline using the combined feature set. Implement the small fixed expert pool and a common `PredictiveExpert` interface, registry, version snapshots and target compatibility.
- [ ] **F22** Define training/validation/test windows before evaluating; purge overlapping outcome labels, account for serial dependence and reserve an untouched final window. A small smoke dataset is not an inferential sample; acquire longer coverage for the research run.
- [ ] **F23** Run full-information prequential forecasting: all eligible experts emit forecasts; all mature outcomes score once. First freeze expert parameters or use an identical predeclared refit schedule across aggregators. Keep base-model adaptation and gating adaptation separate.
- [ ] **L20** Implement equal-weight, training-selected best fixed expert, exponential weighting/Hedge and fixed-share baseline; add rolling/discounted weights. Use stable normalization and predeclared loss scaling/clipping for bounded-loss updates. Freeze hyperparameters on validation only.
- [ ] **F24** Add simple shared single-asset mean-variance/turnover-cost optimizer or fixed signed sizing rule, with identical risk/execution for all comparisons. Keep funding accounting separate from forecast loss and avoid double counting expected/realized costs.
- [ ] **F25** Add predictive mean losses (MSE/MAE), directional and distribution scores if applicable, and net equity metrics from a regular marked series. Record turnover, fees, funding, drawdown, risk rejects, exposure and coverage separately.
- [ ] **D20** Run A0 (price) vs A1 (price + perpetual context) using the same model class, data window and feature mask policy; add A2 only with eligible microstructure data. This measures data value, not hierarchy value.
- [ ] **F26** Generate paired comparison report, sensitivity to execution costs/latency, complete registry and run manifests. Run same baseline seeds/configurations without hindsight tuning.

- [ ] **F27** Assemble miniature PopAgent using the same final architectural boundaries (§3.2): validated input snapshot → four compatible forecasts across two domains → within/global aggregation → centralized optimizer → deterministic risk → simulated OMS/fills → reconciled ledger → mature feedback. Export a minimal reproducible config. Demonstrate fixed-share against an independent numerical reference and compare against equal/Hedge under the same inputs.
- [ ] **F28** Verify optional domain/expert failure, late output, all-experts-unavailable and fallback tests. Ensure within-domain equal weighting and flat equal weighting are distinguished when domains have unequal counts; normalize effective weights on eligible experts only. No stale/invalid forecast, optional module or learner can bypass safety. Keep minimal price-only config permanently runnable.

**Gate G2:** runnable vertical slice, two populated domains with four compatible distinct experts for the real miniature hierarchy study (or document the data-blocked real-data gate and validate only the reduced runtime/synthetic counterpart), strong flat baselines, no leakage, reproducible forecasts and reconciled equity; F27/F28 integration and fallback tests pass. A1 need not beat A0 to pass infrastructure; if information adds no value, document this and avoid promoting it as alpha. Deliver `M2_BASELINE_REPORT.md` and reusable benchmark artifacts.

### 12.7 M3–M5 — Core PopAgent learning research (critical research track)

#### M3 — Controlled synthetic benchmark (can start after M0, before M1 completes)

**Objective:** isolate the algorithm from trading data and test whether it responds to nonstationary expert reliability. This is a mathematical/algorithmic experiment, not evidence of market profitability. Establish a fixed expert-loss/forecast stream with known regimes before optimizing elaborate predictors.

- [ ] **L30** Define synthetic task generator: latent regimes A/B/A, recurring but noisy observable context, specialist competence by regime, shared noise, redundant specialists, gradual and abrupt shifts, rare regimes, novel unseen regime and missing experts. Include no-shift and no-useful-context controls. Store true regime only for evaluation, not routing inputs.
- [ ] **L31** Use a simple shared target (e.g. scalar return or binary outcome) and generate all pre-outcome forecasts. Design train/validation/test episode families and paired seeds, delayed labels and shared noise. Sweep recurrence frequency, drift magnitude and context ambiguity; avoid designs that guarantee PopAgent wins by construction.
- [ ] **L32** Implement an independent benchmark runner using the same expert/aggregator/outcome contracts as real BTC. Distinguish full information (primary) from partial feedback (optional separate experiment with valid propensities).
- [ ] **L33** Evaluate equal weights, best fixed expert, Hedge, fixed-share, rolling/discounted weights and flat contextual gate. Retain legacy TS only if reward and information are comparable; otherwise label separate. Include known switching oracle only as an unattainable diagnostic with declared budget.
- [ ] **L34** Define primary synthetic outcome (e.g. cumulative scaled proper loss or regret against a switching comparator), recovery time, loss during recurrent windows, context ambiguity sensitivity, stationary performance and compute. Define recovery threshold/window before evaluation, with non-recovery recorded as censored or failed.
- [ ] **L35** Build invariance tests (normalized weights, no future labels, missing masks, deterministic seeds, extreme losses, no-context cases); publish generator code and all seeds/configurations.

**Gate G3:** benchmark can reliably distinguish known oracle behavior and controls, passes timing tests, reports paired uncertainty and multiple regimes. No algorithm win required. Deliver `M3_SYNTHETIC_PROTOCOL.md`, datasets/generator manifests, control report and reusable runner.

#### M4 — First genuine PopAgent experiment: flat vs hierarchical adaptation

**Objective:** test RQ4 with *the same experts, data, prediction targets, available context, training protocol and downstream risk policy*. Vary the learning mechanism only. This is the earliest meaningful algorithmic evaluation; do not require options, liquidation maps or multi-asset optimization.

**Important mathematical distinction:** two-level mixture weights alone do not necessarily yield a more expressive hypothesis class. For compatible experts with within-domain weights `a[d,m,t]` and between-domain weights `b[d,t]`, the effective flat weights are `w[d,m,t] = b[d,t] * a[d,m,t]`. Any unconstrained flat simplex vector can be represented this way (take `b` as the domain sum and normalize within each nonzero domain). Therefore a performance claim must be tied to a specific structural inductive bias, learning rule, regularization, parameter sharing or update schedule — not to the existence of two levels alone.

- [ ] **L40** Freeze common expert registry, domain membership and target(s). Choose primary BTC 4h mean forecast and squared loss (with validation-defined scaling for exponential updates); additional probability/distribution tasks are secondary and use proper losses. Record expert availability masks and prediction IDs.
- [ ] **L41** Implement strong flat contextual gate with regularization, using causal volatility/trend/funding/liquidity state as available. Train only on prequential predictions and matured labels. Add discounted/rolling contextual baselines if feasible.
- [ ] **L42** Implement within-domain and between-domain gates following §7.3. Propose one explicit structural distinction: shared domain-level contextual reliability with shrunk local competence estimates, and/or slower domain update clock than within-domain update. Write equations, objective, normalization, update schedule, priors and cold-start policy in `LEARNING_SPEC.md` before comparing.
- [ ] **L43** Implement flattened equivalent using the same effective weights as a correctness check. Compare to a flat contextual model with similar capacity, features, training budget and regularization; measure compute and effective parameters. Ablate the structural distinction (e.g. no shrinkage, same update rates, permuted domain grouping as a diagnostic).
- [ ] **L44** Run synthetic experiments first: shifts, recurrence, noisy/irrelevant context, stationary, redundant experts. Use paired seeds and multiple generator settings. Compare cumulative loss, recovery, utilization, regime-conditional competence and dynamic regret with explicit comparator budget.
- [ ] **L45** Run real-data chronological prequential comparisons on BTC across multiple windows. Score only matched forecasts; report full coverage separately. Keep models and trading policy fixed across gates. Use block/dependence-robust paired uncertainty, not overlapping horizons as independent samples.
- [ ] **L46** Evaluate forecast loss as primary endpoint for RQ4 and net risk-matched utility as secondary. Report whether any financial gain is from better forecasts vs changed turnover/risk. Add a full-feature single-model baseline; no cherry-picking seeds, dates or metrics.
- [ ] **L47** Freeze report, record all trials and classify the structural mechanism `supported`, `inconclusive`, or `not supported`. If not supported, inspect errors, sparse regime evidence and grouping. Predeclare a new hypothesis and fresh evaluation before another round; use strongest flat baseline as default until hierarchy earns promotion.

**Gate G4:** implementation invariants and matched comparison protocol must pass. Scientific promotion requires the predeclared meaningful improvement over strong flat/contextual baselines with acceptable uncertainty and risk/compute trade-offs. If evidence is insufficient, publish the comparison and retain simpler aggregation as default; do not abandon the research direction or silently tune on the test. Deliver `M4_HIERARCHY_ABLATION.md`, forecast/weight logs, code/config versions and decision record.

#### M5 — Continual learning and specialization preservation

**Objective:** test RQ5: retaining and reusing specialist knowledge when regimes recur, without unnecessary adaptation, forgetting or negative transfer. Distinguish **gate memory** (remembering which expert works in which context) from **model memory** (preserving learned expert parameters). A changing mixture weight is adaptation, not by itself a demonstration of model-level catastrophic forgetting.

- [ ] **L50** Establish the strongest M4 aggregator as the common base; run the same experiments even if that base is flat. Define competence memory schema by target/horizon/context, effective sample count, uncertainty, decay and provenance. Keep every forecast/outcome, not winners only.
- [ ] **L51** Implement contextual competence memory with shrinkage, past-only context representation, cold-start/fallback and versioned evidence. Compare no memory, ordinary rolling/discounted estimates and explicit regime memory with matched observation/update budgets.
- [ ] **L52** Implement reversible dormancy/archive preserving checkpoints and historical evidence. Compare frozen active registry, permanently pruned pool (diagnostic), random/usage-matched activation and archive/reactivation under an explicit active-expert/compute budget. Distinguish score feedback for active versus dormant/shadow-evaluated experts; count shadow compute and ensure reactivation sees only permitted information.
- [ ] **L53** Add a separate model-update experiment with common refit/online update schedules, frozen experts, ordinary rolling refits and optional replay/regularization/checkpoint restoration. Quantify protected-regime loss after adaptation and performance when earlier regimes recur. Do not conflate routing retention and parameter retention.
- [ ] **L54** Define no-transfer, unconditional transfer and hierarchical partial pooling controls. For compatible models/gates only, implement validation-gated transfer with pre-transfer checkpoints, rollback, fixed candidate budget, acceptance criteria and protected-regime noninferiority. Log rejected as well as accepted attempts. No transfer between incompatible parameter tensors.
- [ ] **L55** Compare memory alone, archive alone, transfer alone and justified combinations with component-matched baselines. Include no-recurrence, novel regimes and misspecified contexts; measure negative transfer, retention/recovery, resource use, regret and loss.
- [ ] **L56** Run primary synthetic recurrence tests, then frozen BTC walk-forward confirmation where enough independent recurring episodes exist. Real regimes must be causal for routing; retrospective labels may describe results only and must not leak into decisions. If real recurrence evidence is inadequate, label the claim synthetic-only.
- [ ] **L57** Add optional bounded candidate admission/retirement experiment only after a fixed registry comparison. Evaluate incremental value under the same search budget with independently matured outcomes; prevent repeated test selection. Distinguish dynamic expert pool from core fixed-library experiments.
- [ ] **L58** Literature/novelty checkpoint: map the final mechanism to fixed-share/expert tracking, contextual mixtures, continual learning, replay, modular networks, quality diversity and transfer. Revisit any GAUSE/NicheMem-inspired components only as separately testable hypotheses with appropriate controls; do not assume their value or merge projects by default.

**Gate G5:** demonstrate recurrence/retention benefit over strong adaptive baselines with predeclared uncertainty, resource cost and protected-regime degradation bounds, or record negative/inconclusive findings. Only promote individually justified components. Do not claim catastrophic forgetting prevention if base models never updated. Deliver `M5_CONTINUAL_LEARNING_REPORT.md`, archive/transfer logs and reproducibility package.

### 12.8 D0 and M6 — Expand financial information independently

**D0 starts now; feature investment is conditional.** Data that is unavailable historically may be worth collecting prospectively, because future history cannot be recovered. Audit legality, data license, archival cost and actual timestamp/coverage before procurement. Run small raw samples and cost/coverage checks, not all paid subscriptions. Maintain separate hypotheses for predictive, tail-risk and execution improvements. For each domain, freeze its feature/model spec, primary endpoint, matched baseline and common time window before final evaluation.

- [ ] **D02** Audit available historical BTC L2/trades, contexts/funding, mark/oracle, position snapshots/realized liquidation labels. Record resolution, timestamp semantics, raw coverage, gaps and price. Verify whether position data are observed or inferred, and whether margin state is available.
- [ ] **D03** Begin permitted read-only prospective collection of aggregate position observations, L2, trades, contexts and funding; add monitoring and versioned manifests. If no historical map coverage, label historical liquidation domain unavailable. Synthetic scenarios remain a separate mechanism/stress experiment.
- [ ] **D04** Request sample crypto option chain histories and cross-market sources with release-time metadata; inspect coverage, units and license. Prioritize direct crypto connections. Budget approval is a separate user decision; no purchases assumed.

#### M6a — Perp positioning, microstructure, liquidation intelligence (RQ1–RQ2)

- [ ] **D60** Extend A0/A1 to A2 with verified L2/trade features: spread, depth, imbalance, microprice, signed flow, OFI and impact. Label snapshot-derived approximations; separate execution-cost models from return forecasts.
- [ ] **D61** Fit regularized return models and optional GBDT with common target/horizon; add shorter-horizon execution forecasts only when timestamps support them. Test incremental scores, calibration and net utility under matched costs.
- [ ] **D62** If verified position snapshot coverage exists, build frozen aggregate liquidation zones, coverage/uncertainty and scenario-aware cross-margin estimates; no individual targeting. Separate resting liquidity from forced-flow estimates.
- [ ] **D63** Build vulnerable-notional/depth pressure, mark-price zone-hit labels, conditional cascade labels where confirmed events exist, and severity/tail forecasts. Freeze zones and labels before outcomes. Handle missingness, censoring and class imbalance.
- [ ] **D64** Compare distance/volatility/OI controls vs map-enhanced logistic/survival/GBDT models on matched periods. Score hit/cascade Brier/log loss, PR-AUC, event count, calibration, tail error and conditional risk benefit. Test map coverage/proxy sensitivity; no verified cascade claim without event data.
- [ ] **D65** Add liquidation risk scenarios to the common optimizer/risk engine as independent ablation; do not treat cluster hits as guaranteed direction. Evaluate stress outcomes, downside risk and foregone utility under identical limits.
- [ ] **D66** Defer marked Hawkes or endogenous liquidity/forced-flow dynamics until sufficiently granular confirmed event evidence exists. Compare with Poisson/simple survival baselines before adding complexity.

**Gate G6a:** microstructure information has separately measured incremental value or exclusion decision; liquidation coverage/targets and comparisons are documented. If maps/confirmed labels unavailable, gate is `DEFERRED` for that component, not a blocker for M4/M5/M6b/M7.

#### M6b — Crypto options and joint fragility (RQ3)

- [ ] **D67** Validate historical BTC/ETH option chains, expired contracts, strikes, expiry, quote units, multiplier, underlying, OI, Greeks, trade-side semantics and timestamps. Use point-in-time chain data; no reconstruction from today's universe.
- [ ] **D68** Implement IV/skew/term structure, unsigned Greek exposures, scenario signed GEX/DEX and alternative dealer-inventory assumptions. Keep observed flow/OI separate from modeled dealer sign. Reconcile units and stress spot/vol shocks.
- [ ] **D69** Fit options-only incremental models against the same available price/perp/microstructure baseline; test directional, volatility, tail and risk metrics. Repeat across plausible sign assumptions and common periods. No claims about named dealers or true inventory.
- [ ] **D70** If eligible liquidation data also exist, compare joint gamma × liquidity × liquidation interactions with additive controls. Otherwise evaluate gamma × liquidity alone. Test robust value before vanna/charm, stochastic inventory inference or complex surface models.

**Gate G6b:** data lineage and Greek unit tests pass; incremental value and proxy sensitivity are reported. Exclude or use defensively any unstable signal. Missing liquidation data does not block independent options tests.

#### M6c — Cross-market and US derivatives intelligence (RQ3 extension)

- [ ] **D71** Integrate direct crypto-linked data first: cross-venue perps/spot, CME BTC/ETH derivatives, crypto ETF flows and crypto-linked options, subject to coverage/licensing. Validate session calendars, actual release times and staleness.
- [ ] **D72** Test lagged cross-market signals and regime conditioning against identical core feature/model controls; use common windows. Distinguish observed flow from direction and latent exposure.
- [ ] **D73** Only after feasibility and a clear hypothesis, evaluate SPX/QQQ options, VIX, broad index/rates and selected crypto-linked equity features. Test conditional relevance and multiple-testing burden.
- [ ] **D74** Evaluate off-exchange prints and options-flow features with reporting delays, venue flags and uncertainty. Never assume dark-pool prints identify dealer identity or net positioning. Separate low-frequency COT/ETF disclosures and optional news from high-frequency features.
- [ ] **D75** Compare marginal predictive/risk improvement, acquisition cost, maintenance burden, data availability and robustness. Add advanced models or LLM timestamped extraction only under predeclared matched controls. No automatic paid subscription.

**Gate G6c:** each source has legal/data-quality acceptance and an independent out-of-sample comparison. Exclude, defer or retain separately. Deliver `M6_DATA_ABLATIONS.md`, coverage manifests, data dictionary, and per-domain integration decisions. An inconclusive source is not a dependency for core PopAgent.

### 12.9 M7 — Scale to multi-asset portfolio and operational simulation

**Objective:** extend the proven BTC foundation to multiple instruments while preserving learning evidence. This track is an early independent priority once M2 interfaces are stable; do not wait for M4/M5/M6. Use simple forecasts initially. The G7 engineering gate is mandatory before definitive joint-portfolio performance claims, not before BTC/synthetic learning. Start with BTC/ETH, then SOL; any further asset must pass instrument/data/risk gates. Portfolio tests use the same forecasts/limits across compared policies.

- [ ] **P70** Generalize instrument keys, metadata, mark/oracle/funding streams, signed quantity and state accounting to ETH/SOL. Add asset-specific fixtures and multi-asset reconciliation. Validate point-in-time universe membership and quote/settlement currency conversions.
- [ ] **P71** Build joint return scenarios/shrinkage covariance with past-only estimation, PSD tests and missing asset handling. Test correlations under stress; avoid pretending marginal expert mixtures define a joint distribution.
- [ ] **P72** Implement signed portfolio optimization (§9) with costs, funding, gross/net/per-asset/turnover limits, conservative liquidity and margin envelope. Separate leverage setting from effective exposure; safe solver fallback adds no new risk.
- [ ] **P73** Implement exact supported initial/maintenance margin, cross vs isolated scenarios, pending-order accounting, rounding and risk resizes/rejections. Keep unsupported exchange mechanics explicit. Add joint price shocks, liquidity/fee/funding stresses and fault tests.
- [ ] **P74** Extend OMS/simulator with multi-asset partial fills, order expiration, reversals, stale feeds, unknown status and reconciliation; no blind retries. Add L2/event-level replay only as supported; evaluate execution sensitivity.
- [ ] **P75** Compare cash, specified passive long, static risk-scaled portfolio, single model, equal weight, fixed-share, strongest contextual gate and eligible PopAgent mechanisms with risk-matched and natural benchmarks. Report systematic exposure and transaction costs, not leveraged beta as alpha.
- [ ] **P76** Evaluate transfer/generalization across assets with held-out asset/time tests; do not assume correlated assets supply independent observations. Any dynamic universe/admission rule is separately tested.

- [ ] **P77** Demonstrate BTC, ETH and SOL targets decided against one reconciled equity/margin state and one global risk budget. Validate concurrent and conflicting intents, reserved margin including pending orders, correlated stress, instrument precision, and deterministic ordering. Output asset, long/short/flat, signed target quantity/notional, allocation, exchange leverage setting, margin mode, expected funding/execution cost and separate risk decision. Prove independently tested assets are not mistaken for a joint portfolio.

**Gate G7:** multi-asset ledger and risk/solver/OMS invariants pass; same forecast/risk settings for comparative policies; costs, exposures and joint stress metrics reported. Deliver `M7_PORTFOLIO_VALIDATION.md`, integration fixtures and risk-matched experiments. If no multi-asset improvement, preserve it as optional infrastructure and report the result.

### 12.10 M8 — Full ambitious integrated research workflow

**Objective:** integrate validated learning and market intelligence rather than create one large opaque system. The architectural target retains six economic domains, multiple models where useful, compatible within-domain predictions, contextual aggregation, memory and specialist lifecycle, probabilistic forecasts, joint portfolio optimization and independent risk/OMS/replay. Enabled default components depend on preceding evidence; optional modules remain off by default when their benefit is unsupported.

- [ ] **P80** Assemble a capability registry showing for each domain `candidate`, `validated`, `deferred`, `rejected`, or `enabled_for_research`, with target contracts, coverage, model version, computational cost and supporting run IDs. Default configurations activate only justified modules. Keep one minimal BTC config runnable forever.
- [ ] **P81** Integrate eligible statistical price, funding/positioning, microstructure, liquidation, options/hedging and cross-market domains. Support multiple experts per compatible target where useful (around two per domain as an initial target, not quota). Use a separate learned mapping or risk scenario input for distinct event/intensity/cost targets; never average incompatible predictions.
- [ ] **P82** Upgrade to calibrated predictive distributions and tail estimates where validation supports them. Use mixture CDF inversion or samples; evaluate predictive calibration, uncertainty and missing-domain behavior. Build joint scenarios for portfolio risk separately.
- [ ] **P83** Enable best supported contextual/hierarchical learning, regime memory, archive and gated transfer independently. Log effective flat weights, routing context, model versions, delayed scores, transfer decisions, resource usage and failure masks. Keep stronger simple alternatives available.
- [ ] **P84** Integrate centralized portfolio optimizer, risk engine and simulated OMS. Add asynchronous clocks, causal snapshot/version checks and stale-data responses. Run same market replay through minimal and full variants with identical execution assumptions.
- [ ] **P85** Test component additions and leave-one-domain-out/leave-one-mechanism-out ablations. Use a factorial subset for key interactions if predeclared and budgeted. Separate improvements from information richness, architecture, memory, optimizer and execution. A full-system comparison alone does not identify causal component contributions.
- [ ] **P86** Stress robustness under gaps, delayed US feeds, high volatility, low liquidity, fee/funding changes, corrupted features, model drift, rare regimes, solver failure and missing experts. Measure compute/latency/memory, data costs, coverage and net equity utility; enforce resource caps.
- [ ] **P87** Freeze final candidate, configs, data versions, registry, model/search budget and acceptance rules before untouched historical test. Evaluate every declared baseline and report uncertainty, all trials and negative findings. Reserve fresh data for revisions.
- [ ] **P88** Add optional research extensions only as new experiments: state-space inference, Hawkes, DeepLOB, dynamic expert admission, stochastic control/MPC, GAUSE-style retraining allocation or NicheMem-style retrieval. Justify each by a measured failure mode; use ablations and resource-matched baselines.
- [ ] **P89** Add dashboards/reporting from the evidence ledger: data coverage, aggregate fragility, forecast uncertainty, expert competence/weights, portfolio exposure, risk decisions, costs, margin and reconciliation. Dashboard is not a prerequisite to learning validation.

**Gate G8:** integrated system passes all applicable inherited hard gates, G7 joint portfolio checks and the declared target workload/GS gate; R11 is run and GX is either validated or explicitly deferred; reproduces the frozen comparison, documents every enabled/disabled component, and reports incremental contributions with dependence-aware intervals. Only claim improvements supported by the data; the original architectural ambition is a design target, not a promise all modules will be beneficial. Deliver `M8_INTEGRATED_EVALUATION.md`, model cards, configs, ablations and release candidate.

### 12.11 M9 — Prospective shadow, publication, and optional eligible test validation

- [ ] **P90** Freeze prospective protocol before collection: primary endpoints, comparison policies, required event/period counts, coverage, costs, uncertainty, drift rules, safe failures, stopping/extension rule and no tuning on evaluation outcomes. A long duration without enough independent events is insufficient.
- [ ] **P91** Run read-only shadow with actual arrival times, immutable forecast/decision IDs before outcomes, conservative simulated fills, all errors and abstentions. Never submit actual orders in shadow.
- [ ] **P92** Validate streaming/restart/fault behavior, timestamp lag, stale feeds, duplicate/out-of-order messages, risk halts and equity reconciliation. Keep a separate incident log and audit trail. Compare shadow vs historical assumptions, not simulated fills vs nonexistent actual fills.
- [ ] **P93** Analyze prospective results under frozen rules with paired comparisons and cost/risk uncertainty. If evidence is insufficient, extend only under declared protocol or start a new evaluation; report negative/inconclusive outcomes.
- [ ] **P94** Prepare research paper: describe task, theory assumptions, mechanism, literature positioning, synthetic and market results, data provenance, ablations, constraints, limitations, artifacts and negative findings. Separate learning contribution from application engineering and any exploratory market mechanisms.
- [ ] **P95** Optional, only after independent current eligibility/venue terms/compliance and risk review: implement restricted authorized test adapter, isolated credentials and test reconciliation/guard suite. Real-money trading is outside this roadmap's scientific definition of done and never follows automatically from positive backtests/shadow evidence.

**Gate G9:** prospective evidence recorded, operations audited, research claims traceable to run IDs, reproducible code/configs and limitations available. If prospective evidence is not strong, remain a research/simulation system. Deliver a versioned paper/research report, `M9_SHADOW_REPORT.md` and release manifest.

### 12.12 Experimental register and escalation policy

Maintain one `configs/v2/experiments/` config per hypothesis/variant, not one enormous script with changing defaults. Proposed experiment IDs complement the A–D families in §11.

| Experiment ID | Primary variable changed | Controls held fixed | Main outcome |
|---|---|---|---|
| E00 | Replay and accounting cases | Hand-computable event fixture | Exact/toleranced reconciliation and causal invariants |
| E10 | A0 vs A1 vs eligible A2 information | Model class, periods, target, optimizer, costs | Paired forecast loss; secondary net utility |
| E20 | Synthetic gate algorithms | Generated forecasts, context, feedback, seeds | Cumulative loss/regret and recovery |
| E21 | Flat vs hierarchy on BTC | Experts, targets, context, budget, execution/risk | Paired primary forecast loss and secondary utility |
| E22 | Hierarchical structural bias and grouping | Same experts; comparable capacity | Benefit attributable to shrinkage/shared context/update schedule |
| E30 | Context memory and archive | Recurrence episodes, activation/evaluation budget | Recovery, retention and compute |
| E31 | Model update/forgetting mechanisms | Refit opportunities and base-model families | Protected-regime loss and recurrence performance |
| E32 | Gated vs no/unconditional transfer | Compatible model families, candidate budget | Benefit/negative transfer and acceptance rate |
| E40 | Liquidation map and pressure features | Distance/volatility/OI controls, valid labels | Proper event scores and conditional risk |
| E41 | Options features and GEX scenarios | Matched base features, alternative sign assumptions | Return/volatility/tail scores, robustness |
| E42 | Cross-market groups | Same common window, estimator and cost model | Incremental signal value vs data cost |
| E50 | Multi-asset portfolio policies | Assets, risk limits, common forecasts and execution | Risk-matched net utility and stress outcomes |
| E60 | Full integration and ablations | Frozen datasets, controls and budget | Incremental contributions and end-to-end robustness |
| E70 | Frozen prospective shadow | Predeclared benchmark policies, evaluation rules | Forward forecast/utility and reliability evidence |

#### R1–R11 — primary population-learning research register

R IDs describe learning questions; E IDs above identify implementation experiment families. Do not create duplicate evaluation runs when an E experiment already answers an R question. Maintain one registered hypothesis/config per comparison, and map every run to R/E/RQ IDs. R1–R4 essential early, R5–R8 high priority, R9/R10 later research, R11 essential integration. Every comparison uses paired seeds/time windows, common forecast targets, matched features and budgets, frozen data/labels, and identical downstream policy except where it is the tested variable. Synthetic tests and real-data replication are reported separately.

| R ID / related E | Question and minimum comparison | Primary endpoint / decision criterion | Stage |
|---|---|---|---|
| R1 / E10, E21 | Individual models, training-selected best, full-feature single model vs equal ensemble | Proper paired forecast loss; ensemble earns use if meaningful value or justified robustness | M2 |
| R2 / E20, E21 | Equal/Hedge/fixed-share/discounted weights | Cumulative loss, switching regret and recovery vs static controls; math reference tests | M2/M3 |
| R3 / E20, E21 | Global adaptive vs regularized contextual flat | Paired loss/recovery, stationary and uninformative-context controls; contextual inputs must be causal | M3/M4 |
| R4 / E21, E22 | Flat contextual vs specific hierarchical inductive bias, flattened equivalent and permuted domains | Matched loss/regret and compute; isolate structural bias rather than two-layer algebra | M4 |
| R5 / E31 | Frozen experts vs ordinary refit vs replay/regularization/checkpoints; same update budget | Protected-regime loss and model retention vs rolling refit, new regime adaptation noninferiority | M5 |
| R6 / E30 | No explicit memory vs discount/rolling vs causal regime memory | Selection retention/recovery and cumulative loss in recurrence; no-recurrence control | M5 |
| R7 / E30 | Frozen active library vs permanent pruning vs reversible archive and budget-matched reactivation | Population retention and recovery under identical active/shadow costs; censored failed recovery | M5 |
| R8 / E32 | No transfer, unconditional transfer, partial pooling, gated transfer | Paired gain, negative transfer rate and protected-regime loss; no-transfer must also be beaten or trade-off justified | M5 |
| R9 / E33 (new) | Fixed vs bounded evolving registry; random/usage-matched admission controls | Marginal prospective utility/loss and complexity at matched candidate/search budgets | GX |
| R10 / E34 (new) | Uniform/round-robin/random/error-driven vs gain-per-cost/knapsack and optional GAUSE-inspired allocation | Loss/utility vs measured budget, specialist coverage/recovery, resource overhead | GX |
| R11 / E60, E70 | Strongest simple system vs evidence-supported PopAgent; component and matched-information ablations | Forecast and net risk-matched utility, robustness, resource use and prospective evidence; report all failures | M8/M9 |

For R5–R8, distinguish **selection forgetting** (weights no longer recognize a previously useful specialist), **model forgetting** (parameter updates damage previously learned capability) and **population forgetting** (permanent retirement removes a useful specialist). A frozen model cannot exhibit model-level forgetting from reweighting alone. Report metrics for the phenomenon actually tested. Define recurrence episodes and recovery threshold before evaluation. For dynamic regret, use a declared switching budget/variation comparator; hindsight best paths are diagnostic, not executable competitors.

**Quantitative promotion template:** define primary loss improvement as paired `baseline_loss - candidate_loss`; for utility use `candidate_utility - baseline_utility`. Freeze a meaningful margin `delta`, dependence-aware confidence interval procedure and noninferiority limits for risk, protected regimes, cost and compute. A conservative proposed confirmatory rule is lower confidence bound > `delta` and required noninferiority bounds met; calibrate the rule and multiplicity policy before the held-out evaluation, not afterward. If intervals include the threshold, classify as inconclusive; if evidence rules out worthwhile improvement, do not promote. Engineering correctness is independent of scientific benefit. A negative result is a legitimate completed study. No universal Sharpe cutoff, sample-size count or arbitrary p-value is substituted for this protocol.

**Common pre-registration checklist for every non-smoke experiment:**

- [ ] State one primary hypothesis and comparison, expected failure mode, target, unit, maturity, eligible population and feedback regime.
- [ ] Specify training, validation, evaluation periods/episode generator, purge/embargo rules where appropriate, frozen final test, missingness and staleness policy.
- [ ] Specify algorithm/version, priors/regularization, hyperparameter search budget, common data/features, active compute budget, seeds and shared optimizer/risk/cost policy (if financial).
- [ ] Choose primary proper loss or net-utility metric, practically meaningful improvement and noninferiority margins (risk, compute, protected-regime loss as applicable); choose uncertainty method for paired dependent samples and multiple comparisons. Select numeric thresholds from pilot/training information and research goals, not final test outcomes. If not yet set, the study is exploratory, not confirmatory.
- [ ] Decide minimum relevant periods/events/episodes and precision requirement. Estimate statistical power or achievable interval width using pilot variability and dependence; a fixed number of overlapping bars is not an independent sample size. If data insufficient, mark inconclusive or redesign prospectively.
- [ ] Define all artifacts, seed/commit/data manifests, and fallback actions. Report all tried variants and any post-hoc analysis distinctly.

**Iteration rule:** an engineering failure blocks dependent financial evaluation. A scientific failure blocks promotion of that mechanism, not the entire project. Diagnose mechanism failure, propose a narrowly justified revision, assign a new experiment version and reserve fresh evaluation evidence. Do not replace a failed baseline, add data/features, or alter the target after inspecting results and then call the same test confirmatory. Simpler algorithms are legitimate final configurations. The full ambition remains a modular research program, not an obligation to deploy every module.

### 12.13 Scope-control matrix: what changes at each scale

| Dimension | Current S0 | Minimum viable research S1 | Intermediate S2 | Full ambition S3–S4 |
|---|---|---|---|---|
| Assets | BTC | BTC | BTC; independent asset tests possible | BTC, ETH, SOL, eligible expanded universe |
| Data | Minimal market/mark/funding where verified | Price/perp; eligible microstructure | Liquidations/options/cross-market by evidence | Multiple eligible market and derivatives sources |
| Experts | One basic strategy + cash | Small fixed compatible pool, target two domains × two models | Multiple domain specialists with memory | Six candidate domain families, multiple models where useful, dynamic registry optional |
| Learning | None | Flat baselines, contextual and hierarchical test | Recurrence memory, archive, transfer ablations | Best validated adaptive mechanism and lifecycle |
| Forecasts | Simple precommitted target/action | One primary shared horizon; secondary metrics | Multiple separately typed targets and horizons | Calibrated distributions, event risk, costs, joint scenarios |
| Portfolio | Single signed position, conservative caps | Shared single-asset optimizer | Same risk interface, richer scenarios | Joint signed optimization, covariance and stress constraints |
| Execution | Conservative historical replay | Identical simulator across variants | Higher fidelity when data supports it | Multi-asset simulation + read-only prospective shadow; optional authorized test only |
| Evaluation | Correctness, not alpha | Synthetic and BTC comparative learning | Independent mechanism/data ablations | Full-system, cross-asset, prospective and robustness evaluation |

---

## 13. Immediate implementation sprint — exact next actions

**Do not skip to M4 or expand the existing expert inventory until the relevant hard prerequisites pass.** The first engineering unit is `BTC replay → precommitted forecast/target → risk-approved signed quantity → simulated fill → marked equity → mature outcome`. The first sprint is documentation then M0–M1, with M3, D0 and scaling baseline S00–S05 allowed in parallel. The subsequent M2 miniature is the next integration milestone. The existing repository may already contain some pieces; reconcile actual status before opening issues. All task paths and CLI names below are proposed unless verified in the current tree.

### 13.1 Ordered pull requests and definition of done

| PR / issue group | Depends on | Tasks | Reviewable acceptance evidence |
|---|---|---|---|
| PR-00: reconcile project status | DOC00–DOC04 and current repo | F00–F01, F07–F09; inspect branch/test status, archive legacy, map existing modules to roadmap IDs | Source snapshot, `PROGRESS.md`, audit with evidence, no duplicate implementation |
| PR-01: contracts and guards | PR-00 | F02–F06; config, timestamps, IDs, mode guard, target registry, manifests | Schema/timestamp/mode tests; ADRs, initial experiment protocol |
| PR-02: small BTC fixture | PR-01 | D00, F10; read-only market/mark/funding/metadata sample, validated loader and manifest | Raw/normalized fixture, data audit, gaps and unsupported assumptions |
| PR-03: accounting | PR-01, PR-02 fixture | F12, F16; signed quantity, fees, funding, marks, close/reversal, cash flows | Independent golden expected values; equity bridge after each event |
| PR-04: causal replay and fill | PR-02, PR-03 | F11, F13, F17; event order, next observation, latency/slippage, matured labels | Future mutation, duplicate and same-bar tests; deterministic replay |
| PR-05: target/risk/OMS | PR-03, PR-04 | F14–F15; capped signed target, delta, isolated margin assumptions, risk and state reconciliation | Flat/reduce-only/stale/margin/failure fixtures; no new risk on failure |
| PR-06: tiny historical acceptance | PR-05 | F18; no-trade and one price-only strategy; report and replay CLI | Reconciled historical logs; repeat run; G1 sign-off |
| PR-S1 (parallel): synthetic runner | PR-01 contracts | L30–L32; regime and forecast generator, delayed feedback | Paired seed reproducibility and no-future-data tests; no trading dependencies |
| PR-S2 (parallel): synthetic controls | PR-S1 | L33–L35; conventional baselines and metrics | Synthetic benchmark G3 evidence, not market profitability |
| PR-D1 (parallel): data feasibility | PR-01 read-only guard | D01–D04; samples, coverage, license, prospective aggregate collector if feasible | Data feasibility report; no vendor commitment or fabricated maps |
| PR-07: real research baselines | G1 | F20–F23, F24–F26; one shared target, small expert registry, causal feature pipeline | Chronological forecast/equity artifacts; no unapproved data sources |
| PR-08: miniature PopAgent vertical slice | PR-07 | L20, D20, F27–F28; equal/Hedge/fixed-share, matched A0/A1 and eligible A2, integrated feedback and failure masks | G2, prequential scoring and vertical-slice/fallback tests |
| PR-P1 (early parallel): joint portfolio foundation | G1 + stable M2 contracts | P70–P74, P77; BTC/ETH/SOL accounting and optimizer using simple predictions | Joint state/constraint fixtures, then P75–P76/G7 |
| PR-SCALE0 (parallel): collector capacity and recovery | DOC00, read-only guard | D05–D08, S00–S05; measure workload and storage, validate recovery plan | Capacity/retention report, preserve existing limits |
| PR-09: first PopAgent experiment | G2 + G3 | L40–L47; one explicitly constrained hierarchy, strong flat controls | G4, matched-budget synthetic and BTC comparisons |

The first sprint ends at PR-06/G1; next is PR-07–08/G2 for the miniature. These `PR-xx` labels are proposed work packages, not actual GitHub PR numbers #4/#5. PR-07 onward is the next research milestone, not a hidden requirement for initial historical acceptance. Keep PR-S1/S2 and PR-D1 small and independent; prioritize repairs if G1 fails. Subsequent PRs are grouped by the M5–M9 task IDs and gates in §12.

### 13.2 First work session: status reconciliation checklist

- [ ] Read the current `main` and active development branch, `git status`, recent commits and existing v2 files/configs. Record SHA and any uncommitted changes; do not discard user work.
- [ ] Identify actual runnable commands and baseline test suite. Run existing tests in an isolated environment; report failures separately from the new acceptance suite.
- [ ] Compare implementation with F00–F18. For each task, attach a path/test/run ID if already implemented or validated. Identify exactly the first unresolved dependency.
- [ ] Verify whether data fixtures already exist, their source/date range, schema and hash. Check mark/funding/fee history availability without assuming API access or coverage.
- [ ] Create/update `PROGRESS.md` and `GATES.md`; choose the smallest next PR. Keep full-architecture features off the critical path.
- [ ] Establish a no-trade run and one precommitted price-only strategy as the sole historical acceptance cases. Stop adding features until their accounting and chronology are correct.

### 13.3 Suggested current-sprint configuration

Illustrative research defaults, not venue limits, existing schema guarantees, or trading recommendations. The initial historical acceptance uses a fixed strategy; no fitted funding expert, hierarchy or transfer. A missing required price/funding/fee input is an explicit failure or limitation; it is not silently imputed. Replace illustrative settings with documented data-supported values before running.

```yaml
run:
  mode: replay
  seed: 42
  environment: local_simulator
  allow_signed_orders: false
  stage: m1_smoke
market:
  venue: hyperliquid
  instruments: [BTC]
  decision_interval: 1h
  return_horizons: [4h]   # primary initial target; 1h later if needed
  require_point_in_time: true
simulation:
  initial_equity_usd: 10000
  fill_model: next_observation_conservative
  funding: true
  fees: true
  latency_model: configured
  margin_mode: isolated
  # Explicit fee, funding, mark, slippage and latency inputs required.
portfolio:
  policy: fixed_capped_signed_target
  leverage_setting: 1
  gross_exposure_cap: 0.5  # illustrative simulated research cap
  per_asset_cap: 0.5
  allow_flat: true
experts:
  enabled: [fixed_price_momentum] # compare with a separate cash/no-trade config
  aggregation: single
  allow_new_experts: false
  enable_memory: false
  enable_transfer: false
risk:
  fail_closed: true
  require_fresh_account_state: true
  require_valid_metadata: true
```

At M2, add `btc_baselines.yaml` with eligible price/funding experts, a common primary target, equal/Hedge/fixed-share aggregation and the same shared portfolio policy. At M3, add `synthetic_regimes.yaml` with paired seeds, regime generator and feedback settings; no execution. At M4 and beyond, use separate experiment-specific configs, not changes to the M1 fixture config.

Proposed commands once entrypoints exist (adapt to the actual repository, do not assume these currently run):

```bash
python -m trading_agents.v2.cli data-audit --config configs/v2/btc_replay.yaml
pytest tests/v2/unit tests/v2/golden tests/v2/leakage -q
python -m trading_agents.v2.cli replay --config configs/v2/btc_replay.yaml
python -m trading_agents.v2.cli report --run-id <run_id>
# After M2/M3 interfaces are implemented:
python -m trading_agents.v2.cli benchmark --config configs/v2/experiments/e20_synthetic.yaml
python -m trading_agents.v2.cli benchmark --config configs/v2/experiments/e21_btc_hierarchy.yaml
```

### 13.4 Hand-calculated golden acceptance case (illustrative independent oracle)

Use a deterministic fee rate of 0.05% per fill and one funding event of +0.01% on $102,000 mark notional for this fixture only. These are chosen test values, not Hyperliquid's verified rates. Assume no slippage, no external flows, and no other settlements. Funding debits a long in this simplified fixture; actual accounting must use the documented venue reference/convention.

| Event | Position (BTC) | Cash / collateral balance (USD) | Unrealized PnL (USD) | Equity (USD) |
|---|---:|---:|---:|---:|
| Start | 0 | 10,000.000 | 0 | 10,000.000 |
| Buy 0.02 at 100,000; fee 1.00 | 0.02 | 9,999.000 | 0 | 9,999.000 |
| Mark 102,000 | 0.02 | 9,999.000 | 40 | 10,039.000 |
| Funding debit 0.02 × 102,000 × 0.0001 = 0.204 | 0.02 | 9,998.796 | 40 | 10,038.796 |
| Sell 0.01 at 102,000; realize 20; fee 0.51 | 0.01 | 10,018.286 | 20 | 10,038.286 |
| Mark 101,000 | 0.01 | 10,018.286 | 10 | 10,028.286 |
| Sell remaining 0.01 at 101,000; realize 10; fee 0.505 | 0 | 10,027.781 | 0 | 10,027.781 |

Expected final gross realized PnL = $30; total fees = $2.015; funding debit = $0.204; final net PnL = $27.781. Reserved initial margin is a separate availability quantity, not a cash expense. Use the fixture's chosen rounding precision and explicit tolerances, not silent currency truncation. Add mirrored short, reversal and duplicate funding/fill cases; independent expected values must not be generated by the same production accounting implementation being tested. For leakage, mutate events strictly after a given decision cutoff and assert earlier forecast IDs/values, target quantities and order intents are unchanged.

Then run one small historical BTC slice for cash and the fixed price-only policy. Require artifact reconciliation and repeatability before interpreting any predictive or financial result. **No return/Sharpe threshold is required for M1.**

### 13.5 What the first acceptance report must contain

- [ ] Code SHA, run/config/data hashes, dependency versions, dataset coverage and date range, decision and fill rules, fee/funding assumptions and explicit fidelity limitations.
- [ ] Test table: accounting, time-order, no-leakage, funding/fee signs, repeatability, no-trade, risk guards and unsupported mechanics, with evidence links.
- [ ] Equity bridge: initial equity + realized/unrealized PnL − costs + net funding + external flows = marked final equity under documented conventions. Report reconciliation error and tolerance.
- [ ] Separate tables of predecision forecasts/targets, simulated fills and mature labels. Show example decision time, first eligible fill and maturity time to demonstrate causality.
- [ ] Cash baseline and price-only run, not a population-learning performance claim. Record anomalies and remediation tasks.
- [ ] G1 sign-off or failed gate with first repair task. Next issue is M2, not full derivatives integration, after G1 passes.


## 14. Testing, reproducibility, and operations

| Test group | Required cases |
|---|---|
| Data schema | Timestamp units, price/size precision, asset ID, missing fields, duplicates, stale values, expired instruments, delayed publications |
| Leakage | Perturb future data and ensure past decisions unchanged; same-bar open/close; training label overlap; no hindsight regimes; historical revisions; label maturity and update idempotency |
| PnL | Long/short symmetric price change; partial fills; weighted entry; partial close/reversal; fee and funding signs; external flows; leverage invariance at fixed notional |
| Margin | Isolated and supported cross cases; tier boundaries, rounding, mark/oracle distinction, stressed joint shocks, partial liquidation/unsupported flags |
| Simulator | No fill before submission; no fill solely on touch in high-fidelity path; gap/slippage, partial fills, ambiguous OHLC, duplicate event replay, restart |
| Portfolio | PSD covariance, all-zero forecast, flat feasible, caps, rounding, solver infeasible/timeout, missing experts, stale forecasts, reduce-only |
| Learning | Fixed-share normalization; all equal losses; extreme loss; compatibility masks; no update before outcome; archive/reactivation; rollback; correlated evidence |
| Evaluation | Equity-return annualization, drawdown from marked equity, cost accounting, fixed chronological splits, identical evaluation windows |
| Operations | No signed calls in replay/shadow; reconnect/reconcile; client ID uniqueness; unknown status; failure alerts; no secrets in logs |

Use unit tests, property-based invariants, synthetic golden fixtures and deterministic integration replay. Record code SHA, data hash, schema versions, fit cutoff, config hash, seeds, dependency lock, environment, all expert versions, provider coverage, cost assumptions, and trial count in each run manifest. Produce forecast and equity artifacts independently. Protect untouched final test windows from exploratory dashboards and manual retuning.

Operational observability: monitor ingestion lag, stale feeds, missingness, realized/simulated fill discrepancy, margin and gross exposure, model drift, calibration, loss spikes, transfer attempts and risk rejections. Alerts are informational; risk enforcement is in code. Start with structured local logs and a simple report before modifying the existing dashboard. Add dashboard views for coverage, aggregate liquidation maps, gamma scenario uncertainty, expert weights, target vs actual positions, costs and risk state once validated.

## 15. Research direction and decision gates

### 15.1 Mathematical research opportunities

| Area | Potential PopAgent investigation | Prerequisite |
|---|---|---|
| Market microstructure | Predictive role of liquidity depth/OFI under forced flow | Reliable event-time data and nonleaking labels |
| Stochastic processes | Marked point processes, survival analysis, state-space uncertainty | Sufficient observed events and documented coverage |
| Dynamical systems | Feedback between hedging, liquidations and liquidity; instability thresholds | Validate reduced-form effects; avoid unsupported causality |
| Online learning | Switching/dynamic regret, specialist recovery under shifts | Matched synthetic baselines and explicit assumptions |
| Statistical learning theory | Selection bias, repeated testing, generalization and calibration | Frozen candidate/search budget and independent evidence |
| Stochastic/convex optimization | Portfolio construction with costs and risk constraints | Correct accounting and verified return/cost models |
| Stochastic control | MPC and multi-period allocation | Evidence that one-period control is insufficient |

A useful theoretical target is dynamic regret `sum_t [u_t(w_t*) - u_t(w_t)]` relative to a comparator with a switching or path-variation budget, under explicitly defined bounded rewards/convex losses and feedback assumptions. A hindsight oracle is not a tradable strategy. Do not promise a theorem for the full architecture before choosing a tractable formal setting.

### 15.2 Decision matrix

| Result | Next decision |
|---|---|
| Basic simulator fails invariants | Stop all financial evaluation and repair foundation. |
| No point-in-time historical liquidation coverage | Start prospective collection; synthetic experiments only for mechanisms, not financial proof. |
| Liquidation map improves tail/cascade forecasts but not return prediction | Keep as risk intelligence; no directional strategy claim. |
| Options proxies unstable across sign assumptions | Use uncertainty scenarios defensively or omit; no dealer-inventory claim. |
| US derivatives features add no incremental value | Avoid expensive subscriptions and remove from default pipeline. |
| Hierarchy matches or loses to flat/contextual baseline | Simplify; the population mechanism has not earned complexity. |
| Gated transfer does not beat no-transfer | Remove it from default and report the negative result. |
| Recurring specialists benefit from reversible memory | Investigate generalization across assets and regimes; potential primary learning contribution. |
| Backtest profitable only before fees, funding or realistic execution | No demonstrated net trading edge. |
| Positive backtest but fragile shadow/operational results | Remain in research and simulation. |

### 15.3 Recommended academic framing

**PopAgent: Specialization-Preserving Adaptive Expert Learning for Liquidity-Aware Derivatives Portfolio Management.**

The market intelligence contribution is the *incremental predictive and risk value* of liquidation exposure, derivatives-induced order flow and liquidity conditions. The algorithmic contribution, if supported, is hierarchical expert adaptation that preserves recurring specialization and limits negative transfer. The optimizer and exchange integration are essential enabling engineering, not by themselves a novel learning algorithm. A rigorous negative finding is preferable to an expansive system whose components cannot be isolated.

### 15.4 Final execution order (authoritative roadmap: §12)

1. Reconcile current implementation status and repair timing, accounting and reward semantics (M0–M1). Do not expand the legacy method inventory as a substitute for validated evaluation.
2. In parallel, start the synthetic recurrence benchmark (M3) and lawful read-only data feasibility/collection (D0). Do not wait for paid datasets or full exchange integration.
3. Establish a causal BTC price/perp baseline and small compatible fixed expert pool, with matched flat and adaptive controls (M2).
4. Test the explicitly constrained hierarchical mechanism, first synthetically and then in BTC walk-forward experiments (M4); identify the structural contribution beyond a flat mixture.
5. Start M7 joint portfolio after M2 interfaces stabilize, in parallel with M4/M5; use simple forecasts first. Test memory, archive, model-level retention and validated transfer independently (M5). Retain only mechanisms with evidence; redesign failed ones using fresh protocols.
6. Add microstructure/liquidation L1–L8, crypto options and cross-market groups on independent evidence tracks (M6a–c). Evaluate optional R9/R10 after core comparisons; benchmark scale continuously (§17). Missing advanced data does not block core learning tests.
7. Integrate validated domains, expert population, joint forecasts and portfolio/risk/execution modules; run component ablations and the untouched historical evaluation (M8).
8. Run frozen prospective shadow and release reproducible research evidence (M9). Authorized test execution is separately optional; no automatic real-money deployment.

## 16. References and documentation

Links below are implementation references or research motivation, not evidence that PopAgent has already achieved any result. Exchange documentation is mutable: verify current schemas, contract specifications, fees, rates, rate limits, terms and historical coverage at implementation time. The source audit was static and inherited from the uploaded November 29 plan; this revision does not independently verify the current repository, reference links, data-provider coverage or mutable exchange documentation. No new repository code, tests, purchases, provider contracts or backtests were executed.

### Exchange documentation and data

1. Hyperliquid, [Perpetuals info endpoints](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals) — metadata, contexts, known-address account state, funding history.
2. Hyperliquid, [WebSocket](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/websocket) and [Subscriptions](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/websocket/subscriptions) — data collection and connection handling.
3. Hyperliquid, [Historical data](https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data) — archived L2 snapshots, contexts and node fills; coverage limitations.
4. Hyperliquid, [Info endpoint](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint) and [Exchange endpoint](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/exchange-endpoint) — query vs signed actions; verify authorization separately.
5. Hyperliquid, [Margining](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/margining), [Margin tiers](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/margin-tiers) — margin mode, instrument-specific tiers.
6. Hyperliquid, [Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding) — hourly settlement and funding conventions.
7. Hyperliquid, [Liquidations](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/liquidations) and [Robust price indices](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/robust-price-indices) — mark-price risk and account-dependent liquidation thresholds.
8. Hyperliquid, [Contract specifications](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/contract-specifications) — contract units and collateral/quote conventions.
9. Hyperliquid, [Trading documentation index](https://hyperliquid.gitbook.io/hyperliquid-docs/trading) — fees, order types, position and portfolio details.

### Core literature

10. Cont, Kukanov & Stoikov, *The Price Impact of Order Book Events* (2010 preprint; later journal publication). [arXiv:1011.6402](https://arxiv.org/abs/1011.6402). OFI and depth-dependent price impact.
11. Schmeling, Schrimpf & Todorov, *Crypto Carry*, BIS Working Paper 1087 (2023). [BIS](https://www.bis.org/publications/working-paper-1087-crypto-carry). Derivatives basis, leveraged demand and historical crash-risk evidence.
12. Manrique de Lara Martín, *Pressure Points: Liquidation Heatmaps & Market Bias* (Glassnode industry research, 2025). [Methodology](https://research.glassnode.com/liquidation-heatmaps/). Demonstrates an existing Hyperliquid position-based liquidation map; not peer-reviewed proof of directional predictability.
13. Bacry, Mastromatteo & Muzy, *Hawkes Processes in Finance* (2015). [arXiv:1502.04592](https://arxiv.org/abs/1502.04592). Point-process foundations; proposed advanced reading.
14. Barbon & Buraschi, *Gamma Fragility* (working paper, 2020/2021). [SSRN 3725454](https://ssrn.com/abstract=3725454). Estimated dealer gamma, liquidity and price feedback in equities; crypto transfer is a hypothesis.
15. Cboe, [Volatility Insights: Evaluating the Market Impact of SPX 0DTE Options](https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options/) (2023). Evidence that gross flow need not imply large net dealer gamma; market-specific analysis.
16. Herbster & Warmuth, *Tracking the Best Expert* (Machine Learning, 1998). [DOI](https://doi.org/10.1023/A:1007424614876). Switching experts and fixed-share methods.
17. Luo, Wei, Agarwal & Langford, *Efficient Contextual Bandits in Non-stationary Worlds* (COLT, 2018). [PMLR](https://proceedings.mlr.press/v75/luo18a.html). Contextual nonstationarity and regret comparators.
18. Jaderberg et al., *Population Based Training of Neural Networks* (2017). [arXiv:1711.09846](https://arxiv.org/abs/1711.09846). Population-based exploration and exploitation; related work, not justification for unconditional copying.
19. Mouret & Clune, *Illuminating Search Spaces by Mapping Elites* (2015). [arXiv:1504.04909](https://arxiv.org/abs/1504.04909). Quality-diversity motivation for specialist preservation.
20. Boyd et al., *Multi-Period Trading via Convex Optimization* (2017). [Stanford paper/code page](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html). Cost- and risk-aware portfolio control.
21. Bailey, Borwein, López de Prado & Zhu, *The Probability of Backtest Overfitting* (2017). [University repository](https://scholarworks.wmich.edu/math_pubs/42/). Multiple strategy trials and overfitting; not a replacement for chronological evaluation. Supplementary reading: Bailey & López de Prado, *The Deflated Sharpe Ratio*.
22. Gibbs & Candès, *Adaptive Conformal Inference Under Distribution Shift* (NeurIPS, 2021). [Proceedings](https://proceedings.neurips.cc/paper_files/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html). Adaptive calibration; check assumptions and guarantees.

### Additional candidate resources (audit availability, costs and licensing before integration)

- [Deribit developer documentation](https://docs.deribit.com/) — crypto options market data.
- [Deribit API guidance](https://support.deribit.com/hc/en-us/articles/38507223482781-API-guidance) — integration, limits and market data collection.
- [Tardis.dev](https://tardis.dev/), [Glassnode](https://glassnode.com/), [CoinGlass](https://www.coinglass.com/), [Bitquery](https://bitquery.io/) — possible historical/indexed and aggregated datasets; specific coverage not established in this plan.
- [Unusual Whales API](https://unusualwhales.com/public-api) — US options/off-exchange intelligence candidate; investigate timestamp semantics and data license.
- [CME market data](https://www.cmegroup.com/market-data.html), [CFTC Commitments of Traders](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm) — regulated futures/options and delayed positioning reports.
- LLM financial agent related work for later literature review: FinMem ([arXiv:2311.13743](https://arxiv.org/abs/2311.13743)), TradingAgents ([arXiv:2412.20138](https://arxiv.org/abs/2412.20138)), and FinCon. Treat multi-agent roles, memory, strategy generation and model selection as prior-art areas, not stand-alone novelty claims. Perform a dedicated novelty search before paper submission.

---

## 17. Systems, scaling and operational reliability

### 17.1 Capacity ladder — separate from research scope

A system capable of 50 instruments and 100 expert implementations need not trade 50 instruments or enable 100 experts. Expand the supported capacity through load tests; expand the actual universe only when data, economics, risk and research evidence justify it. The following C0–C4 values are **proposed benchmark profiles**, not validated capacity or deployment quotas. Use synthetic/replayed workloads for stress tests without creating real trades. Define expert implementation (algorithm class), trained instance (model version × applicable asset/target), and inference job (one invocation). Multi-output and shared models change actual invocation counts.

| Capacity tier | Assets supported in workload | Expert implementations in workload | Horizons | Data / operating profile | Acceptance milestone |
|---|---:|---:|---:|---|---|
| C0 | 1 | 1–2 | 1 | Local replay, basic price/funding | G1 correctness, serial reference profile |
| C1 | 1–3 | 4–8 | 1–2 | Miniature; BTC/ETH/SOL contexts/trades, scheduled local workers | G2 and G7 where 3 assets; deadline and state tests |
| C2 | 5–10 | 12–24 | 2–4 | Multiple eligible domains, bounded workers and durable archive | Measured concurrent capacity; resource isolation and recovery |
| C3 | 20–25 | 20–40 | 2–4 | Multiple sources/venues, sustained shadow workloads | Durable state, schema migration, restore and soak tests |
| C4 | 50+ | configurable up to 100 | configurable | Stress capability only if justified; distributed workers optional | Measured budget/deadline/recovery under declared workload |

A naive full cartesian workload with 25 assets × 40 models × 2 horizons would emit 2,000 forecasts per cycle. This is an upper-bound illustration, not a measured invocation count; eligibility masks, shared multi-output models and differing clocks reduce it. Record actual active instances, forecasts emitted, parallel jobs, retrainings and model sizes. An hourly decision engine has different latency requirements from 1-second event features or 15-minute event predictions; do not claim high-frequency capacity from hourly-bar replay.

### 17.2 Workload envelope and measurable gate

Before each capacity benchmark, commit a `configs/v2/scaling/cN.yaml` and machine profile. Declare inputs, peak/sustained rates measured from representative data, burst distribution, active instruments/models/targets, inference/training schedules, hardware, disk/retention, network/provider limits, allowed cost, decision deadline and failure behavior. The following proposed test policies are design defaults to confirm on the local hardware, not existing system metrics:

| Metric | Method and initial gate rule |
|---|---|
| Ingestion throughput | Measure representative sustained/peak event rate in defined windows; replay a representative trace at 1× and at least 2× observed peak rate for predeclared duration (e.g. 1h steady + 15min burst); no silent loss, dedup/coverage checked, queue drains within declared recovery bound |
| Decision latency | Timestamp snapshot-ready → forecast → approved simulated intent; record p50/p95/p99/max by clock. Freeze per-clock deadline and maximum missed-deadline rate before test; initial illustrative hourly research profile: 60s deadline, p99 ≤ 45s, no late accepted intent. Faster clocks need separately justified budgets. A missed deadline triggers safe abstention, never a stale trade. |
| CPU/RAM/storage | Record peak RSS, CPU seconds, GPU hours if applicable, bytes/day and backlog; predeclare numeric per-run and per-worker limits from available hardware. Maintain disk headroom and bounded queues; hard cap stops/pauses safely. |
| Training isolation | Run inference with concurrent refits; no inference deadline or snapshot consistency violation due to training. Bound retraining budget, checkpoint atomically, count shadow and validation overhead. |
| Data coverage | Reconcile expected vs observed events per source/time bin, report drops/gaps and availability timestamps; no filling missing flow with zero. Freeze usable-coverage and freshness thresholds per target. |
| State consistency | Zero duplicate applied fills/funding/outcomes or unauthorized exposure increases in deterministic fault tests; ledger discrepancy ≤ independently documented rounding tolerance. One account version and pending-order reserve used in risk validation. |
| Recovery | Inject disconnect, process kill, interrupted writes, duplicate events, stale state and restore from archive; declare RPO/RTO targets per subsystem (proposed local drill: recover committed ledger with zero committed-event loss, reconcile before new risk; target ≤ 5 minutes for a small fixture; feed gaps explicitly reported). Measure actual recovery, not just restart. |
| Cost | Record actual data, compute and inference costs including time/resource estimates; no new external spend by default; obtain approval before any paid provider, cloud instance or larger recurring job. |
| Capacity / trading impact | Sensitivity over simulated notionals and liquidity/turnover; use conservative participation/impact constraints and joint stress. No scaling notional merely because software handles more events. |

The actual numeric workload/deadline/cost and coverage limits must be reviewed and frozen in the benchmark manifest before running. The illustrative values above can be revised using measured pilot characteristics and hardware, not after inspecting confirmatory results. Report safe abstentions separately from deadline passes; a system that never predicts has not demonstrated throughput. Count required decisions, eligible forecasts, attempted/valid/late/missing outputs and queue overflow. If Cn fails, keep C(n−1) as supported capability and optimize measured bottleneck. A scientifically valuable small-scale result can be published without completing C4.

### 17.3 Logical architecture and consistency boundaries

```mermaid
flowchart TD
    COL[Independent read-only collectors] --> EVT[Append-only partitioned event store and manifests]
    EVT --> FEAT[Point-in-time snapshot and feature jobs]
    EVT --> TRAIN[Budgeted training workers]
    TRAIN --> REG[Validated versioned model registry]
    REG --> INF[Bounded inference workers]
    FEAT --> INF
    INF --> AGG[Deadline-aware target-specific aggregation]
    AGG --> PORT[Central portfolio coordinator]
    STATE[Single authoritative account/order state] --> PORT
    PORT --> RISK[Independent deterministic risk checks]
    STATE --> RISK
    RISK --> OMS[Simulated OMS and idempotent fill handling]
    OMS --> LED[Durable ledger and event journal]
    LED --> STATE
    LED --> EVID[Matured outcome evidence and learning scheduler]
    EVID --> TRAIN
    EVID --> AGG
```

Initially implement these as module boundaries on one machine, possibly one Python process. Parallelize pure feature/inference jobs by instrument/domain/target only after serial correctness. Deduplicate by stable event IDs and apply updates effectively once using transactions/idempotent consumers rather than claiming network exactly-once delivery. Use deterministic watermark ordering, bounded queues, explicit backpressure and late-data policies. A decision pins snapshot version, registry version, forecast deadline, account version and pending-order reserves; reject or recompute if the account changes before intent acceptance. Only the authoritative portfolio/risk/OMS state writer may mutate account or create simulated executable intents. Reconcile after restarts, before new risk. Checkpoint commits are atomic and schema/model migrations backward-compatible or explicitly migrated with rollback. No mutable shared model state during inference.

| Component | Start with | Consider only after profiling |
|---|---|---|
| Historical storage | Partitioned Parquet and checksums; existing local raw SQLite evidence preserved | Object storage with manifest/version policy |
| Transactional state | SQLite with single writer, durable transactions and tested backup | PostgreSQL if concurrency/durability justifies it |
| Research queries | DuckDB and bounded batch jobs | Distributed analytical processing |
| Parallel work | Python process pool, bounded CPU/BLAS threads | Resource-managed Ray or workers if local pool inadequate |
| Transport | Bounded local queues and durable cursor | Redis Streams/Kafka only for demonstrated multi-process needs |
| Monitoring | Structured logs, health/checkpoint report, local supervision | Prometheus/Grafana and centralized monitoring |
| Deployment | Reproducible lockfile, isolated process, versioned config | Containers and managed services subject to budget/approval |

Do not adopt Kubernetes or distributed infrastructure merely because the architecture diagram looks large. Profile ingestion, storage, feature joins, model inference, training and optimizer separately; optimize bottleneck first. The serial reference must remain runnable to verify parallel outputs against it.

### 17.4 Retention, backup and collector operations (P0 now)

The reviewed collector had a 5 GB local evidence stop limit and depended on the host being awake/connected. The full flow experiment is months of data collection even without gaps; estimate storage from actual bytes/day rather than assume it fits. Maintain retention classes: frozen protocol/evidence (immutable and retained), raw events needed to reconstruct features (archive with checksums and access rights), normalized/derived data (recomputable where raw and code retained), transient logs/caches (bounded expiry). Keep partition manifests with hashes, schema, time coverage, source/license, size and reconstruction steps. Never silently discard raw unrecoverable observations to create room; pause new collection safely if limit reached. Only alter the 5 GB guard, collector service, retention, schedule or hosting after approved plan. Back up data and ledger separately; verify restoration on test copy. Checkpoint lag is not live state. Preserve Binance pause.

### 17.5 Fault and graceful degradation matrix

| Fault injection | Mandatory response / evidence |
|---|---|
| Missing optional options, flow or liquidation feed | Mask dependent forecasts and affected features, record reason/coverage, normalize eligible weights; do not fabricate values |
| One expert exception, timeout or NaN | Reject output and log; if others valid, recompute eligible weights; otherwise no new risk |
| All forecasts invalid or snapshot stale | No new risk; predeclared safe action only from reconciled state |
| Training/checkpoint fails or model version invalid | Keep last approved still-valid model or disable expert; never use partially written checkpoint |
| Memory/transfer service fails | Fall back to validated memory-free gate, retain evidence for later reconciliation |
| Data backlog/queue overflow, host disconnect | Backpressure or pause, record missing intervals, rebuild snapshot and verify coverage before resuming |
| Risk/optimizer timeout, invalid covariance or stale account | Block new exposure; no permissive fallback; recover/reconcile before any permitted action |
| Concurrent proposals exceed shared margin | Central coordinator serializes/reserves pending exposure; reject/resize and recheck against current version |
| Duplicate/out-of-order fill, funding or outcome | Idempotent application, sequence/reconciliation checks, no double update |
| Crash during commit / unknown submission | Restore committed state, reconcile outstanding intents; never blindly retry |
| Disk nearing cap, corruption, schema incompatibility | Halt collection/affected runs safely, preserve evidence, verify archived partition, migrate or roll back |
| Unexpected drawdown or margin breach | Apply deterministic research risk policy and incident logging; no learning override |

### 17.6 Scaling task IDs, gates and deliverables

- [ ] **S00** Record actual machine specs, existing collector limits/health, observed event rates, storage growth and data license; keep documented operational constraints intact.
- [ ] **S01** Establish manifest-based capacity benchmark config, serial reference runner, instrumentation and per-clock deadlines, resource budgets and measured baselines for C0.
- [ ] **S02** Establish raw/normalized/derived retention plan, verified archival/backup and restore drill; no unapproved retention, purchases or collector changes. Coordinate with D06.
- [ ] **S03** Add bounded queues, deterministic ordering, idempotent consumer checkpoints and safe backpressure; test duplicate and interrupted writes.
- [ ] **S04** Establish authoritative portfolio state/version, pending-order reserve, atomic risk/OMS transitions and concurrent intent tests; tie to P77 and G7.
- [ ] **S05** Add structured metrics and failure logs for ingestion lag, backlog, gaps, memory/CPU, inference/training, risk rejection, fill discrepancy, model version and recovery; define incident ownership.
- [ ] **S10** Run miniature C1 benchmark with eligible four-expert workload and then joint three-asset portfolio once G7 passes. Compare serial/parallel deterministic output on fixed fixtures.
- [ ] **S11** Introduce bounded local process workers only if profiling justifies; separate training and inference budgets, cache features by snapshot ID and pin model versions. Test worker timeouts and disabled-domain behavior.
- [ ] **S12** Benchmark C2 with realistic replay/synthetic stress, 1× and 2× peak rate, declared latency/RAM/disk constraints and fault matrix. Publish accepted scope and bottlenecks.
- [ ] **S13** Implement versioned deployment/config migration and rollback, supervised process restart, durable backup and restore procedures. Test read-only shadow guards on every deployment.
- [ ] **S14** Test C3 sustained/soak profile with multi-source data and failure scenarios; measure daily growth, deadline misses, backlog drain and recovery. Upgrade storage/transport/compute only with measured necessity and approval.
- [ ] **S15** Optional C4 large-scale stress capacity, using synthetic/replay workloads before actual coverage. Verify per-target eligibility, reproducibility, shared risk, capacity and operating cost. Do not deploy more assets or models without financial/data gates.
- [ ] **S16** Evaluate simulation trading capacity vs notional, conservative participation, depth, slippage, liquidity stress and turnover. Do not extrapolate tiny-trade returns to large capital; report limits/uncertainty.
- [ ] **S17** Publish scaling report per level: hardware, trace/seed/hash, rates, active instances and forecasts per clock, latency percentiles, CPU/RAM/storage, costs, missingness, fault outcomes, RPO/RTO, decisions and unresolved bottlenecks.

**Gate GS (per capacity tier):** accepted hard accounting/chronology/risk invariants, numeric workload profile frozen, no unauthorized risk or unexplained duplicate/loss in specified fault cases, measured deadline/coverage/resource/recovery targets met, backup/restore validated and cost approved. A capacity gate failure blocks claiming that tier, not unrelated synthetic algorithm research. Deliver `SCALING_PLAN.md`, `OPERATIONS.md`, capacity configs, fault/benchmark outputs and dated gate records. Complete full-system integration at the highest justified supported tier, not a mandatory arbitrary asset count.

## 18. Documentation and Codex execution handoff

### 18.1 Single source of truth and repository documentation

| File | Responsibility |
|---|---|
| `README.md` | Concise current status with date and evidence, target diagram, near-term milestones, five tracks, blockers, capacity-vs-deployment distinction and links |
| `docs/v2/MASTER_ROADMAP.md` | This canonical master plan, dependencies, task IDs, acceptance and research register; update here first when changing roadmap |
| `docs/v2/ARCHITECTURE.md` | Extract interfaces, diagrams, run modes and module boundaries from §§3–4 and 17; refer to master IDs |
| `docs/v2/DATA_STRATEGY.md` / `DATA_FEASIBILITY.md` | Dataset matrix, coverage, license, collection, retention, blocking rules and current verified checkpoints |
| `docs/v2/EXPERT_REGISTRY.md` / `LEARNING_SPEC.md` | Expert targets/versions, actual mathematical learning rule, R1–R10 experiments and admission/transfer constraints |
| `docs/v2/LIQUIDATION_ENGINE.md` / `OPTIONS_INTELLIGENCE.md` | L1–L8, map and event contracts, proxy/Greek assumptions, validation and financial intelligence details |
| `docs/v2/PORTFOLIO_AND_RISK.md` | Joint allocation, signed accounting, risk, simulation assumptions, risk-invariant tests |
| `docs/v2/EXPERIMENT_PROTOCOL.md` | RQ/R/E/L crosswalk, preregistration templates, baseline/metric definitions, frozen evaluation manifests |
| `docs/v2/SCALING_PLAN.md` / `OPERATIONS.md` | C0–C4 profiles, retention, monitoring, fault/recovery tests and approved operation constraints |
| `docs/v2/PROGRESS.md` / `GATES.md` | Evidence-linked task/gate status; not a second copy of the roadmap |
| `docs/v2/ADR/` | Versioned architecture decisions, alternatives, reasons, constraints and rollback |

Do not create many empty documents or duplicate specifications on day one. Commit README, master plan and progress/gate registers first; extract and populate supporting files when the relevant work package begins, link only files that exist, and keep the master IDs authoritative. Retain historical `docs/ARCHITECTURE.md`, pilots and paper artifacts with explicit legacy labeling. Do not fabricate benchmark results, cite draft CLI commands as runnable, or treat a checked box as proof of scientific superiority.

### 18.2 Suggested README roadmap overview (adapt to verified current state)

Use one short table in README, with links to detailed task/gate sections; do not paste the entire master plan.

| Integration milestone | Actual deliverable | Parallel research and evidence |
|---|---|---|
| M0/M1 | Integrate audited pilot work into one trustworthy BTC replay | Data audit, synthetic benchmark M3, retention/capacity C0 |
| M2 | Miniature PopAgent, 2 domains/4 compatible experts and full feedback | R1/R2; price/funding development baseline; C1 |
| M4 + M7 | Core flat/contextual/hierarchy comparisons and early joint BTC/ETH/SOL portfolio | R3/R4; matched risk; G7 required for definitive joint financial test |
| M5 + M6a/b/c | Continual learning and independent financial intelligence | R5–R8; liquidation L1–L8; options/cross-market data gates; C2–C3 where justified |
| GX | Optional dynamic populations and budget-aware retraining | R9/R10 with conventional controls, optional GAUSE-inspired comparison |
| M8 | Complete modular PopAgent and integrated comparisons | R11; supported domains only; scaling and fault acceptance |
| M9 | Frozen prospective shadow and reproducible research release | No automatic real-money execution; optional C4 capacity if justified |

State the five tracks (learning, data, financial intelligence, portfolio, scale) as parallel. Show current blockers by *experiment*, not one global pause. Cite status dates and branch/commit/run IDs. Explicitly retain the frozen three-forecast 5,000 matched-row requirement and distinguish the exploratory diagnostic. State that negative pilot results do not establish profitability or evaluate the complete PopAgent learning mechanism. Keep six domains as target architecture, not already enabled. Show which pilot PRs are open/merged after checking GitHub.

### 18.3 Execution protocol for Codex after README approval

1. **Reconcile:** run DOC00–04; snapshot status, inspect PRs and actual tests, preserve user changes. Show documentation diff before implementation. Do not push to a user's default branch without requested approval/workflow. If already authorized to edit documentation, update only documentation in that first change.
2. **Select:** after the user directs execution, choose the first unresolved hard prerequisite (normally F00–F18/G1). Record task ID, dependencies, file paths, test plan, budget and assumptions. In parallel prepare D0/M3/S00–05 only where resources and existing permissions allow. Do not resume paused experiments or change locked protocols. Do not start unapproved new automations or purchases.
3. **Implement:** smallest reviewable PR; reuse verified primitives, add independent tests, run targeted and appropriate regression suites. Preserve original data and immutable hashes. Keep new work isolated from legacy defaults. Report failures rather than bypassing tests or source locks.
4. **Evaluate:** for scientific tasks freeze the protocol, target, matched baselines and test set before running; log all variants, seeds and exclusions. Use fresh evidence for revisions. Gate output must distinguish hard engineering pass/fail, data readiness and scientific `supported`, `inconclusive`, `not supported` or `deferred`.
5. **Record:** update PROGRESS/GATES with commit/PR, commands, tests, dataset/run hashes, actual metrics and uncertainty, limitations, costs and blockers. Update README only for material verified milestone/status changes. Keep the new architecture runnable in minimal form even if an experimental extension fails.
6. **Advance:** proceed to next unblocked task under user-approved scope. G1 → G2; M3 synthetic and D0 independent; M4 and M7 begin early; M5/M6 in parallel; GX optional; M8/R11 then M9. Do not sacrifice accounting/causality for speed. If a hypothesis fails, preserve negative result, diagnose mechanism, propose predeclared next study or defer. An unsupported option/LLM/transfer model is disabled, not silently required for final runtime.

**Required final handoff report for each implementation batch:** what changed; task/gate IDs; actual branch/commit; evidence links; commands executed and test counts; protocol/data versions; measured results vs acceptance criteria; negative/blocked/inconclusive findings; operational or financial limitations; remaining next actions. No claims of background operation or tests that were not run. No actual orders, credentials, new paid services or unsupported access circumvention. Research-only replay/shadow remains the default.

### 18.4 Provenance and decisions in this consolidation

- Technical backbone: uploaded `PopAgent_V2_Implementation_Plan(1).md` (Nov 29) and `PopAgent_V2_1_Master_Implementation_Roadmap.md` (Nov 30). Retained existing target architecture, mathematical formulations, technical contracts, prior task IDs, golden fixture, research evaluation and references.
- Reviews: the supplied `Pasted text(3).txt` and `Pasted text(4).txt`, plus preceding README review. Adopted miniature four-expert architecture, R1–R11 register, independent data collection, L1–L8 program, early portfolio track, explicit LLM boundary, fault matrix, and compute-aware learning allocation.
- Consolidation decisions: five independent tracks plus shared foundation rather than four (portfolio is explicitly separate); retain M0–M9 numbering rather than renumber and break task references; add GX/GS and C0–C4 capacity tiers, separate from S0–S4 conceptual scope. M7 is early and parallel rather than chronologically seventh. Capacity targets and proposed quantitative engineering gates are design assumptions to validate before execution. Scientific thresholds require preregistration, not arbitrary performance promises.
- Verification boundary: prior README/PR review and supplied reports are dated evidence; no new repository fetch, code execution, experimental replication, provider/license verification, current collector check, deployment or GitHub modification was made in this document revision. DOC00/F00 re-check mutable state and source audit findings before work. No purchase, automation change, data collection expansion or live trading is authorized by this roadmap itself.

---

**Definition of success (research, not trading deployment):** a reproducible, causally evaluated derivatives research system with an auditable equity ledger, honest coverage/uncertainty, controlled portfolio risk, and evidence showing whether each new market intelligence and adaptive-learning mechanism earns its complexity. The first successful milestone is reliable scientific measurement—not leverage, a visually impressive dashboard, or an attractive backtest.
