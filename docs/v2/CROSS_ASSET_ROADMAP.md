# Cross-asset roadmap extension — XA v1, December 1, 2026

This is an additive research extension to [V2.2](MASTER_ROADMAP.md), not a replacement
master or a new production-readiness count. [Execution scope](CROSS_ASSET_WORK_PACKAGE.md).
The full six information domains remain: price/statistics, funding/positioning,
microstructure, liquidation, options/hedging and cross-market information.

## Mapping and dependencies

| XA work | Existing roadmap connection | Current deliverable / later gate |
|---|---|---|
| XA0 reconciliation | DOC/F00 governance, all gates | Documentation and evidence only |
| XA1 catalog / XA2 feasibility | D0; M6a/M6c; GD/G6 | Namespaced instrument/reference catalog, causal data audit; no parent-gate pass |
| XA3 instrument/account design | F02 contracts; M1/M7; G1/G7 | Versioned sessions, corporate actions, currencies, isolated collateral; implementation approval later |
| XA4 expert study drafts | M2/M6; GX scientific admission | One target-specific information test, eligible data and precision before fitting |
| XA5 solver design | M7; GS | N-asset convex proposal and independent fixtures, preserve exact 3-asset grid; no capacity certification |
| XA6 shared/sparse design | M4/M5 research questions; GX | New complementary-information hypothesis; prior candidates stay closed, F1 deferred |
| XA7 integration / prospective | M8/M9; G8/G9 | Relevant scientific/hard gates plus explicit unused-confirmation authorization |

```mermaid
flowchart TD
    Scope["XA0: scope + preserved evidence"] --> Catalog["XA1: actual product identities"]
    Catalog --> Data["XA2: native/reference data + availability"]
    Data --> Accounts["XA3 design: instruments + separate accounts"]
    Data --> Studies["XA4 design: one useful forecast or risk target"]
    Accounts --> Solver["XA5 design: N-asset solver + account constraints"]
    Studies --> Experts["XA6 design: shared / specialized information"]
    Solver --> Approval["Separate implementation and study approvals"]
    Experts --> Approval
    Approval --> Later["XA7 later: validated integration + frozen confirmation"]
    Liq["Independent liquidation source clarification"] --> Data
```

Asset class (crypto/equity/ETF/index/metals/energy) and information domain are two
axes of possible specialization, not a Cartesian-product quota of experts. A small
useful system is acceptable. A shared model can condition on asset identity and need
not produce the same prediction for every asset.

The indicative scale path is the current three crypto assets, a five-reference
feasibility panel if eligible, then optionally 8–12, 20–30 and 50+ instruments only
when evidence and measured resources justify it. These are neither mandatory
listings nor approved workloads. An ETF-linked perp remains a derivative; an index
fallback must be labeled as an index, not silently renamed SPY/QQQ.

The existing three-asset ledger/grid and reference tests stay fixed. Multi-venue
reporting can aggregate economic exposures, but collateral cannot be pooled across
separate accounts/deployers/venues by arithmetic. The later architecture plan must
state unsupported assumptions and independent expected fixture values.

Completed A–F0 findings, disabled January–March 2027 reservation and unused MPP
primary seeds are retained. Stopping on source/timing/power failure is a valid
feasibility output. Design completion never checks an implementation task.

## Evidence-informed continuation map

XA0–XA2 audits are complete. [Five-reference native bars](CROSS_ASSET_DATA_FEASIBILITY.md)
are schema-usable; full replay and independent power remain unresolved. Completed
plans: [XA3 architecture](CROSS_ASSET_ARCHITECTURE.md),
[XA4 first study](CROSS_ASSET_EXPERT_PROTOCOL_DRAFT.md),
[XA5 solver ADR](CROSS_ASSET_OPTIMIZER_DESIGN.md),
[XA6 shared/sparse extension](CROSS_ASSET_MOE_EXTENSION.md).
[Liquidation clarification](LIQUIDATION_SOURCE_CLARIFICATION_XA.md) remains blocked.

| Conditional next stage | Gate before new execution | Current decision |
|---|---|---|
| XA3 local implementation | Explicit scope, exact instrument rules or labeled synthetic fixtures; unchanged core regression | DESIGN COMPLETE / NOT AUTHORIZED TO IMPLEMENT |
| XA4 design study | Licensed causal native panel, frozen masks/target/controls/budget and informative precision proposal | DRAFT COMPLETE / SOURCE-TIMING-POWER UNRESOLVED |
| XA5 N-asset solver | Genuine approved workload, XA3 account contracts, independent mathematical fixtures | DESIGN COMPLETE / DEFERRED |
| XA6 F1 | Complementary-information or measured-cost premise, matched controls, full-decision power and approval | DESIGN COMPLETE / F1 DEFERRED |
| XA7 portfolio integration | Relevant engineering/scientific gates, account/execution fidelity, approved unused confirmation | DEFERRED / LOCKED |
| M8/M9 prospective activation | Accepted integrated protocol and explicit schedule/operation authorization | LOCKED; all app schedules remain cancelled |

No larger panel, fresh reserve, collector, solver or experiment begins automatically.
The first source decision is contract/history clarification, with no purchase.
