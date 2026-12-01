# November 30 progress review: evidence check and execution priorities

**Current ordering:** [reconciled scope decision](SCOPE_DECISION_20261201.md) and [bounded package](WORK_PACKAGE_20261201.md) supersede earlier next-work suggestions. [Evidence index](EVIDENCE.md). Historical results and gate decisions below are preserved.

The supplied review's central conclusion is supported: engineering progress exceeds the evidence for algorithmic or financial superiority. Its numerical M2/M4/M5 summaries agree with the published reports. The qualitative scores are the reviewer's judgments, not measured readiness probabilities. The master roadmap and old promotion decisions remain unchanged.

The slow hierarchy stays a rejected candidate. The faster ablations diagnose a possible schedule bottleneck within those controlled settings; they do not prove a generally superior hierarchy. Competence memory warrants a bounded profiling study: its 2.013× fixed-share CPU ratio is close to one ceiling, but 2.516× discounted CPU also fails. A fresh evaluation must retain end-to-end cost, report timing variability, preserve prediction/learning semantics and address noisy, irrelevant and changing contexts. Separating logging overhead cannot erase the original result. Real-data frozen-expert studies do not establish continual parameter adaptation.

The three-asset grid is an auditable reference, explicitly unsuitable for naïve 20–50 asset expansion. A scalable solver needs constraint and objective comparisons against that reference before financial evaluation. Expert diversity is a hypothesis to test through residual correlation and incremental value, not an assumption that more domains improve returns.

## Integration snapshot

**Stage 19 update:** The user authorized integration; PRs #4–#9 are now merged into main. [Final receipt](INTEGRATION_REVIEW.md) supersedes the earlier open-boundary status below. F07 is complete; independent scientific replication remains open.

Verified using GitHub PR metadata and fetched Git trees on November 30, 2026:

| Boundary | Verified status | Consequence |
|---|---|---|
| #7 → M0 branch | Merged as `c3ccc781c42d3f1cacb536a18d7e854ca6ad9a28` | Tree exactly equals Stage 15 `e8c05b0` |
| #6 → Hyperliquid branch | Merged as `5037319248fa1732a22f1638c6dc0e23d2b7b58a` | Same complete V2 tree |
| #5 → free-pilot branch | Merged as `88f3c79f51a922b6fb9a775688fbf9cd569a57ba` | Its HL parent is earlier `a1ea777`; V2 absent |
| #4 → main | Open; head `88f3c79` at inspection | V2 still needs propagation and integration review |
| Stage 16 | New `codex/v2-long-utility-2026-11-30`, based on `5037319` | Carries forward merged history; live pilot worktrees unchanged |

[Stage 17](INTEGRATION_REVIEW.md) adds the preservation audit, fresh pilot/migration tests and [draft integration PR #9](https://github.com/HowardLiYH/PopAgent/pull/9). At that Stage 17 checkpoint, no main merge had occurred.

Thus the review's “four open draft PRs” is stale. At that checkpoint, main still had status documentation without the V2 implementation. The README repository-map error is corrected. Merge status alone is not independent scientific review or acceptance. F07 was subsequently completed in Stage 19 after integration and preservation checks.

## Follow-up checklist mapped to the existing roadmap

These 26 review actions are a working priority list, not 26 additional master tasks. Check only evidence-backed completion; the 126-task denominator remains fixed.

### P0: frozen portfolio study

- [x] Implement and validate the longer runner — L46/P75; [Stage 16 evidence](M7_LONG_RUNNER_VALIDATION.md). External independent replication remains open.
- [x] Execute all 54 declared trials without outcome-driven tuning — L46/P75; [Stage 20](M7_LONG_UTILITY_REPORT.md).
- [x] Audit/report net return, drawdown, realized exposure, turnover and uncertainty — L46/P75; [Stage 20](M7_LONG_UTILITY_REPORT.md), all records preserved.
- [x] Keep reused history separate from confirmation — F09; [frozen protocol](M7_LONG_UTILITY_PROTOCOL.md).

### P0: integration and review

- [x] Review stacked PR integration against actual bases — F07; main changes, exact ancestry, pilot preservation and fresh tests are recorded in [Stage 19](INTEGRATION_REVIEW.md).
- [ ] Obtain independent reproduction of accounting and learning evidence — F07/M9; same-agent reruns do not fulfill independent review.
- [x] Integrate stable V2 infrastructure and preserve frozen evidence — F07; [Stage 19](INTEGRATION_REVIEW.md). Full M8 research acceptance remains open.
- [x] Correct current README namespace and branch-status inconsistencies — DOC/F07; dated historical snapshots retain their original meaning.

### P1: competence memory

- [x] Profile memory's computational overhead — L50/L56/GS; [Stage 18 diagnosis](M5_MEMORY_IMPLEMENTATION_VALIDATION.md), instrumented development only.
- [ ] Measure learning, validation, hashing and logging separately, retaining full cost — L56/GS.
- [x] Implement the equivalent candidate with exact semantic checks — L50/L56; [Stage 18](M5_MEMORY_IMPLEMENTATION_VALIDATION.md). [Stage 21](M5_MEMORY_RESOURCE_REPORT.md) confirms 17.14% lower CPU versus original; overall continuation criteria fail.
- [x] Freeze fresh resource/accuracy comparisons with fixed-share and discounted controls — L56; [384-case protocol](M5_MEMORY_RESOURCE_PROTOCOL.md).
- [x] Test irrelevant, noisy and changing contexts under that new protocol — L56; [384-case report](M5_MEMORY_RESOURCE_REPORT.md), all conditions retained and remapped-context failure recorded. Real confirmation remains open.

### P1: financial expert quality

- [ ] Audit eligible OI, basis and trade-flow features — D0/M6a.
- [ ] Establish microstructure baselines on eligible data — D60–D61.
- [ ] Measure residual correlation and conditional competence — M2/M5/M8.
- [ ] Preregister real-data rolling-refit and continual-adaptation comparisons — L55/L56.
- [ ] Audit liquidation and options feasibility independently — D04/M6a/M6b.

### P1: systems and scale

- [ ] Certify C0/C1 against declared workload and resource budgets — GS.
- [ ] Validate bounded retention, archive integrity and recovery — D06/GS.
- [ ] Profile the three-asset optimizer — GS/M7.
- [ ] Implement a scalable optimizer and compare with the small-grid reference — GS/M7.

### P2: later evidence

- [ ] Run untouched time/asset validation — P76/M9; examined history is ineligible.
- [ ] Revisit gated transfer only under a justified fresh protocol — L54/L56.
- [ ] Integrate domains that demonstrate incremental value — M6/M8.
- [ ] Complete system ablations and prospective shadow evaluation — M8/M9.

No paid sources, new collectors/services/schedules, real orders or deployment promotion are introduced. The existing frozen pilot calendar, source locks and missed-slot record remain intact.
