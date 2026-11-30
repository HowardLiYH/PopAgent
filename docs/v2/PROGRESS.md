# V2.2 task progress

**Updated November 30, 2026.** This is the live checkbox register for the [master roadmap](MASTER_ROADMAP.md). It supersedes the earlier phase checklist. All **126 canonical task IDs** are represented once. **63 tasks validated; 63 remain unchecked.** Existing pilot accomplishments are listed in the [README](../../README.md#completed-pilot-work-and-what-it-established); they do not complete V2 acceptance milestones.

## How to read and maintain this register

- `[x]` means the task's scoped deliverable and required verification are complete, with evidence. An implementation-only task may finish with validated tests; an experiment task needs its declared report and decision. Neither automatically establishes scientific support.
- `IN_PROGRESS` includes partial pilot work available for migration; it does not mean a background agent is currently working on the task. `TODO` means no verified V2 deliverable yet. `BLOCKED` applies only to the named dependency. `DEFERRED` is explicit scope deferral, not completion.
- `UNVERIFIED`, `IMPLEMENTED`, `VALIDATED` and `REJECTED` are also available statuses. Versioned code alone is `IMPLEMENTED`; the specified acceptance evidence is needed for `VALIDATED`. Record negative research findings faithfully, then decide separately whether to promote a component.
- Each task below has status, owner, dependency, evidence, blocker/decision and next action. Group dependencies apply to every task in that group; the canonical task text defines finer sequencing. For an untouched task, commit/PR, test/run ID and evidence are **none**. For partial tasks, linked pilot artifacts are prior evidence only; V2 acceptance test/run ID is **none**. Owners of future work are **unassigned**; documentation owner is **Codex**.
- At each authorized stage, update task status, exact commit/PR and run/test IDs, protocol/dataset hashes, commands, outcomes/uncertainty and blocker before checking its box. Update [GATES](GATES.md) and material [README](../../README.md) status together; push reviewable stages to GitHub. Keep the original reports and frozen experiments intact.

## Provenance and reviewed baseline

The master file is an exact copy of the supplied V2.2 document, SHA-256 `8da4a5b4c54f46aed2e4c34ddda8925ac511064e755dc649ae985b2f73bed0e2`. Its original unchecked boxes remain specification text; **live completion lives here and in README**. Future scope amendments should be versioned in the master and reconciled here. V2/V2.1 and the prior README phase order are superseded for implementation sequence; their historical evidence is retained. The [previous README](https://github.com/HowardLiYH/PopAgent/blob/e75b3b06a529d5e643b6fcc4624b8929eb44f07a/README.md), [legacy architecture](../ARCHITECTURE.md) and legacy source describe earlier work, not implemented V2 capabilities.

| Reviewed source | Immutable pre-documentation revision / state |
|---|---|
| Main | [`e75b3b06a529`](https://github.com/HowardLiYH/PopAgent/commit/e75b3b06a529d5e643b6fcc4624b8929eb44f07a) |
| Free pilot | [`5c6b2f523ac2`](https://github.com/HowardLiYH/PopAgent/commit/5c6b2f523ac2c4ec654d629ee7193836a4bd68dc); [PR #4](https://github.com/HowardLiYH/PopAgent/pull/4), open draft into main |
| Hyperliquid pilot | [`9a9c41f922c8`](https://github.com/HowardLiYH/PopAgent/commit/9a9c41f922c88bb563a579f0f0092d2e03781be9); [PR #5](https://github.com/HowardLiYH/PopAgent/pull/5), open draft into the free-pilot branch |
| Local observation | [Snapshot](status/2026-11-30.json), 16:31:50 UTC; collector active and both frozen source locks matched |
| Checked-in coverage | [HL status at reviewed commit](https://github.com/HowardLiYH/PopAgent/blob/9a9c41f922c88bb563a579f0f0092d2e03781be9/pilots/hyperliquid/results/status.json), 15:39:02 UTC; zero usable completed flow hours, forward predictions and simulated trades |
| Validation boundary | Read-only repository/PR/local evidence inspection. No exchange requests, fresh source-code test run, experimental rerun, full F00 audit or new literature/provider/license verification in this documentation stage. |

At the initial documentation snapshot, PRs were unmerged. Subsequent merges and the remaining propagation gap are recorded in the [Stage 16 integration snapshot](REVIEW_FOLLOWUP_20261130.md#integration-snapshot). Frozen pilot sources, protocols and calendars remain unchanged.

## Current priority and handoff

1. **PR-00 audit/migration preparation completed within scope:** F00/F01/F09 validated; [component map](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/MIGRATION.md) complete. F07 integration remains open; F08 actual V2 runtime separation now passes foundation tests. [PR #6](https://github.com/HowardLiYH/PopAgent/pull/6) has merged into the HL development branch; main integration remains open. Existing legacy test failure remains explicit.
2. **PR-01 / F02–F06 complete:** immutable contracts, offline run-mode guards, timing rules, manifests and ADRs validated. M3 synthetic work is now enabled.
3. **M1 / F10–F18:** fixture → ledger/golden tests → causal replay → risk/OMS → two-run tiny BTC acceptance. Reach G0 then G1; no profitability requirement.
4. **Parallel when prerequisites hold:** D0 source/retention planning and GS measurement, M3 synthetic controls, then M2 four-expert slice. Begin M7 on stable M2 interfaces; do not delay M4 for liquidation/options or multi-asset completion.

**Active publication stage: 16 — longer utility runner validated before primary outcomes.** [Runner evidence](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_LONG_RUNNER_VALIDATION.md): 101 offline tests, all 21 prior replay identities preserved, nine repeated/restored development policies. Execute the frozen 54 trials next. [Review follow-up](REVIEW_FOLLOWUP_20261130.md) maps 26 recommendations to existing tasks; the master and 63/126 validated count are unchanged.

**Active continuation:** Foundation, local fixture and scoped G1 engineering validation complete on [PR #7](https://github.com/HowardLiYH/PopAgent/pull/7). M2/G2 and M3/G3 now have scoped acceptance. M4 core comparison is complete with no hierarchy promotion; longer utility remains open. M5 synthetic comparisons are complete without promotion; real confirmation remains open. Continue longer M7 utility, integration and data/systems tasks; Binance is authorized and working.

**Named blockers:** BINANCE_PERMISSION resolved for current work: explicit user permission and HTTP 200 public probes; frozen source/state verified, successful 4,572-observation manual refresh at 21:20 UTC; existing hourly schedule configured ACTIVE but automatic execution after resumption not yet verified; four missed decisions retained; HL_MARK_SAMPLE (insufficient Hyperliquid marks; separate cached Binance marks found locally and eligible only for exploratory work); FULL_FLOW_SAMPLE (frozen 5,000 usable-row rule unmet); SETTLEMENT_REFERENCE (historical mark/oracle/funding evidence incomplete); LIQUIDATION_TIMING (sparse maps and unverified availability/events); UNREGISTERED_STUDIES (new protocols/thresholds required before scientific tests). These block the affected experiments only.

**Earlier documentation handoff (before this audit):** root README replaces the old phases with V2.2 milestones, five tracks and capacity targets; this register and GATES add evidence/decisions; MASTER_ROADMAP preserves the supplied plan; the dated JSON preserves inspected state; AGENTS records checklist and Binance rules. This is a separate documentation commit. The next implementation PR is PR-00, not an automatic continuation into a new mechanism or collector.

## Documentation validation

Initial documentation-stage checks passed: exact source-copy SHA-256; 126 unique task IDs matching the master; five checked DOC tasks only; all milestone/gate/study/capacity IDs; 45 local Markdown links/anchors; 17 referenced Git artifact paths; valid snapshot JSON; and `git diff --check`. Results are recorded in the [dated snapshot](status/2026-11-30.json). That initial publication contained documentation paths only. Its checks did not include code tests; subsequent audit/isolation runs are linked under F00/F01/F09. Store subsequent implementation validation with its own task and run IDs.

<a id="docs"></a>

## Documentation handoff

**Dependency:** DOC00–DOC04; user-requested documentation scope. **Owner:** Codex.

- [x] <a id="doc00"></a> **DOC00** — `VALIDATED` — Inspect current `main`, active branches, open PRs and latest checked-in evidence.
  - **Evidence / decision:** [Dated snapshot](status/2026-11-30.json) and immutable evidence links below; metadata/local review only, not the F00 code audit.
  - **Next:** Maintain with future stages.

- [x] <a id="doc01"></a> **DOC01** — `VALIDATED` — Commit this document as `docs/v2/MASTER_ROADMAP.md`.
  - **Evidence / decision:** [Canonical specification](MASTER_ROADMAP.md), byte-for-byte imported; SHA-256 `8da4a5b4c54f46aed2e4c34ddda8925ac511064e755dc649ae985b2f73bed0e2`. Supersession/provenance recorded below.
  - **Next:** Maintain with future stages.

- [x] <a id="doc02"></a> **DOC02** — `VALIDATED` — Update root `README.md` **first**: vision, six-domain target architecture, concise current status with dated evidence and branch links, next two acceptance milestones, five parallel tracks, milestone/scale summary, blockers and links to the master roadmap.
  - **Evidence / decision:** [Root README](../../README.md): milestone checklist, architecture, five tracks, near-term gates and operational blockers.
  - **Next:** Maintain with future stages.

- [x] <a id="doc03"></a> **DOC03** — `VALIDATED` — Create/update `docs/v2/PROGRESS.md` and `GATES.md`, mapping every task to real evidence and distinguishing implementation, software validation, data readiness and scientific promotion.
  - **Evidence / decision:** This 126-task register and [GATES](GATES.md); task coverage, local links and sequencing checked by the documentation validation recorded below.
  - **Next:** Maintain with future stages.

- [x] <a id="doc04"></a> **DOC04** — `VALIDATED` — Present the documentation diff, evidence used, open issues and next implementation PR.
  - **Evidence / decision:** Documentation-only changes to README, master/progress/gates, dated snapshot and repository instructions; handoff and next package below. Implementation had not started in that documentation-only stage.
  - **Next:** Maintain with future stages.

<a id="m0"></a>

## M0 — Audit, contracts and guards

**Dependency:** Current source audit → contracts/guards; D0 is independent. **Owner:** Codex for the PR-00 audit/migration package.

- [x] <a id="f00"></a> **F00** — `VALIDATED` — Record current source/config/dependency/artifact inventory and recheck every §2.1 issue.
  - **Owner / run:** Codex / `m0-audit-20261130`; reviewed commit `a1ea777ad7513c4e0ace997e17246c300791ca90`.
  - **Evidence / decision:** [Source audit](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/AUDIT.md), [immutable inventory](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/artifacts/v2/m0-audit-20261130/baseline/source_snapshot.json), resolved dependency pins, offline 84 passed / 1 pre-existing legacy failure; all 44 pilot tests pass. Zero recorded network attempts. This completes the audit, not G0.
  - **Next:** Complete default legacy isolation, migration classifications and distinct experiment identities; then F02–F06 contracts/guards.

- [x] <a id="f01"></a> **F01** — `VALIDATED` — Immutable legacy/config snapshot preserved; synthetic CLI/default backtests isolated.
  - **Owner / run:** Codex / `m0-audit-20261130`; [PR #6](https://github.com/HowardLiYH/PopAgent/pull/6).
  - **Evidence / decision:** [Source snapshot](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/artifacts/v2/m0-audit-20261130/baseline/source_snapshot.json), [isolation and migration](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/MIGRATION.md), [21 passing migration tests](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/artifacts/v2/m0-audit-20261130/isolation/migration.json). Explicit opt-in and labels preserve historical reproduction; financial defects remain documented.
  - **Next:** Keep the archived comparison separate; implement actual V2 guards under F02–F04.

- [x] <a id="f02"></a> **F02** — `VALIDATED` — Set up isolated `trading_agents/v2/` and config/test directories, or reuse existing v2 structure.
  - **Owner / evidence:** Codex; `foundation-20261130`, [foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/FOUNDATION_VALIDATION.md): 28 offline V2 tests and 21 migration tests pass; lint/format pass.
  - **Next:** Preserve contracts and invariants through fixture, accounting and learning integration.

- [x] <a id="f03"></a> **F03** — `VALIDATED` — Implement immutable market/forecast/outcome/order/portfolio contracts, UTC event/availability/received times, stable IDs, units and versioned instrument metadata.
  - **Owner / evidence:** Codex; `foundation-20261130`, [foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/FOUNDATION_VALIDATION.md): 28 offline V2 tests and 21 migration tests pass; lint/format pass.
  - **Next:** Preserve contracts and invariants through fixture, accounting and learning integration.

- [x] <a id="f04"></a> **F04** — `VALIDATED` — Create replay/shadow environment guard: no signed requests or secrets, explicit disabled-by-default test mode.
  - **Owner / evidence:** Codex; `foundation-20261130`, [foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/FOUNDATION_VALIDATION.md): 28 offline V2 tests and 21 migration tests pass; lint/format pass.
  - **Next:** Preserve contracts and invariants through fixture, accounting and learning integration.

- [x] <a id="f05"></a> **F05** — `VALIDATED` — Define `mark_return_4h` as primary initial common return target (simple mark-to-mark return), `mark_return_1h` and direction as secondary targets; freeze timestamps, horizons, outcome maturity and label overlap policy.
  - **Owner / evidence:** Codex; `foundation-20261130`, [foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/FOUNDATION_VALIDATION.md): 28 offline V2 tests and 21 migration tests pass; lint/format pass.
  - **Next:** Preserve contracts and invariants through fixture, accounting and learning integration.

- [x] <a id="f06"></a> **F06** — `VALIDATED` — Define manifests, experiment configuration schema, deterministic event ordering, chronological splits, artifact format and ADRs for accounting and causality.
  - **Owner / evidence:** Codex; `foundation-20261130`, [foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/FOUNDATION_VALIDATION.md): 28 offline V2 tests and 21 migration tests pass; lint/format pass.
  - **Next:** Preserve contracts and invariants through fixture, accounting and learning integration.

- [ ] <a id="f07"></a> **F07** — `IN_PROGRESS` — Review pilot PRs against their actual bases and preserve frozen evidence through integration.
  - **Owner / run:** Codex / `m0-audit-20261130`; [PR #6](https://github.com/HowardLiYH/PopAgent/pull/6).
  - **Evidence / decision:** [PR review](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/artifacts/v2/m0-audit-20261130/baseline/pr_review.json), [source audit](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/AUDIT.md): current base/head/test review done; both merge simulations clean. PRs #5–#7 later merged into development bases; the open #4 head lacks V2. See the [updated integration snapshot](REVIEW_FOLLOWUP_20261130.md#integration-snapshot).
  - **Next:** Review the actual merged trees and prepare propagation from the V2-bearing HL branch through the remaining main boundary. No new merge or live worktree change is performed by this status update.

- [x] <a id="f08"></a> **F08** — `VALIDATED` — Map every pilot module/artifact family to a destination contract and verify runtime separation.
  - **Owner / evidence:** Codex; `foundation-20261130`, [foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/FOUNDATION_VALIDATION.md): 28 offline V2 tests and 21 migration tests pass; lint/format pass.
  - **Next:** Preserve contracts and invariants through fixture, accounting and learning integration.

- [x] <a id="f09"></a> **F09** — `VALIDATED` — Establish separate engineering, exploratory, confirmatory, frozen-forward and prospective-shadow identities/configuration reservations.
  - **Owner / run:** Codex / `m0-audit-20261130`; [PR #6](https://github.com/HowardLiYH/PopAgent/pull/6).
  - **Evidence / decision:** [Identity decisions](EXPERIMENT_IDENTITIES.md), [disabled registry](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/configs/v2/experiments/run_registry.json), [uniqueness/frozen-hash checks](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/artifacts/v2/m0-audit-20261130/isolation/migration.json). Existing protocols and journals unchanged.
  - **Next:** Implement executable config schemas under F06; reserve untouched confirmation and freeze P90 separately. Reservations are not activated protocols.

- [x] <a id="d00"></a> **D00** — `VALIDATED` — Audit read-only BTC data samples, fee/funding conventions, historical mark/oracle and metadata availability.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [data feasibility](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/DATA_FEASIBILITY.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="d01"></a> **D01** — `VALIDATED` — Start feasibility work in §12.8; separate raw data from modeled inputs.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [data feasibility](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/DATA_FEASIBILITY.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

<a id="m1"></a>

## M1 — Tiny BTC replay

**Dependency:** M0 contracts/guards and a verified fixture; G1 before financial experiments. **Owner:** Unassigned until execution is assigned.

- [x] <a id="f10"></a> **F10** — `VALIDATED` — Load fixture and historical BTC observations with immutable manifest, UTC ordering, metadata and source availability; reject duplicates, invalid values and stale data per policy.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="f11"></a> **F11** — `VALIDATED` — Implement deterministic event merge, decision clock and label queue; ensure completed bar observations cannot trade at the same bar's open.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="f12"></a> **F12** — `VALIDATED` — Implement signed base quantity and quantity-based position ledger: long/short, entry basis, realized/unrealized PnL, collateral, fees, funding, external flows, partial close, reversal and marked equity.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="f13"></a> **F13** — `VALIDATED` — Implement next-observation conservative fill model, explicit latency/slippage/fee assumptions and no-fill/partial-fill behavior appropriate to data fidelity.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="f14"></a> **F14** — `VALIDATED` — Implement minimal signed target policy (flat/long/short and capped exposure), target-to-delta conversion, rounding, risk checks, basic margin bounds and safe failure behavior.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="f15"></a> **F15** — `VALIDATED` — Implement simulated OMS/reconciliation and idempotent fills/funding.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="f16"></a> **F16** — `VALIDATED` — Add independent hand-calculated golden cases for long, short, funding sign, fee sign, partial close, reversal, duplicate/restart, margin reserve, external cash flow, no trade and fixed-quantity leverage invariance.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="f17"></a> **F17** — `VALIDATED` — Add future-mutation leakage test, label maturity test, same-bar test, duplicate events, timestamp tie-break tests and replay/shadow no-signing test.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [x] <a id="f18"></a> **F18** — `VALIDATED` — Run tiny BTC historical replay for no trade and one precommitted price-only policy.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [M1 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M1_SIMULATOR_VALIDATION.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

<a id="m2"></a>

## M2 — Miniature PopAgent

**Dependency:** G1 and eligible common-target data; compatible registry before aggregation. **Owner:** Unassigned until execution is assigned.

- [x] <a id="f20"></a> **F20** — `VALIDATED` — Build past-only lagged returns, trend, volatility, volume, funding, OI, basis and mark/oracle features where available.
  - **Owner / evidence:** Codex; `v2-cached-marks-exploratory-001` r4; [M2 forecast report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), BTC/ETH/SOL matched mark targets, four frozen experts, delayed updates, paired blocks and 64 tests.
  - **Decision / next:** Forecasting scope complete; no robust equal-weight advantage or untouched confirmation. Integrated G2 engineering now passes with explicit fidelity limits.

- [x] <a id="f21"></a> **F21** — `VALIDATED` — Implement regularized single-model baseline using the combined feature set.
  - **Owner / evidence:** Codex; `v2-cached-marks-exploratory-001` r4; [M2 forecast report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), BTC/ETH/SOL matched mark targets, four frozen experts, delayed updates, paired blocks and 64 tests.
  - **Decision / next:** Forecasting scope complete; no robust equal-weight advantage or untouched confirmation. Integrated G2 engineering now passes with explicit fidelity limits.

- [x] <a id="f22"></a> **F22** — `VALIDATED` — Define training/validation/test windows before evaluating; purge overlapping outcome labels, account for serial dependence and reserve an untouched final window.
  - **Owner / evidence:** Codex; [M2 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), cached forecast r4 and integrated BTC r3; 12 reproducible cost/latency controls and 64 offline tests.
  - **Decision / next:** G2 engineering scope passes; final unseen window reserved/disabled, not evaluated. No alpha or hierarchy promotion. Continue M4 and joint portfolio/systems gates.

- [x] <a id="f23"></a> **F23** — `VALIDATED` — Run full-information prequential forecasting: all eligible experts emit forecasts; all mature outcomes score once.
  - **Owner / evidence:** Codex; `v2-cached-marks-exploratory-001` r4; [M2 forecast report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), BTC/ETH/SOL matched mark targets, four frozen experts, delayed updates, paired blocks and 64 tests.
  - **Decision / next:** Forecasting scope complete; no robust equal-weight advantage or untouched confirmation. Integrated G2 engineering now passes with explicit fidelity limits.

- [x] <a id="l20"></a> **L20** — `VALIDATED` — Implement equal-weight, training-selected best fixed expert, exponential weighting/Hedge and fixed-share baseline; add rolling/discounted weights.
  - **Owner / evidence:** Codex; [M3 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M3_SYNTHETIC_REPORT.md), 96 control + 144 sweep cases, frozen protocols/seeds, paired intervals and 53 offline tests.
  - **Decision / next:** Synthetic mechanism controls only; no market-alpha or hierarchy promotion. Continue separately registered real-data and structural comparisons.

- [x] <a id="f24"></a> **F24** — `VALIDATED` — Add simple shared single-asset mean-variance/turnover-cost optimizer or fixed signed sizing rule, with identical risk/execution for all comparisons.
  - **Owner / evidence:** Codex; [M2 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), cached forecast r4 and integrated BTC r3; 12 reproducible cost/latency controls and 64 offline tests.
  - **Decision / next:** G2 engineering scope passes; final unseen window reserved/disabled, not evaluated. No alpha or hierarchy promotion. Continue M4 and joint portfolio/systems gates.

- [x] <a id="f25"></a> **F25** — `VALIDATED` — Add predictive mean losses (MSE/MAE), directional and distribution scores if applicable, and net equity metrics from a regular marked series.
  - **Owner / evidence:** Codex; [M2 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), cached forecast r4 and integrated BTC r3; 12 reproducible cost/latency controls and 64 offline tests.
  - **Decision / next:** G2 engineering scope passes; final unseen window reserved/disabled, not evaluated. No alpha or hierarchy promotion. Continue M4 and joint portfolio/systems gates.

- [x] <a id="d20"></a> **D20** — `VALIDATED` — Run A0 (price) vs A1 (price + perpetual context) using the same model class, data window and feature mask policy; add A2 only with eligible microstructure data.
  - **Owner / evidence:** Codex; `v2-cached-marks-exploratory-001` r4; [M2 forecast report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), BTC/ETH/SOL matched mark targets, four frozen experts, delayed updates, paired blocks and 64 tests.
  - **Decision / next:** Forecasting scope complete; no robust equal-weight advantage or untouched confirmation. Integrated G2 engineering now passes with explicit fidelity limits.

- [x] <a id="f26"></a> **F26** — `VALIDATED` — Generate paired comparison report, sensitivity to execution costs/latency, complete registry and run manifests.
  - **Owner / evidence:** Codex; [M2 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), cached forecast r4 and integrated BTC r3; 12 reproducible cost/latency controls and 64 offline tests.
  - **Decision / next:** G2 engineering scope passes; final unseen window reserved/disabled, not evaluated. No alpha or hierarchy promotion. Continue M4 and joint portfolio/systems gates.

- [x] <a id="f27"></a> **F27** — `VALIDATED` — Assemble miniature PopAgent using the same final architectural boundaries (§3.2): validated input snapshot → four compatible forecasts across two domains → within/global aggregation → centralized optimizer → deterministic risk → simulated OMS/fills → reconciled ledger → mature feedback.
  - **Owner / evidence:** Codex; [M2 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), cached forecast r4 and integrated BTC r3; 12 reproducible cost/latency controls and 64 offline tests.
  - **Decision / next:** G2 engineering scope passes; final unseen window reserved/disabled, not evaluated. No alpha or hierarchy promotion. Continue M4 and joint portfolio/systems gates.

- [x] <a id="f28"></a> **F28** — `VALIDATED` — Verify optional domain/expert failure, late output, all-experts-unavailable and fallback tests.
  - **Owner / evidence:** Codex; [M2 validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M2_BASELINE_REPORT.md), cached forecast r4 and integrated BTC r3; 12 reproducible cost/latency controls and 64 offline tests.
  - **Decision / next:** G2 engineering scope passes; final unseen window reserved/disabled, not evaluated. No alpha or hierarchy promotion. Continue M4 and joint portfolio/systems gates.

<a id="m3"></a>

## M3 — Synthetic mechanism benchmark

**Dependency:** M0 contracts; does not wait for M1 or market data. **Owner:** Unassigned until execution is assigned.

- [x] <a id="l30"></a> **L30** — `VALIDATED` — Define synthetic task generator: latent regimes A/B/A, recurring but noisy observable context, specialist competence by regime, shared noise, redundant specialists, gradual and abrupt shifts, rare regimes, novel unseen regime and missing experts.
  - **Owner / evidence:** Codex; [M3 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M3_SYNTHETIC_REPORT.md), 96 control + 144 sweep cases, frozen protocols/seeds, paired intervals and 53 offline tests.
  - **Decision / next:** Synthetic mechanism controls only; no market-alpha or hierarchy promotion. Continue separately registered real-data and structural comparisons.

- [x] <a id="l31"></a> **L31** — `VALIDATED` — Use a simple shared target (e.g.
  - **Owner / evidence:** Codex; [M3 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M3_SYNTHETIC_REPORT.md), 96 control + 144 sweep cases, frozen protocols/seeds, paired intervals and 53 offline tests.
  - **Decision / next:** Synthetic mechanism controls only; no market-alpha or hierarchy promotion. Continue separately registered real-data and structural comparisons.

- [x] <a id="l32"></a> **L32** — `VALIDATED` — Implement an independent benchmark runner using the same expert/aggregator/outcome contracts as real BTC.
  - **Owner / evidence:** Codex; [M3 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M3_SYNTHETIC_REPORT.md), 96 control + 144 sweep cases, frozen protocols/seeds, paired intervals and 53 offline tests.
  - **Decision / next:** Synthetic mechanism controls only; no market-alpha or hierarchy promotion. Continue separately registered real-data and structural comparisons.

- [x] <a id="l33"></a> **L33** — `VALIDATED` — Evaluate equal weights, best fixed expert, Hedge, fixed-share, rolling/discounted weights and flat contextual gate.
  - **Owner / evidence:** Codex; [M3 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M3_SYNTHETIC_REPORT.md), 96 control + 144 sweep cases, frozen protocols/seeds, paired intervals and 53 offline tests.
  - **Decision / next:** Synthetic mechanism controls only; no market-alpha or hierarchy promotion. Continue separately registered real-data and structural comparisons.

- [x] <a id="l34"></a> **L34** — `VALIDATED` — Define primary synthetic outcome (e.g.
  - **Owner / evidence:** Codex; [M3 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M3_SYNTHETIC_REPORT.md), 96 control + 144 sweep cases, frozen protocols/seeds, paired intervals and 53 offline tests.
  - **Decision / next:** Synthetic mechanism controls only; no market-alpha or hierarchy promotion. Continue separately registered real-data and structural comparisons.

- [x] <a id="l35"></a> **L35** — `VALIDATED` — Build invariance tests (normalized weights, no future labels, missing masks, deterministic seeds, extreme losses, no-context cases); publish generator code and all seeds/configurations.
  - **Owner / evidence:** Codex; [M3 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M3_SYNTHETIC_REPORT.md), 96 control + 144 sweep cases, frozen protocols/seeds, paired intervals and 53 offline tests.
  - **Decision / next:** Synthetic mechanism controls only; no market-alpha or hierarchy promotion. Continue separately registered real-data and structural comparisons.

<a id="m4"></a>

## M4 — Flat versus hierarchical adaptation

**Dependency:** M2 expert sandbox and M3 controls; no M6/M7 prerequisite for BTC forecast tests. **Owner:** Codex; draft PR #7.

- [x] <a id="l40"></a> **L40** — `VALIDATED` — Freeze common expert registry, domain membership and target(s).
  - **Evidence / decision:** [M4 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M4_HIERARCHY_ABLATION.md), Stage 7 / PR #7; 96 synthetic cases, 12,039 matched market origins, 15 repeated financial controls, 69 tests and manifest-verified logs. Frozen hierarchy not supported; no promotion.
  - **Next:** Retain simple controls; continue M5/M7 and separately freeze any longer utility study.

- [x] <a id="l41"></a> **L41** — `VALIDATED` — Implement strong flat contextual gate with regularization, using causal volatility/trend/funding/liquidity state as available.
  - **Evidence / decision:** [M4 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M4_HIERARCHY_ABLATION.md), Stage 7 / PR #7; 96 synthetic cases, 12,039 matched market origins, 15 repeated financial controls, 69 tests and manifest-verified logs. Frozen hierarchy not supported; no promotion.
  - **Next:** Retain simple controls; continue M5/M7 and separately freeze any longer utility study.

- [x] <a id="l42"></a> **L42** — `VALIDATED` — Implement within-domain and between-domain gates following §7.3.
  - **Evidence / decision:** [M4 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M4_HIERARCHY_ABLATION.md), Stage 7 / PR #7; 96 synthetic cases, 12,039 matched market origins, 15 repeated financial controls, 69 tests and manifest-verified logs. Frozen hierarchy not supported; no promotion.
  - **Next:** Retain simple controls; continue M5/M7 and separately freeze any longer utility study.

- [x] <a id="l43"></a> **L43** — `VALIDATED` — Implement flattened equivalent using the same effective weights as a correctness check.
  - **Evidence / decision:** [M4 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M4_HIERARCHY_ABLATION.md), Stage 7 / PR #7; 96 synthetic cases, 12,039 matched market origins, 15 repeated financial controls, 69 tests and manifest-verified logs. Frozen hierarchy not supported; no promotion.
  - **Next:** Retain simple controls; continue M5/M7 and separately freeze any longer utility study.

- [x] <a id="l44"></a> **L44** — `VALIDATED` — Run synthetic experiments first: shifts, recurrence, noisy/irrelevant context, stationary, redundant experts.
  - **Evidence / decision:** [M4 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M4_HIERARCHY_ABLATION.md), Stage 7 / PR #7; 96 synthetic cases, 12,039 matched market origins, 15 repeated financial controls, 69 tests and manifest-verified logs. Frozen hierarchy not supported; no promotion.
  - **Next:** Retain simple controls; continue M5/M7 and separately freeze any longer utility study.

- [x] <a id="l45"></a> **L45** — `VALIDATED` — Run real-data chronological prequential comparisons on BTC across multiple windows.
  - **Evidence / decision:** [M4 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M4_HIERARCHY_ABLATION.md), Stage 7 / PR #7; 96 synthetic cases, 12,039 matched market origins, 15 repeated financial controls, 69 tests and manifest-verified logs. Frozen hierarchy not supported; no promotion.
  - **Next:** Retain simple controls; continue M5/M7 and separately freeze any longer utility study.

- [ ] <a id="l46"></a> **L46** — `IN_PROGRESS` — Evaluate forecast loss as primary endpoint for RQ4 and net risk-matched utility as secondary.
  - **Evidence / decision:** [M4 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M4_HIERARCHY_ABLATION.md), Stage 7 / PR #7; 96 synthetic cases, 12,039 matched market origins, 15 repeated financial controls, 69 tests and manifest-verified logs. Frozen hierarchy not supported; no promotion. One-week utility evidence is engineering-only; longer eligible utility comparison remains open.
  - **Next:** Retain simple controls; continue M5/M7 and separately freeze any longer utility study.

- [x] <a id="l47"></a> **L47** — `VALIDATED` — Freeze report, record all trials and classify the structural mechanism `supported`, `inconclusive`, or `not supported`.
  - **Evidence / decision:** [M4 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M4_HIERARCHY_ABLATION.md), Stage 7 / PR #7; 96 synthetic cases, 12,039 matched market origins, 15 repeated financial controls, 69 tests and manifest-verified logs. Frozen hierarchy not supported; no promotion.
  - **Next:** Retain simple controls; continue M5/M7 and separately freeze any longer utility study.

<a id="m5"></a>

## M5 — Continual specialization

**Dependency:** M4 strongest validated aggregator, which may be flat; synthetic recurrence can proceed independently. **Owner:** Codex; draft PR #7.

- [x] <a id="l50"></a> **L50** — `VALIDATED` — Establish the strongest M4 aggregator as the common base; run the same experiments even if that base is flat.
  - **Evidence / decision:** [M5 completed synthetic report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md), Stage 13 / PR #7; 192 predeclared cases, paired uncertainty, 16 deterministic repeats and complete log audit. No component meets all promotion criteria; negative findings retained.
  - **Next:** Retain simple controls; real-market confirmation requires a separately justified untouched recurrence sample.

- [x] <a id="l51"></a> **L51** — `VALIDATED` — Implement contextual competence memory with shrinkage, past-only context representation, cold-start/fallback and versioned evidence.
  - **Evidence / decision:** [M5 completed synthetic report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md), Stage 13 / PR #7; 192 predeclared cases, paired uncertainty, 16 deterministic repeats and complete log audit. No component meets all promotion criteria; negative findings retained.
  - **Next:** Retain simple controls; real-market confirmation requires a separately justified untouched recurrence sample.

- [x] <a id="l52"></a> **L52** — `VALIDATED` — Implement reversible dormancy/archive preserving checkpoints and historical evidence.
  - **Evidence / decision:** [M5 completed synthetic report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md), Stage 13 / PR #7; 192 predeclared cases, paired uncertainty, 16 deterministic repeats and complete log audit. No component meets all promotion criteria; negative findings retained.
  - **Next:** Retain simple controls; real-market confirmation requires a separately justified untouched recurrence sample.

- [x] <a id="l53"></a> **L53** — `VALIDATED` — Add a separate model-update experiment with common refit/online update schedules, frozen experts, ordinary rolling refits and optional replay/regularization/checkpoint restoration.
  - **Evidence / decision:** [M5 completed synthetic report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md), Stage 13 / PR #7; 192 predeclared cases, paired uncertainty, 16 deterministic repeats and complete log audit. No component meets all promotion criteria; negative findings retained.
  - **Next:** Retain simple controls; real-market confirmation requires a separately justified untouched recurrence sample.

- [x] <a id="l54"></a> **L54** — `VALIDATED` — Define no-transfer, unconditional transfer and hierarchical partial pooling controls.
  - **Evidence / decision:** [M5 completed synthetic report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md), Stage 13 / PR #7; 192 predeclared cases, paired uncertainty, 16 deterministic repeats and complete log audit. No component meets all promotion criteria; negative findings retained.
  - **Next:** Retain simple controls; real-market confirmation requires a separately justified untouched recurrence sample.

- [x] <a id="l55"></a> **L55** — `VALIDATED` — Compare memory alone, archive alone, transfer alone and justified combinations with component-matched baselines.
  - **Evidence / decision:** [M5 completed synthetic report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md), Stage 13 / PR #7; 192 predeclared cases, paired uncertainty, 16 deterministic repeats and complete log audit. No component meets all promotion criteria; negative findings retained.
  - **Next:** Retain simple controls; real-market confirmation requires a separately justified untouched recurrence sample.

- [ ] <a id="l56"></a> **L56** — `IN_PROGRESS` — Run primary synthetic recurrence tests, then frozen BTC walk-forward confirmation where enough independent recurring episodes exist.
  - **Evidence / decision:** [M5 report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md): primary synthetic studies complete, real BTC recurrence confirmation unavailable. Examined historical windows are not untouched evidence.
  - **Next:** Freeze a separate eligible confirmation protocol/sample; do not infer market recurrence from synthetic gains.

- [ ] <a id="l57"></a> **L57** — `DEFERRED` — Add optional bounded candidate admission/retirement experiment only after a fixed registry comparison.
  - **Evidence / decision:** Optional dynamic candidates deferred after fixed-library comparisons; no M5 component is promoted.
  - **Next:** Revisit only under a separate bounded protocol with evidence justifying added complexity.

- [x] <a id="l58"></a> **L58** — `VALIDATED` — Literature/novelty checkpoint: map the final mechanism to fixed-share/expert tracking, contextual mixtures, continual learning, replay, modular networks, quality diversity and transfer.
  - **Evidence / decision:** [M5 completed synthetic report](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M5_CONTINUAL_LEARNING_REPORT.md), Stage 13 / PR #7; 192 predeclared cases, paired uncertainty, 16 deterministic repeats and complete log audit. No component meets all promotion criteria; negative findings retained.
  - **Next:** Retain simple controls; real-market confirmation requires a separately justified untouched recurrence sample.

<a id="d0"></a>

## D0 — Independent data feasibility

**Dependency:** Read-only source audit; expanded collection/budget requires its own authorization. **Owner:** Unassigned until execution is assigned.

- [x] <a id="d02"></a> **D02** — `VALIDATED` — Audit available historical BTC L2/trades, contexts/funding, mark/oracle, position snapshots/realized liquidation labels.
  - **Owner / evidence:** Codex; `v2-tiny-btc-20261130` / r2; [data feasibility](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/DATA_FEASIBILITY.md); immutable cached fixture, 40 offline V2 tests, two identical replays.
  - **Decision / next:** Engineering scope only; missing historical marks/oracle and full venue fidelity disclosed. Continue eligible studies; Binance access is now explicitly authorized.

- [ ] <a id="d03"></a> **D03** — `IN_PROGRESS` — Begin permitted read-only prospective collection of aggregate position observations, L2, trades, contexts and funding; add monitoring and versioned manifests.
  - **Evidence / decision:** [coverage pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/9a9c41f922c88bb563a579f0f0092d2e03781be9/pilots/hyperliquid/results/status.json). Trades/contexts collection exists; L2/aggregate positions are not complete and no collection expansion is authorized here.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="d04"></a> **D04** — `TODO` — Request sample crypto option chain histories and cross-market sources with release-time metadata; inspect coverage, units and license.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d05"></a> **D05** — `IN_PROGRESS` — Maintain dataset-specific readiness matrix: raw rows, usable rows after warmup/masks, common window, mature labels, effective sample count, units, gaps, source version, observed/estimated timestamps, license and cost.
  - **Evidence / decision:** [initial data matrix](GATES.md#data-readiness). Initial readiness matrix recorded; usable rows, mature/effective counts, lineage/license and per-source manifests remain incomplete.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="d06"></a> **D06** — `IN_PROGRESS` — Measure bytes/day, peak event rate and host uptime on actual collector; plan capped retention, checksum-verified archival, recovery and capacity review (§17).
  - **Evidence / decision:** [dated reconciliation](status/2026-11-30.json). Current bytes and the 5 GB cap recorded; bytes/day, peak rate, uptime, verified archive and recovery plan remain.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="d07"></a> **D07** — `TODO` — Prepare bounded sampling plans for L2, aggregate liquidation positions and crypto options now, even before their predictors are implemented.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d08"></a> **D08** — `IN_PROGRESS` — Verify historical funding/oracle and matching gate for the original forward candidate.
  - **Evidence / decision:** [coverage pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/9a9c41f922c88bb563a579f0f0092d2e03781be9/pilots/hyperliquid/results/status.json). Frozen matching gate retained; usable flow and historical funding/oracle evidence remain inadequate.
  - **Next:** Complete the remaining acceptance work described above and in the master.

<a id="m6a"></a>

## M6a — Microstructure and liquidation intelligence

**Dependency:** Relevant GD dataset gates; G1 and fixed controls for financial comparisons. **Owner:** Unassigned until execution is assigned.

- [ ] <a id="d60"></a> **D60** — `IN_PROGRESS` — Extend A0/A1 to A2 with verified L2/trade features: spread, depth, imbalance, microprice, signed flow, OFI and impact.
  - **Evidence / decision:** [matched pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/5c6b2f523ac2c4ec654d629ee7193836a4bd68dc/pilots/free/results/STAGE2_RESULTS.md). Signed-flow pilot exists; full L2 spread/depth/OFI/impact coverage and V2 A2 remain.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="d61"></a> **D61** — `IN_PROGRESS` — Fit regularized return models and optional GBDT with common target/horizon; add shorter-horizon execution forecasts only when timestamps support them.
  - **Evidence / decision:** [matched pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/5c6b2f523ac2c4ec654d629ee7193836a4bd68dc/pilots/free/results/STAGE2_RESULTS.md). Regularized pilot return models exist; eligible V2 microstructure comparison remains.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="d62"></a> **D62** — `IN_PROGRESS` — If verified position snapshot coverage exists, build frozen aggregate liquidation zones, coverage/uncertainty and scenario-aware cross-margin estimates; no individual targeting.
  - **Evidence / decision:** [liquidation pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/5c6b2f523ac2c4ec654d629ee7193836a4bd68dc/pilots/free/results/STAGE3_LIQUIDATION.md). Aggregate-map prototype only; verified point-in-time coverage and cross-margin uncertainty remain.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="d63"></a> **D63** — `BLOCKED` — Build vulnerable-notional/depth pressure, mark-price zone-hit labels, conditional cascade labels where confirmed events exist, and severity/tail forecasts.
  - **Evidence / decision:** Verified time-available zones, mark paths and confirmed event labels are missing. Synthetic scenarios may proceed separately.
  - **Next:** Resolve the named prerequisite; record a separate synthetic or reduced-scope study if appropriate.

- [ ] <a id="d64"></a> **D64** — `BLOCKED` — Compare distance/volatility/OI controls vs map-enhanced logistic/survival/GBDT models on matched periods.
  - **Evidence / decision:** Matched point-in-time map/event dataset is missing; sparse prototypes do not validate predictions.
  - **Next:** Resolve the named prerequisite; record a separate synthetic or reduced-scope study if appropriate.

- [ ] <a id="d65"></a> **D65** — `BLOCKED` — Add liquidation risk scenarios to the common optimizer/risk engine as independent ablation; do not treat cluster hits as guaranteed direction.
  - **Evidence / decision:** Integrated risk/optimizer and eligible liquidation scenario evidence are missing.
  - **Next:** Resolve the named prerequisite; record a separate synthetic or reduced-scope study if appropriate.

- [ ] <a id="d66"></a> **D66** — `DEFERRED` — Defer marked Hawkes or endogenous liquidity/forced-flow dynamics until sufficiently granular confirmed event evidence exists.
  - **Evidence / decision:** Wait for granular confirmed events and simple point-process baselines.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

<a id="m6b"></a>

## M6b — Crypto options

**Dependency:** Options GD gate; liquidation required only for the liquidation interaction sub-study. **Owner:** Unassigned until execution is assigned.

- [ ] <a id="d67"></a> **D67** — `TODO` — Validate historical BTC/ETH option chains, expired contracts, strikes, expiry, quote units, multiplier, underlying, OI, Greeks, trade-side semantics and timestamps.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d68"></a> **D68** — `TODO` — Implement IV/skew/term structure, unsigned Greek exposures, scenario signed GEX/DEX and alternative dealer-inventory assumptions.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d69"></a> **D69** — `TODO` — Fit options-only incremental models against the same available price/perp/microstructure baseline; test directional, volatility, tail and risk metrics.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d70"></a> **D70** — `TODO` — If eligible liquidation data also exist, compare joint gamma × liquidity × liquidation interactions with additive controls.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

<a id="m6c"></a>

## M6c — Cross-market intelligence

**Dependency:** Source-specific GD gates, release-time semantics and common-window controls. **Owner:** Unassigned until execution is assigned.

- [ ] <a id="d71"></a> **D71** — `TODO` — Integrate direct crypto-linked data first: cross-venue perps/spot, CME BTC/ETH derivatives, crypto ETF flows and crypto-linked options, subject to coverage/licensing.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d72"></a> **D72** — `TODO` — Test lagged cross-market signals and regime conditioning against identical core feature/model controls; use common windows.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d73"></a> **D73** — `TODO` — Only after feasibility and a clear hypothesis, evaluate SPX/QQQ options, VIX, broad index/rates and selected crypto-linked equity features.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d74"></a> **D74** — `TODO` — Evaluate off-exchange prints and options-flow features with reporting delays, venue flags and uncertainty.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="d75"></a> **D75** — `TODO` — Compare marginal predictive/risk improvement, acquisition cost, maintenance burden, data availability and robustness.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

<a id="m7"></a>

## M7 — Joint multi-asset portfolio

**Dependency:** G1 plus stable M2 interfaces; begins independently of M4–M6. **Owner:** Codex; draft PR #7.

- [ ] <a id="p70"></a> **P70** — `IN_PROGRESS` — Generalize instrument keys, metadata, mark/oracle/funding streams, signed quantity and state accounting to ETH/SOL.
  - **Evidence / decision:** [Joint replay validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_PORTFOLIO_VALIDATION.md), Stage 9 / PR #7; 21 repeated trials and restored shared-account checkpoints, 81 tests, complete target/risk/cost logs and funding bridges. Conservative 1× cross scope; no efficacy or venue liquidation claim. Non-USDT conversion/dynamic universe remain unsupported.
  - **Next:** Preserve joint invariants; separately freeze longer risk-matched/generalization studies and complete eligible data/systems work.

- [x] <a id="p71"></a> **P71** — `VALIDATED` — Build joint return scenarios/shrinkage covariance with past-only estimation, PSD tests and missing asset handling.
  - **Evidence / decision:** [Joint foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_FOUNDATION_VALIDATION.md), Stage 8 / PR #7; 81 offline tests, exact shared-account golden case, concurrency, pending reserve, covariance and optimizer checks. Conservative USDT cross 1× scope; no venue liquidation or distributed-state claim.
  - **Next:** Full deterministic shared BTC/ETH/SOL replay, then separately frozen longer comparisons.

- [x] <a id="p72"></a> **P72** — `VALIDATED` — Implement signed portfolio optimization (§9) with costs, funding, gross/net/per-asset/turnover limits, conservative liquidity and margin envelope.
  - **Evidence / decision:** [Joint foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_FOUNDATION_VALIDATION.md), Stage 8 / PR #7; 81 offline tests, exact shared-account golden case, concurrency, pending reserve, covariance and optimizer checks. Conservative USDT cross 1× scope; no venue liquidation or distributed-state claim.
  - **Next:** Full deterministic shared BTC/ETH/SOL replay, then separately frozen longer comparisons.

- [x] <a id="p73"></a> **P73** — `VALIDATED` — Implement exact supported initial/maintenance margin, cross vs isolated scenarios, pending-order accounting, rounding and risk resizes/rejections.
  - **Evidence / decision:** [Joint replay validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_PORTFOLIO_VALIDATION.md), Stage 9 / PR #7; 21 repeated trials and restored shared-account checkpoints, 81 tests, complete target/risk/cost logs and funding bridges. Conservative 1× cross scope; no efficacy or venue liquidation claim.
  - **Next:** Preserve joint invariants; separately freeze longer risk-matched/generalization studies and complete eligible data/systems work.

- [x] <a id="p74"></a> **P74** — `VALIDATED` — Extend OMS/simulator with multi-asset partial fills, order expiration, reversals, stale feeds, unknown status and reconciliation; no blind retries.
  - **Evidence / decision:** [Joint replay validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_PORTFOLIO_VALIDATION.md), Stage 9 / PR #7; 21 repeated trials and restored shared-account checkpoints, 81 tests, complete target/risk/cost logs and funding bridges. Conservative 1× cross scope; no efficacy or venue liquidation claim.
  - **Next:** Preserve joint invariants; separately freeze longer risk-matched/generalization studies and complete eligible data/systems work.

- [ ] <a id="p75"></a> **P75** — `IN_PROGRESS` — Compare cash, specified passive long, static risk-scaled portfolio, single model, equal weight, fixed-share, strongest contextual gate and eligible PopAgent mechanisms with risk-matched and natural benchmarks.
  - **Evidence / decision:** [Joint replay validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_PORTFOLIO_VALIDATION.md), Stage 9 / PR #7; 21 repeated trials and restored shared-account checkpoints, 81 tests, complete target/risk/cost logs and funding bridges. Conservative 1× cross scope; no efficacy or venue liquidation claim. Longer risk-matched acceptance remains open.
  - **Next:** Preserve joint invariants; separately freeze longer risk-matched/generalization studies and complete eligible data/systems work.

- [ ] <a id="p76"></a> **P76** — `TODO` — Evaluate transfer/generalization across assets with held-out asset/time tests; do not assume correlated assets supply independent observations.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [x] <a id="p77"></a> **P77** — `VALIDATED` — Demonstrate BTC, ETH and SOL targets decided against one reconciled equity/margin state and one global risk budget.
  - **Evidence / decision:** [Joint replay validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_PORTFOLIO_VALIDATION.md), Stage 9 / PR #7; 21 repeated trials and restored shared-account checkpoints, 81 tests, complete target/risk/cost logs and funding bridges. Conservative 1× cross scope; no efficacy or venue liquidation claim.
  - **Next:** Preserve joint invariants; separately freeze longer risk-matched/generalization studies and complete eligible data/systems work.

<a id="gx"></a>

## GX — Optional population, allocation and LLM studies

**Dependency:** Fixed-library controls and independent protocols; L63 is a separate optional LLM study. **Owner:** Unassigned until execution is assigned.

- [ ] <a id="l59"></a> **L59** — `DEFERRED` — Register R9 fixed-vs-evolving population study with bounded candidate search, admission/retirement rules, immutable versions, independent future acceptance, archive and complexity costs.
  - **Evidence / decision:** Optional GX study after fixed-library controls; not a core integration prerequisite.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

- [ ] <a id="l60"></a> **L60** — `DEFERRED` — Build R10 scheduler interface and cost/gain logger, using measured local costs and synthetic heterogeneous opportunity budgets; implement conventional controls before any GAUSE-derived policy.
  - **Evidence / decision:** Optional GX study after fixed-library controls; not a core integration prerequisite.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

- [ ] <a id="l61"></a> **L61** — `DEFERRED` — Compare learning allocation policies on paired synthetic episodes, then independently on real-data tasks with fixed budgets and enough mature feedback.
  - **Evidence / decision:** Optional GX study after fixed-library controls; not a core integration prerequisite.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

- [ ] <a id="l62"></a> **L62** — `DEFERRED` — If R9/R10 earn promotion, integrate the scheduler and versioned admission/rollback as optional features.
  - **Evidence / decision:** Optional GX study after fixed-library controls; not a core integration prerequisite.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

- [ ] <a id="l63"></a> **L63** — `DEFERRED` — If studying LLM features, register a separate optional comparison: numeric-only vs identical numeric model plus timestamped LLM extraction; record model/version, prompt hash, inference time/cost, source publication/availability and structured output schema.
  - **Evidence / decision:** Optional separate LLM feature experiment; no LLM/API budget enabled.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

<a id="m8"></a>

## M8 — Integrated research system

**Dependency:** Applicable hard gates, G7, accepted GS workload, R11 and explicit GX decision. **Owner:** Unassigned until execution is assigned.

- [ ] <a id="p80"></a> **P80** — `TODO` — Assemble a capability registry showing for each domain `candidate`, `validated`, `deferred`, `rejected`, or `enabled_for_research`, with target contracts, coverage, model version, computational cost and supporting run IDs.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p81"></a> **P81** — `TODO` — Integrate eligible statistical price, funding/positioning, microstructure, liquidation, options/hedging and cross-market domains.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p82"></a> **P82** — `TODO` — Upgrade to calibrated predictive distributions and tail estimates where validation supports them.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p83"></a> **P83** — `TODO` — Enable best supported contextual/hierarchical learning, regime memory, archive and gated transfer independently.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p84"></a> **P84** — `TODO` — Integrate centralized portfolio optimizer, risk engine and simulated OMS.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p85"></a> **P85** — `TODO` — Test component additions and leave-one-domain-out/leave-one-mechanism-out ablations.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p86"></a> **P86** — `TODO` — Stress robustness under gaps, delayed US feeds, high volatility, low liquidity, fee/funding changes, corrupted features, model drift, rare regimes, solver failure and missing experts.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p87"></a> **P87** — `TODO` — Freeze final candidate, configs, data versions, registry, model/search budget and acceptance rules before untouched historical test.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p88"></a> **P88** — `DEFERRED` — Add optional research extensions only as new experiments: state-space inference, Hawkes, DeepLOB, dynamic expert admission, stochastic control/MPC, GAUSE-style retraining allocation or NicheMem-style retrieval.
  - **Evidence / decision:** Optional extensions require an observed failure mode and independent registered experiment.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

- [ ] <a id="p89"></a> **P89** — `TODO` — Add dashboards/reporting from the evidence ledger: data coverage, aggregate fragility, forecast uncertainty, expert competence/weights, portfolio exposure, risk decisions, costs, margin and reconciliation.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

<a id="m9"></a>

## M9 — Prospective shadow and release

**Dependency:** Frozen validated candidate and separate prospective protocol; P95 optional. **Owner:** Unassigned until execution is assigned.

- [ ] <a id="p90"></a> **P90** — `IN_PROGRESS` — Freeze prospective protocol before collection: primary endpoints, comparison policies, required event/period counts, coverage, costs, uncertainty, drift rules, safe failures, stopping/extension rule and no tuning on evaluation outcomes.
  - **Evidence / decision:** [protocol pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/9a9c41f922c88bb563a579f0f0092d2e03781be9/pilots/hyperliquid/protocol.json). Earlier frozen pilot protocols exist; M9 protocol must be registered separately for its final candidate.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="p91"></a> **P91** — `IN_PROGRESS` — Run read-only shadow with actual arrival times, immutable forecast/decision IDs before outcomes, conservative simulated fills, all errors and abstentions.
  - **Evidence / decision:** [binance pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/5c6b2f523ac2c4ec654d629ee7193836a4bd68dc/pilots/free/forward/results/SETUP_REPORT.md). Earlier runner and HL collector exist; no integrated V2 shadow forecast/trade loop or prospective result yet.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="p92"></a> **P92** — `IN_PROGRESS` — Validate streaming/restart/fault behavior, timestamp lag, stale feeds, duplicate/out-of-order messages, risk halts and equity reconciliation.
  - **Evidence / decision:** [hyperliquid pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/9a9c41f922c88bb563a579f0f0092d2e03781be9/pilots/hyperliquid/results/SETUP_REPORT.md). Pilot restart/integrity checks exist; integrated streaming fault/risk/reconciliation suite remains.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="p93"></a> **P93** — `BLOCKED` — Analyze prospective results under frozen rules with paired comparisons and cost/risk uncertainty.
  - **Evidence / decision:** No completed V2 prospective evaluation or mature shadow outcomes.
  - **Next:** Resolve the named prerequisite; record a separate synthetic or reduced-scope study if appropriate.

- [ ] <a id="p94"></a> **P94** — `TODO` — Prepare research paper: describe task, theory assumptions, mechanism, literature positioning, synthetic and market results, data provenance, ablations, constraints, limitations, artifacts and negative findings.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="p95"></a> **P95** — `DEFERRED` — Optional, only after independent current eligibility/venue terms/compliance and risk review: implement restricted authorized test adapter, isolated credentials and test reconciliation/guard suite.
  - **Evidence / decision:** Optional signed test adapter; no order authorization supplied.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

<a id="gs"></a>

## GS — Systems and scale

**Dependency:** Start measurement at M0; advance C tiers only with their correctness and workload gates. **Owner:** Unassigned until execution is assigned.

- [ ] <a id="s00"></a> **S00** — `IN_PROGRESS` — Record actual machine specs, existing collector limits/health, observed event rates, storage growth and data license; keep documented operational constraints intact.
  - **Evidence / decision:** [dated reconciliation](status/2026-11-30.json). Collector health/size/cap recorded; host specs, sustained rates/growth and source license audit remain.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="s01"></a> **S01** — `TODO` — Establish manifest-based capacity benchmark config, serial reference runner, instrumentation and per-clock deadlines, resource budgets and measured baselines for C0.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="s02"></a> **S02** — `TODO` — Establish raw/normalized/derived retention plan, verified archival/backup and restore drill; no unapproved retention, purchases or collector changes.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="s03"></a> **S03** — `IN_PROGRESS` — Add bounded queues, deterministic ordering, idempotent consumer checkpoints and safe backpressure; test duplicate and interrupted writes.
  - **Evidence / decision:** [hyperliquid pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/9a9c41f922c88bb563a579f0f0092d2e03781be9/pilots/hyperliquid/results/SETUP_REPORT.md). SQLite deduplication exists; bounded queues, consumer checkpoints and backpressure fault tests remain.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [x] <a id="s04"></a> **S04** — `VALIDATED` — Establish authoritative portfolio state/version, pending-order reserve, atomic risk/OMS transitions and concurrent intent tests; tie to P77 and G7.
  - **Evidence / decision:** [Joint foundation validation](https://github.com/HowardLiYH/PopAgent/blob/aa535d99c2c3cd9c6ac4a10e258123b4f1193e4a/docs/v2/M7_FOUNDATION_VALIDATION.md), Stage 8 / PR #7; 81 offline tests, exact shared-account golden case, concurrency, pending reserve, covariance and optimizer checks. Conservative USDT cross 1× scope; no venue liquidation or distributed-state claim.
  - **Next:** Full deterministic shared BTC/ETH/SOL replay, then separately frozen longer comparisons.

- [ ] <a id="s05"></a> **S05** — `IN_PROGRESS` — Add structured metrics and failure logs for ingestion lag, backlog, gaps, memory/CPU, inference/training, risk rejection, fill discrepancy, model version and recovery; define incident ownership.
  - **Evidence / decision:** [coverage pilot evidence](https://github.com/HowardLiYH/PopAgent/blob/9a9c41f922c88bb563a579f0f0092d2e03781be9/pilots/hyperliquid/results/status.json). Pilot health/audit files exist; complete resource/latency/failure metrics and incident ownership remain.
  - **Next:** Complete the remaining acceptance work described above and in the master.

- [ ] <a id="s10"></a> **S10** — `TODO` — Run miniature C1 benchmark with eligible four-expert workload and then joint three-asset portfolio once G7 passes.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="s11"></a> **S11** — `TODO` — Introduce bounded local process workers only if profiling justifies; separate training and inference budgets, cache features by snapshot ID and pin model versions.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="s12"></a> **S12** — `TODO` — Benchmark C2 with realistic replay/synthetic stress, 1× and 2× peak rate, declared latency/RAM/disk constraints and fault matrix.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="s13"></a> **S13** — `TODO` — Implement versioned deployment/config migration and rollback, supervised process restart, durable backup and restore procedures.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="s14"></a> **S14** — `TODO` — Test C3 sustained/soak profile with multi-source data and failure scenarios; measure daily growth, deadline misses, backlog drain and recovery.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="s15"></a> **S15** — `DEFERRED` — Optional C4 large-scale stress capacity, using synthetic/replay workloads before actual coverage.
  - **Evidence / decision:** Optional C4 stress capability; lower-tier measurements and justification first.
  - **Next:** Revisit only under the stated prerequisites and authorized scope.

- [ ] <a id="s16"></a> **S16** — `TODO` — Evaluate simulation trading capacity vs notional, conservative participation, depth, slippage, liquidity stress and turnover.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

- [ ] <a id="s17"></a> **S17** — `TODO` — Publish scaling report per level: hardware, trace/seed/hash, rates, active instances and forecasts per clock, latency percentiles, CPU/RAM/storage, costs, missingness, fault outcomes, RPO/RTO, decisions and unresolved bottlenecks.
  - **Evidence / decision:** No verified V2 implementation or acceptance artifact yet.
  - **Next:** Implement and validate after the group dependencies; use the full canonical acceptance criteria.

