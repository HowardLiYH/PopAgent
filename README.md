# PopAgent: Adaptive Expert Populations for Perpetuals Research

PopAgent tests whether combining predictive experts, adapting their weights, and preserving specialist knowledge improves decisions in perpetual-futures markets. The target is a modular research system with causal evaluation, a reconciled derivatives ledger, joint portfolio allocation and independent risk controls.

**Status: December 1, 2026.** Free-data pilots and an independent Hyperliquid collector exist. The V2 contracts, learning controls and single/joint-asset offline simulator pass 103 tests, deterministic replay and accounting checks. M3 synthetic controls include 240 cases; cached BTC/ETH/SOL four-expert comparisons also completed without a robust equal-weight gain. The frozen M4 hierarchy failed its promotion rule. M5 completed 192 synthetic cases: some memory/transfer error gains, but no component passed all resource/protected-data criteria. Joint portfolio and longer financial-utility gates remain open. Pilot results have **not established a robust trading advantage** and do not test the full PopAgent learning mechanism.

**Canonical plan:** [V2.2 master roadmap](docs/v2/MASTER_ROADMAP.md) · [All task checkboxes and evidence](docs/v2/PROGRESS.md) · [Acceptance gates and data readiness](docs/v2/GATES.md). V2.2 supersedes the earlier phase ordering. Historical reports and frozen protocols remain intact.

## Where we are now

**Publication Stage 17 — integration candidate prepared; full portfolio study and audit running.**
**Roadmap focus: D0 data readiness and M7 longer portfolio evaluation.** These stage
numbers describe incremental GitHub deliveries; they are separate from roadmap
milestones M0–M9.

- **Latest completed delivery:** [Stage 17 integration/audit checks](docs/v2/INTEGRATION_REVIEW.md): frozen pilot preservation, 103 V2 tests, 44 pilot tests and 21 migration tests. Earlier: [Stage 16 runner validation](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M7_LONG_RUNNER_VALIDATION.md): 101 offline tests, 21 unchanged reference replays and nine repeated/restored development policies. Earlier: [historical settlement cache](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/FUNDING_HISTORY_VALIDATION.md): 6,021 verified records, 66 public requests, $0. [Stage 13 M5 results](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md): 192 cases, no component promoted.
- **Current work:** [longer joint utility protocol](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M7_LONG_UTILITY_PROTOCOL.md), two chronological periods, nine policies and three cost/latency profiles. The frozen 54-trial run is in progress; all trials and audits must complete before comparative conclusions.
- **Next:** run all 54 declared trials offline, audit every result, then address the [review priorities](docs/v2/REVIEW_FOLLOWUP_20261130.md): integration, memory profiling, expert quality and measured scale.
- **Task register:** **63 of 126 tasks validated**, 63 unchecked. This counts documented deliverables; it is not a percentage of production readiness.
- **Validation:** **103 V2 offline tests pass.** G0–G3 have scoped engineering/control acceptance; M4/M5 candidates earn no scientific promotion. No capacity tier is certified.
- **Branch boundary:** PRs #7 and #6 merged V2 into the Hyperliquid development branch. PR #5 merged an earlier revision, so the open [PR #4](https://github.com/HowardLiYH/PopAgent/pull/4) still lacks V2. [PR #9](https://github.com/HowardLiYH/PopAgent/pull/9) prepares consolidated integration into main; [PR #8](https://github.com/HowardLiYH/PopAgent/pull/8) carries the ongoing study. See the [verified integration map](docs/v2/REVIEW_FOLLOWUP_20261130.md#integration-snapshot). Main documentation does not imply code integration.

| Delivery stages | Completed evidence | Remaining boundary |
|---|---|---|
| 1–3 | Contracts, replay/accounting, baseline and synthetic infrastructure | Integration/release review |
| 4–5 | Binance access restored; corrected cached comparisons and full four-expert BTC loop | Historical availability/execution are modeled |
| 6–7 | Frozen hierarchy controls and M4 results | Candidate rejected; longer utility still open |
| 8–9 | Shared BTC/ETH/SOL account, risk admission and 21 joint engineering replays | Longer comparative and generalization tests |
| 10–13 | Preregistered M5 memory, archive, parameter-retention and transfer studies | No promotion; real recurrence confirmation open |
| 14 | Bounded historical downloader validated; eight architecture diagrams published | Completed |
| 15 | Complete funding cache verified; longer utility protocol frozen | Completed |
| 16 | Longer runner validated; compact records and reversible checkpoints | Completed |
| **17 — active** | Integration candidate and financial auditor validated | Finish 54 trials/audit; main integration review |

```mermaid
flowchart LR
    M0["M0: contracts and audit pass<br/>integration open"] --> M1["M1-M2: causal miniature<br/>engineering accepted"]
    M1 --> M7["M7: joint replay passes<br/>longer evaluation ACTIVE"]
    M0 --> M3["M3: synthetic controls pass"]
    M3 --> M4["M4: comparison complete<br/>hierarchy not promoted"]
    M4 --> M5["M5: synthetic studies complete<br/>no component promoted"]
    D0["D0: data readiness ACTIVE"] --> M6["M6a-c: domain studies<br/>data/value gates pending"]
    M7 --> M8["M8: integrate supported components"]
    M5 --> M8
    M6 --> M8
    GS["GS: measured scale and recovery<br/>acceptance pending"] --> M8
    M8 --> M9["M9: frozen V2 prospective test<br/>future mature evidence"]
    classDef accepted fill:#dcfce7,stroke:#15803d,color:#14532d;
    classDef active fill:#dbeafe,stroke:#2563eb,color:#1e3a8a;
    classDef tested fill:#fef3c7,stroke:#d97706,color:#78350f;
    classDef pending fill:#f3f4f6,stroke:#6b7280,color:#111827;
    class M0,M1,M3 accepted;
    class M7,D0 active;
    class M4,M5 tested;
    class M6,M8,M9,GS pending;
```

## Current status and operating constraints

| Area | Verified state |
|---|---|
| Historical pilots | Matched price/funding/flow comparison, BTC/ETH/SOL replication and liquidation feasibility reports published; evidence and limitations below. |
| Hyperliquid | Public collection active at the **21:20 UTC operational checkpoint**. Last published checkpoint: **15:39 UTC**, zero usable complete flow hours, zero forward predictions and zero simulated trades. Raw incoming trades do not establish usable training coverage. |
| Binance | Frozen runner exists; access returned HTTP 451 earlier. The user explicitly authorized access on November 30; time/BTC mark/book probes returned HTTP 200. Source/state integrity passed; manual refresh on December 1 at 02:03 UTC recorded 4,605 observations and five missed decisions. Original hourly schedule configured ACTIVE; automatic execution after resumption not yet verified. No predictions/fills yet; no orders or credentials. |
| V2 implementation | Isolated `trading_agents/v2/` foundation implemented through `codex/v2-long-utility-2026-11-30`: 103 V2 tests pass; G1/G2/G3 scoped engineering/control gates pass. Four-expert BTC integration, matched forecasting and 21 shared BTC/ETH/SOL replays complete; no alpha promotion. No scientific or scale promotion is claimed. |
| Integration | PRs #5–#7 merged into development bases; #4 remains open with an earlier tree. [PR #9](https://github.com/HowardLiYH/PopAgent/pull/9) prepares the full integration, preserving all 115 pilot files and both frozen locks. Main merge and independent review remain open. |
| Cost and operation | Pilot external data/API/cloud spend: $0. Local compute/storage and existing Codex capacity are still resources. Preserve the existing 5 GB collection cap; the health-check schedule was cancelled at the user’s request; no new paid source or order execution is enabled. |

The [dated evidence snapshot](docs/v2/status/2026-11-30.json) records pre-documentation branch heads and local observations. [Published Hyperliquid status](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/status.json) may lag the local collector. This README is a checkpoint, not a live dashboard.

## Architecture: target design and implemented boundaries

**Diagram legend:** green = implemented and tested within the stated scope; blue =
active work; amber = implemented/researched but not promoted or only partial data;
gray = planned, deferred or awaiting acceptance. Labels carry the same meaning as
colors. A box in the target design does not imply that capability is deployed.

### 1. Intended six-domain research architecture

The target is one coherent portfolio system fed by independently eligible domains.
Price and funding experts are implemented; other domains must earn inclusion through
coverage and incremental-value tests. Unsupported domains can remain disabled.

```mermaid
flowchart TD
    DATA["Timestamped sources<br/>provenance, units, coverage"] --> SNAP["Point-in-time feature snapshots"]
    SNAP --> PRICE["Price/statistical<br/>implemented"]
    SNAP --> PERP["Funding/positioning<br/>funding implemented; wider context partial"]
    SNAP -.-> MICRO["Microstructure<br/>flow pilot; V2 eligibility pending"]
    SNAP -.-> LIQ["Liquidation intelligence<br/>predictive data insufficient"]
    SNAP -.-> OPT["Options/hedging<br/>source and value audit pending"]
    SNAP -.-> CROSS["Cross-market<br/>source and value audit pending"]
    PRICE --> COMPAT["Target compatibility<br/>asset, horizon, units, availability"]
    PERP --> COMPAT
    MICRO -.-> COMPAT
    LIQ -.-> COMPAT
    OPT -.-> COMPAT
    CROSS -.-> COMPAT
    COMPAT --> AGG["Evidence-supported aggregation<br/>simple gates retained today"]
    AGG --> JOINT["Joint forecasts, costs and scenarios"]
    JOINT --> PORT["Central portfolio optimizer"]
    PORT --> RISK["Independent deterministic risk"]
    RISK --> OMS["Simulated OMS and fills"]
    OMS --> LEDGER["Shared ledger and account state"]
    LEDGER --> PORT
    LEDGER --> EVID["Mature outcomes and immutable evidence"]
    EVID --> LEARN["Controlled learning evaluation<br/>promotion gates before enablement"]
    LEARN --> AGG
    classDef tested fill:#dcfce7,stroke:#15803d,color:#14532d;
    classDef partial fill:#fef3c7,stroke:#d97706,color:#78350f;
    classDef future fill:#f3f4f6,stroke:#6b7280,color:#111827;
    class PRICE,COMPAT,AGG,PORT,RISK,OMS,LEDGER,EVID tested;
    class DATA,SNAP,PERP,MICRO,JOINT,LEARN partial;
    class LIQ,OPT,CROSS future;
```

Compatible mean-return forecasts may be averaged. Event probabilities, expected
funding, execution costs and tail scenarios have distinct contracts; they are not
interchangeable numbers. No LLM can authorize orders, leverage or risk exceptions.

### 2. Current runnable V2 offline path

This is the implemented research path on PR #7, rather than the full target system.
The same accounting and risk boundaries serve the BTC slice and the three-asset replay.

```mermaid
flowchart LR
    CACHE["Frozen cached bars<br/>funding receipts and hashes"] --> FEATURES["cached.py<br/>causal features and masks"]
    FEATURES --> EXPERTS["experts.py<br/>4 experts across 2 domains"]
    EXPERTS --> CONTRACT["contracts.py + timing.py<br/>typed forecasts; strict timing"]
    CONTRACT --> GATE["learning.py<br/>equal, fixed-share, contextual controls"]
    GATE --> ALLOC["portfolio.py<br/>past covariance and bounded optimizer"]
    ALLOC --> JOINT["joint.py<br/>one account version and atomic admission"]
    JOINT --> OMS["execution.py<br/>future-observation simulated fills"]
    OMS --> LEDGER["ledger.py<br/>Decimal quantity, fees and funding"]
    LEDGER --> METRICS["metrics.py<br/>marked equity and forecast losses"]
    LEDGER --> LABELS["Mature target outcomes<br/>score once by identity"]
    LABELS --> GATE
    GUARD["guards.py<br/>offline network/order restrictions"] -.-> CONTRACT
    MANIFEST["provenance.py<br/>source/data hashes and artifacts"] -.-> METRICS
```

Execution is a conservative historical bar proxy; arrival times and historical
metadata are modeled. The current supported account is USDT-settled linear perps
with a conservative 1× cross-account envelope. Venue liquidation tiers, isolated
margin and currency conversion are not certified. [Joint evidence](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M7_PORTFOLIO_VALIDATION.md).

### 3. Causal decision and feedback timing

The key rule is that a forecast is committed before its outcome becomes available.
The four-hour historical target below uses a five-minute modeled data lag.

```mermaid
sequenceDiagram
    participant D as Market evidence
    participant F as Features and experts
    participant G as Gate and risk
    participant O as Simulated OMS
    participant L as Ledger and label queue
    D->>F: Closed observation at t, available at t plus 5 min
    F->>G: Forecast for t to t plus 4h, produced at t plus 5 min
    G->>L: Record immutable decision at production plus 1 ms
    alt Risk approved and later trade is eligible
        G->>O: Submit simulated intent after decision
        D->>O: Later eligible trade after modeled latency
        O->>L: Apply actual simulated fill quantity and fee once
    else Missing, stale, invalid or rejected
        G->>L: Record abstention or rejection
    end
    D->>L: Target endpoint arrives at t plus 4h plus 5 min
    L->>G: Update only when outcome availability is strictly before now
```

Missed prospective slots remain missed. Historical replay cannot be inserted into
the frozen forward journal as an on-time prediction.

### 4. Shared-account risk and execution boundary

Pure model work can eventually run in parallel; account mutation remains coordinated.
The present implementation uses a local lock and versioned state, not a distributed
transaction guarantee.

```mermaid
flowchart TD
    MODELS["BTC / ETH / SOL compatible forecasts"] --> TARGETS["One simultaneous target batch"]
    STATE["Authoritative account version<br/>positions, marks, pending orders"] --> TARGETS
    TARGETS --> CHECK["Independent risk validation<br/>freshness, rounding, gross/net, margin, reserves"]
    STATE --> CHECK
    CHECK -->|"reject or halt"| LOG["Auditable reason; no new risk"]
    CHECK -->|"approve"| RESERVE["Atomic version check<br/>reserve worst intermediate exposure"]
    RESERVE --> OMS["Idempotent simulated OMS"]
    OMS -->|"partial fill / fill / expiry"| LEDGER["Reconcile exact quantities and cash flows"]
    LEDGER --> STATE
    OMS -->|"unknown state"| HALT["Freeze new admission<br/>reconcile before resuming"]
    HALT --> STATE
```

Unfilled reductions do not release collateral for a second proposal. Checkpoints
restore the shared account and pending execution state. Tested invariants are not
proof of production durability or exchange-specific liquidation fidelity.

### 5. Learning mechanisms: what earned inclusion

All branches share explicit targets and mature feedback. Routing fixed experts and
retaining learned parameters are different experiments.

```mermaid
flowchart TD
    E["Same compatible forecasts<br/>and delayed outcomes"] --> SIMPLE["M3: equal / fixed-share / contextual<br/>retained research controls"]
    E --> H["M4: constrained hierarchy<br/>comparison complete; no promotion"]
    E --> MEMORY["M5A: competence memory<br/>error gains; CPU gate fails"]
    E --> ARCHIVE["M5A: reversible archive<br/>full-registry accuracy gate fails"]
    E --> COMBO["M5A: memory plus archive<br/>protected bounds inconclusive"]
    PARAM["Actual coefficient updates"] --> BANK["M5B: checkpoint bank vs rolling/replay<br/>misspecified-context degradation"]
    PARAM --> TRANSFER["M5C: future-validated transfer<br/>CPU and stationary evidence fail"]
    SIMPLE --> INTEGRATE["Eligible integration baseline"]
    H -.-> HOLD["Keep research artifacts<br/>disabled pending fresh justified protocol"]
    MEMORY -.-> HOLD
    ARCHIVE -.-> HOLD
    COMBO -.-> HOLD
    BANK -.-> HOLD
    TRANSFER -.-> HOLD
```

See [M4 results](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M4_HIERARCHY_ABLATION.md) and
[M5 results](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md). A negative experiment can be
completed work. It does not justify enabling the tested mechanism.

### 6. Frozen pilots remain separate from V2 research

```mermaid
flowchart LR
    BN["Binance public endpoints<br/>VPN-dependent from current location"] --> BP["Frozen Binance paper runner<br/>original protocol and calendar"]
    HL["Hyperliquid public endpoints"] --> HP["Separate frozen HL pilot<br/>existing local collector"]
    BP --> BJ["Binance arrival/prediction/trade journal"]
    HP --> HJ["HL raw evidence and coverage reconciliation"]
    HJ --> HG["Full candidate gate<br/>5000 usable matched rows still required"]
    BJ -.->|"eligible versioned export"| V2["Separate V2 offline experiments<br/>new run IDs and manifests"]
    HJ -.->|"eligible versioned export"| V2
    V2 --> REPORT["Published scientific and engineering reports"]
```

The Binance automation is configured ACTIVE; automatic execution after resumption
was not verified at the latest checkpoint. The Hyperliquid health automation was
deleted at the user's request; the separate collector remains independent. Neither
pilot is the final integrated V2 prospective test.

### 7. Large-scale architecture: planned progression

This is the intended scaling design from the master roadmap, not deployed
infrastructure. Start on one machine; add concurrency only after profiling and
serial-equivalence checks. All C0–C4 capacity acceptance remains open.

```mermaid
flowchart TD
    COL["Read-only source adapters"] --> STORE["Partitioned event evidence<br/>checksums and retention manifests"]
    STORE --> SNAP["Point-in-time snapshot jobs"]
    STORE --> TRAIN["Budgeted training jobs<br/>isolated from inference deadlines"]
    TRAIN --> REG["Versioned registry<br/>validated immutable checkpoints"]
    REG --> WORK["Bounded inference workers<br/>asset / target / horizon eligibility"]
    SNAP --> WORK
    WORK --> GATE["Deadline-aware aggregation<br/>reject late or invalid forecasts"]
    GATE --> CENTRAL["Central portfolio and independent risk"]
    CENTRAL --> WRITER["Single authoritative account/OMS writer"]
    WRITER --> JOURNAL["Durable journal and tested restore"]
    JOURNAL --> EVID["Mature evidence and controlled updates"]
    EVID --> TRAIN
    EVID --> GATE
    MON["Measured latency, backlog, CPU/RAM,<br/>coverage, cost and recovery"] -.-> WORK
    MON -.-> WRITER
    MON -.-> STORE
```

Local queues, bounded processes and transactional state are the first candidates.
Distributed workers, brokers and hosted databases are conditional options, not
requirements. More assets or models do not imply more trading capacity or an edge.

## Implementation todo list

**M0 audit and migration preparation completed:** [source audit](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/AUDIT.md) · [32-component migration map](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/MIGRATION.md) · [experiment identities](docs/v2/EXPERIMENT_IDENTITIES.md) · [merged PR #6](https://github.com/HowardLiYH/PopAgent/pull/6). Baseline: 84 passed / one pre-existing legacy failure; 21 new isolation/migration tests pass. F00/F01/F09 are complete on the audit branch; F07 and M0 integration remain open; G0 scoped engineering and F08 runtime separation pass V2 tests.

Check a box only when its scoped acceptance evidence is recorded in [PROGRESS](docs/v2/PROGRESS.md) and [GATES](docs/v2/GATES.md). Partial pilot components leave V2 milestone boxes unchecked. A completed scientific comparison can report a negative result; enabling its mechanism needs a separate promotion decision.

- [x] **DOC00–DOC04 — Documentation handoff:** import V2.2, reconcile dated status, publish the task/gate registers and record the next implementation package.
- [x] **F00 — Source audit and baseline:** immutable source/config inventory, dependency snapshot and rechecked legacy issues.
- [x] **F01 — Preserve and isolate legacy behavior:** explicit synthetic reproduction opt-in for CLI/backtest library routes, with labeled output.
- [x] **F09 — Separate experiment identities:** disabled engineering/development/confirmation/shadow reservations and unchanged frozen-pilot references.
- [x] **F02–F06 / F08 — V2 foundation:** immutable contracts, offline modes, target/timing rules, manifests, CI and runtime separation. [Validation](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/FOUNDATION_VALIDATION.md).
- [ ] **M0 — Foundation audit:** review and map existing components; isolate legacy behavior; add typed contracts, target/timing rules, manifests and replay/shadow guards. **G0**.
- [x] **M1 — Tiny reliable BTC replay (scoped engineering):** cash and one price policy; golden accounting, conservative fills, risk/OMS and two reproducible reconciled runs. **G1**; [validation and limitations](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M1_SIMULATOR_VALIDATION.md).
- [x] **M2 — Miniature PopAgent (scoped engineering):** BTC, two domains × two distinct compatible experts, conventional aggregation and complete decision-to-feedback loop; 12 cost/latency controls. [Validation](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M2_BASELINE_REPORT.md). **G2**.
- [x] **M3 — Synthetic mechanism benchmark:** recurring regimes, delayed feedback, known controls and paired seeds. 240 declared control/sensitivity cases; [results](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M3_SYNTHETIC_REPORT.md). **G3 engineering/control pass; synthetic only.**
- [ ] **M4 — Core learning experiment:** [frozen comparison completed](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M4_HIERARCHY_ABLATION.md), hierarchy not supported; longer risk-matched utility (L46) remains open. **G4 scientific promotion fails for this candidate.**
- [ ] **M5 — Continual specialization:** [192 synthetic cases complete](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md), with memory, archive, parameter-retention and transfer controls; none promoted. Real recurrence confirmation remains open; dynamic candidates deferred. **G5**.
- [ ] **D0 — Independent data feasibility:** dataset-specific coverage, availability, licensing, retention and cost decisions. **GD**.
- [ ] **M6a — Microstructure and liquidation:** incremental information tests; aggregate maps/event studies only when their inputs are eligible. **G6a**.
- [ ] **M6b — Options intelligence:** point-in-time chains, Greek units, inventory-proxy scenarios and incremental-value tests. **G6b**.
- [ ] **M6c — Cross-market intelligence:** direct crypto-linked sources first; source-specific ablations and cost decisions. **G6c**.
- [ ] **M7 — Joint BTC/ETH/SOL portfolio:** [Joint foundation implemented and tested](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M7_FOUNDATION_VALIDATION.md): one account, atomic admission, pending reserves, covariance and signed optimization. [21 joint replays validated](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/docs/v2/M7_PORTFOLIO_VALIDATION.md); longer risk-matched/generalization evidence and unsupported currency scope remain. **G7**.
- [ ] **GX — Optional dynamic population and compute allocation:** R9/R10 under matched search/retraining budgets; explicit deferral is valid.
- [ ] **GS — Systems and scale:** measured C0–C4 workload profiles, durable state, bounded resources, recovery and fault tests; begins alongside M0.
- [ ] **M8 — Integrated research system:** eligible domains and supported mechanisms, joint portfolio, component ablations and accepted workload. **G8 / R11**.
- [ ] **M9 — Frozen prospective shadow and research release:** timestamped predictions, simulated trades, matured outcomes and reproducible findings. **G9**. Testnet orders are optional and separately authorized.

### Next acceptance milestones and procedure

**Foundation and scoped M1 engineering complete on [merged PR #7](https://github.com/HowardLiYH/PopAgent/pull/7). M2/G2 and M3/G3 also pass scoped acceptance. M4 core comparison complete without promotion. M5 synthetic comparisons complete without promotion. Active continuation: longer portfolio utility, integration and data/systems work.** PR-00 audit/migration preparation is in [merged PR #6](https://github.com/HowardLiYH/PopAgent/pull/6); the map does not mean components have been ported. F07 remains open for approved integration, while F08 runtime checks now pass. PRs #5–#7 merged into development bases; propagation into main remains open.

Scoped G0/G1 engineering evidence is available; F07 integration remains open. The next acceptance work is **M7/G7 longer portfolio comparisons**, **F07 integration review**, and **GS capacity/recovery**. M5 real recurrence confirmation remains open. Preserve the validated contracts, causal replay, quantity-based ledger, deterministic risk and simulated OMS as learning and joint allocation are added. G1 requires accounting and timing correctness, not positive returns. Keep the minimal BTC configuration runnable as the system grows.

After M0, synthetic work can proceed independently. M2 connects four genuinely distinct experts across two domains; M4 compares learning mechanisms as soon as M2/M3 are ready. M7 develops the joint portfolio early, with G7 required before definitive joint financial claims.

### Five parallel tracks

| Track | Scope and dependency |
|---|---|
| A — Learning | M3 → M4 → M5; R1–R11. Optional R9/R10 belong to GX. Core comparisons do not wait for options or liquidation data. |
| B — Data | D0/GD: independent readiness decision for each dataset; preserve frozen experiments and existing collection limits. |
| C — Financial intelligence | M6a/M6b/M6c and liquidation studies L1–L8; each addition earns inclusion through its own data and value gates. |
| D — Portfolio | M7 once M2 interfaces stabilize; jointly allocate BTC/ETH/SOL and validate shared state/risk. |
| E — Systems and scale | GS from M0 onward: measure capacity, retention, latency, faults and recovery. |

### Capacity targets, not deployed capabilities

| Tier | Proposed assets / expert implementations / horizons | Acceptance scope |
|---|---|---|
| C0 | 1 / 1–2 / 1 | Correct serial BTC reference replay. |
| C1 | 1–3 / 4–8 / 1–2 | Miniature architecture; G7 for a joint three-asset portfolio. |
| C2 | 5–10 / 12–24 / 2–4 | Bounded workers, eligible domains and verified archive/recovery. |
| C3 | 20–25 / 20–40 / 2–4 | Sustained multi-source shadow, durable state and restore/soak tests. |
| C4 | 50+ / up to 100 / configurable | Optional justified stress capacity; no deployment quota. |

**No tier is certified yet.** Model implementations, trained instances and inference jobs are different counts. Scaling uses declared replay/synthetic workloads before claiming operational capacity or expanding the actual asset universe.

### Current blockers by experiment

- **Binance access:** permission granted and public connectivity restored. Preserve the original frozen calendar, missed slots and journals; resumption does not backdate predictions.
- **Frozen full Hyperliquid candidate:** still needs 5,000 **usable matched** training rows plus verified funding/settlement reference evidence. From-scratch hourly flow takes about 208 days before warm-up, gaps and fitting cutoffs. Keep the full three-forecast candidate inactive until its original gates pass.
- **Development baseline:** the existing 3,000-row, two-forecast diagnostic is a separate exploratory experiment. A new simpler prospective trial needs its own frozen protocol and journal.
- **Liquidation claims:** sparse maps and missing cutoff/event evidence block predictive claims. M4/M5, independent options work and M7 can continue.
- **V2 financial evidence:** single-asset engineering invariants and the one-week four-expert funding/feedback replay pass. Historical availability and bar execution remain approximations; 21 shared-account replays pass; longer comparative portfolio validation remains open.

## Completed pilot work and what it established

- [x] **Repair the research backtest in a separate implementation.** Added signed-quantity accounting, fees/funding, chronological feature construction, matured labels, matched comparisons and reproducible artifacts. The primary flow-addition evidence gate did not pass. [Matched experiment](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/results/STAGE2_RESULTS.md).
- [x] **Check other periods and ETH/SOL.** The original encouraging BTC equal-forecast window reproduced, but broader cross-asset replication failed and results were sensitive to costs/delay. This does not establish a transferable strategy. [Robustness report](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/equal_robustness/results/FINAL_ROBUSTNESS.md).
- [x] **Audit free liquidation data before spending.** Thirteen sparse position-snapshot dates supported aggregate-map prototypes. Missing precise cutoff/availability evidence and sparse coverage prevented a credible daily predictive backtest. [Liquidation feasibility](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/results/STAGE3_LIQUIDATION.md).
- [x] **Build the frozen Binance forward runner.** Implemented source locks, audit journals, prediction-before-fill ordering and simulated-trade exports. Setup validation recorded 28 passing tests across the relevant pilot suites. The feed was initially blocked. Public access is restored, frozen integrity passed and the original hourly automation is configured ACTIVE; automatic execution after resumption is not yet verified and no forward performance is claimed. [Setup evidence](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/forward/results/SETUP_REPORT.md). That report records the original setup; the latest checkpoint is [the operational evidence](https://github.com/HowardLiYH/PopAgent/blob/f41338445767f43902bbd2e9204d846f0b915953/artifacts/v2/operations-20261130-2120/checkpoint.json).
- [x] **Build an independent Hyperliquid feasibility pilot.** Public mainnet/testnet information access succeeded. The initial frozen sample contains 4,987 closed hourly candles and 4,989 funding events per asset, without internal hourly gaps. Continuous public trades/contexts, deduplication, integrity checks and coverage reconciliation are implemented. Sixteen deterministic tests passed. A sampled complete minute matched official trade counts and volumes for all three assets. [Setup evidence](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/SETUP_REPORT.md).
- [x] **Run an immediate Hyperliquid price/funding diagnostic.** Across 359 matched four-hour decisions per asset in October–November 2026, all tested models had slightly higher mean squared forecast error than predicting zero return. All six adjusted pairwise improvement intervals included zero. [Diagnostic results](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/diagnostic_results.json).

The Hyperliquid diagnostic uses a separately declared **3,000-row** training minimum and a **two-forecast** mean. The full candidate still requires **5,000 usable matched rows** and averages price, price-plus-funding, and price-plus-funding-plus-flow forecasts. These are different experiments. Historical diagnostic forecasts are not forward predictions; forecast-error reductions are not investment returns.

## Operating the current pilots

The newest pilot code is on `codex/hyperliquid-pilot-2026-11-30`, not necessarily on `main`. For a new checkout:

```sh
git clone --branch codex/hyperliquid-pilot-2026-11-30 https://github.com/HowardLiYH/PopAgent.git
cd PopAgent
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r pilots/hyperliquid/requirements.txt
```

Read the [Hyperliquid operating guide](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/README.md) before bootstrapping data or starting collection. In an existing initialized checkout:

```sh
python pilots/hyperliquid/pilot.py status
python pilots/hyperliquid/pilot.py verify
python -m unittest discover -s pilots/hyperliquid -p 'test_*.py' -v
```

The verified local setup uses Python 3.11+, `/usr/local/bin/python3`, `SSL_CERT_FILE=/etc/ssl/cert.pem`, `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`. The certificate path is specific to that machine; use a valid certificate bundle on another host and keep TLS verification enabled.

| Operation | Current behavior |
|---|---|
| Collector | Continuous local public trade/context stream while the computer is awake and connected; no OS login service or hosted daemon is provisioned. |
| Supervisor | `hyperliquid-free-pilot-health` was deleted at the user’s request on November 30. The separate local collector was not stopped. No automatic hourly refresh/health supervision is currently scheduled. |
| Publication | Compact daily checkpoints, plus the first reconciled complete hourly flow observation for all assets or a persistent integrity halt. |
| Storage | Raw observations, response bodies and SQLite state stay local under ignored `state/`. Collection stops at 5 GB; a longer campaign needs a reviewed retention/archive plan. |
| Missing data | Gaps remain visible. Partial hours are not zero-filled; trade count and volume must reconcile with official candles before flow is usable. |
| Historical reproducibility | Frozen hashes identify the original samples. The rolling candle API cannot reproduce the same historical window indefinitely; retain the original local observations. |
| Source changes | Protocol and implementation locks are checked. Preserve journals and document intentional revisions; do not regenerate a lock to bypass a failure. |
| Binance | The user explicitly authorized Binance work after enabling their VPN; public connectivity passed. Frozen state verified; original hourly schedule ACTIVE again. Preserve its original calendar and keep results separate from Hyperliquid. |

The current collector records trades and asset contexts; it is not a complete liquidation-position collector, historical oracle archive, or full L2 order-book engine. At setup there were no complete hourly flow intervals yet. The [published coverage file](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/status.json) records later progress. Acquiring 5,000 hourly flow observations from scratch takes about 208 days before warm-up, gaps and monthly fitting cutoffs; no immediate full-model activation is promised.

## Repository map and evidence

| Path | Role |
|---|---|
| [`pilots/free/`](https://github.com/HowardLiYH/PopAgent/tree/codex/free-pilot-2026-11-29/pilots/free) | Corrected historical research, accounting primitives and liquidation feasibility. |
| [`pilots/free/equal_robustness/`](https://github.com/HowardLiYH/PopAgent/tree/codex/free-pilot-2026-11-29/pilots/free/equal_robustness) | Frozen period/asset robustness and sensitivity tests. |
| [`pilots/free/forward/`](https://github.com/HowardLiYH/PopAgent/tree/codex/free-pilot-2026-11-29/pilots/free/forward) | Frozen Binance paper runner; original schedule resumed. |
| [`pilots/hyperliquid/`](https://github.com/HowardLiYH/PopAgent/tree/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid) | Independent free collector, data gates, exploratory forecast diagnostic and paper-ledger primitives. |
| `trading_agents/v2/` | Implemented isolated contracts, experts, learning controls, ledger, risk/OMS and joint offline replay on the V2 development branch; propagation into main remains open. |
| `trading_agents/`, `data_pipeline/`, `configs/`, `tests/` | Legacy application and reusable infrastructure; require component-level audit before V2 reuse. |
| `dashboard/`, `docs/ARCHITECTURE.md`, `paper/` | Existing UI and historical design/paper material; not evidence that the V2 roadmap is complete. |

Hyperliquid stages were published separately: [protocol](https://github.com/HowardLiYH/PopAgent/commit/56e20b1298f858093c99b9c732f0b78fc0654df3), [implementation and tests](https://github.com/HowardLiYH/PopAgent/commit/c66bfd1c81fc8c9299c35c1c10a8ebee42d626d7), and [observed results/collection setup](https://github.com/HowardLiYH/PopAgent/commit/fd303a0f168488102d876706e911bfedba9d410f).

## Legacy research context

The original project explores populations that select methods from inventories, online updates, contextual preferences and knowledge transfer. These remain research hypotheses. The existing selector contains synthetic reward bonuses/noise, and some named forecasting/calibration methods are surrogates. Their outputs do not validate financial performance, novelty, or superiority of a particular update schedule.

Historical descriptions and commands remain available in Git history and the legacy source. The current pilots do not run through the original `trading_agents.cli` backtest/live paths. On the audit branch, legacy `backtest`, `selector` and `population` require explicit `--legacy-synthetic`; public `BacktestEngine` runs require `allow_legacy_synthetic=True`. Their outputs are labeled as legacy synthetic/proxy evidence. The planned `trading_agents.v2.cli` commands will only be documented as runnable after implementation and acceptance tests.

## Maintaining the checklist

For every authorized implementation stage, update the relevant task checkboxes in [PROGRESS](docs/v2/PROGRESS.md), the gate evidence in [GATES](docs/v2/GATES.md), and this milestone list when its status changes. Publish reviewable stages to GitHub with code/protocol, validation and result links. Mark completion only after the required evidence exists; keep failed, blocked, deferred and inconclusive findings visible. Do not treat software correctness, data readiness, scientific support and current operation as interchangeable.

[Repository instructions](AGENTS.md) preserve this workflow and record the current explicit Binance authorization. This update does not activate new experiments or change frozen pilots.

## License and attribution

This implementation builds on **TradingAgents** (Apache-2.0) and **Population-Based Training** research.
