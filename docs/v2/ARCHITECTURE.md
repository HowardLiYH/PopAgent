# PopAgent V2 target architecture and implemented boundaries

Moved from the Stage 21 README without deleting any of its eight diagrams. These describe architecture and evidence scope, not an authorization to activate every module. The [current scope decision](SCOPE_DECISION_20261201.md) controls immediate work; GS, M8/M9, options and cross-market expansion are deferred. No diagram certifies production capacity or a profitable model.

```mermaid
flowchart LR
    M0["M0: contracts and audit pass<br/>integration complete"] --> M1["M1-M2: causal miniature<br/>engineering accepted"]
    M1 --> M7["M7: joint comparison complete<br/>generalization open"]
    M0 --> M3["M3: synthetic controls pass"]
    M3 --> M4["M4: all comparisons complete<br/>hierarchy not promoted"]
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

This is the implemented research path on main, with the full target system still incomplete.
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
margin and currency conversion are not certified. [Joint evidence](M7_PORTFOLIO_VALIDATION.md).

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

See [M4 results](M4_HIERARCHY_ABLATION.md) and
[M5 results](M5_CONTINUAL_LEARNING_REPORT.md). A negative experiment can be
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

