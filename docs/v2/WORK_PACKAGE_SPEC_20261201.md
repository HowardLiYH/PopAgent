# PopAgent — reconciled scope reset and next research work package

**Purpose:** Copy this entire file into Codex as the next instruction.  
**Planning reference:** Stage 21, `main` commit `6fcb16ccd4a1b3d08d67df57ff4a384a8124fd16` (December 1, 2026 repository checkpoint).  
**Canonical long-term specification:** `docs/v2/MASTER_ROADMAP.md` (V2.2).  
**Status:** Proposed bounded next work package; not an authorization to spend money, modify live operations, or open holdout data.

Read the entire instruction before acting. Reconcile the reference checkpoint against the actual latest repository. If a task has already been completed, verify its evidence and skip duplication. This document supersedes the immediate priority ordering in `docs/v2/REVIEW_FOLLOWUP_20261130.md` and the README's next-work summary; it does not supersede the long-term V2.2 architecture, frozen experiments, earlier negative findings, or existing source locks.

## 0. Executive decision

We will stop repeating failed aggregation experiments and speculative scaling work. Our main near-term **financial research** priority is validating point-in-time liquidation intelligence. In parallel, we will perform a small, strictly bounded **algorithmic research** follow-up and an offline diagnosis of expert quality. We will retain DeepSeekMoE-inspired conditional computation and shared-specialist learning as a conditional research extension, not implement a large MoE system immediately.

The original PopAgent goal remains a modular, multi-domain, multi-asset adaptive expert population with reliable portfolio allocation, independent risk and causal execution. We are narrowing the next work package, not silently abandoning the research vision or claiming every planned feature deserves inclusion.

### Evidence driving this decision

Verify against current GitHub evidence before publishing the scope decision:

| Evidence at Stage 21 | Implication |
|---|---|
| M2 equal-weight return forecasts have higher MSE than zero-return forecasts in all six examined asset/year slices; most descriptive intervals include zero. | No robust positive forecast advantage is established; investigate weak/redundant specialists rather than assume more weights solve it. |
| Flow-addition primary gate failed; encouraging BTC findings did not generalize robustly. | Preserve negative results. Do not repeat the same feature/period search. |
| M4 hierarchy: synthetic MSE +24.74% relative to fixed-share, +13.23% relative to flat contextual; longer portfolio continuation 0/8. | Close this specific hierarchy candidate. Do not retune it. |
| M5: memory/archive/parameter retention/transfer studies have no promoted component. | Keep ordinary controls and all negative evidence. |
| Stage 21: 384 fresh cases, exact optimized-memory semantics, CPU reduction 17.14%; ratio 2.1865× discounted and remapped-context protection failed. | Speed optimization is complete; no repeated speed-only or threshold-relaxing follow-ups. |
| M7: 54 longer portfolio trials audited, no robust ensemble trading edge. | No more portfolio efficacy trials with the same forecasts on the same inspected periods. |
| PRs #4–#9 merged and frozen files preserved; 129 V2 tests reported passing; 66/126 tasks validated. | Maintain the foundation. Task counts and passing tests are not evidence of algorithmic superiority or production readiness. |
| Liquidation maps: existing pilot had sparse snapshots and unverified timing. | A promising **untested** information-value hypothesis, not established predictive skill. |
| Real-data experts mostly frozen and economically overlapping; no verified broad expert-quality audit or untouched generalization. | Diagnose existing evidence, then consider a different, preregistered learning problem only if justified. |

Read `M2_BASELINE_REPORT.md`, `M4_HIERARCHY_ABLATION.md`, `M5_CONTINUAL_LEARNING_REPORT.md`, `M5_MEMORY_RESOURCE_REPORT.md`, `M7_LONG_UTILITY_REPORT.md`, `DATA_FEASIBILITY.md`, `GATES.md` and the current follow-up register. For pilot findings, use the reports linked from README. Distinguish source-derived facts from interpretations.

Do not claim that weak individual point forecasts prove an ensemble can never improve, that liquidation data is the only possible source of skill, or that M4/M5 rejected all forms of MoE. They rejected the tested candidates under specified evidence. Do not claim MPP, MoE or liquidation maps will succeed.

## 1. Scope decisions and operating authority

| Workstream | Next-package status | Reopening condition |
|---|---|---|
| Existing M4 slow hierarchy and its tested variants | CLOSED — tested candidates | No further tuning. A genuinely different hypothesis needs a new protocol and approval. |
| M7 portfolio efficacy with current four forecasts and examined history | CLOSED — this experiment family | New eligible predictive/risk signal and approved distinct question; engineering safety tests remain allowed. |
| Stage 21 competence-memory variant | CLOSED PENDING one MPP comparator | Package C only. A favorable comparison is not promotion. |
| M5 archive, transfer and parameter-bank variants | CLOSED — tested candidates | A new justified hypothesis, fresh data/seeds and explicit approval. |
| D0 and M6a liquidation L1–L4 feasibility | ACTIVE — primary financial track | Progress through Package B gates. |
| Offline existing-expert diagnostic | ACTIVE — bounded, no new fitting | Package E only. |
| MoE/shared-specialist research | DESIGN ONLY — conditional | Package F proposal, then explicit go-ahead before implementation/primary run. |
| M6a non-liquidation microstructure and positioning | DEFERRED — new efficacy runs | Audit existing lawful free sources and design only; activate if distinct informative question and user approval. |
| M6b options, M6c cross-market, GX dynamic population, GS capacity, M8, M9 | DEFERRED — not rejected | Revisit after informative evidence or explicit user decision; preserve specifications. |
| N-asset scalable optimizer and distributed infrastructure | DEFERRED | Genuine workload need or a validated scientific question. Preserve the three-asset reference and mandatory tests. |
| Untouched financial confirmation | LOCKED | Explicit human approval after candidate and protocol freeze; no inspection for development. |

### Hard boundaries

- [ ] Preserve all frozen source locks, original journals, calendars, data manifests, protocol hashes, artifact hashes, tested result files, and promotion decisions. No force-push/history rewrite or destructive artifact migration.
- [ ] Do not run new portfolio, hierarchy, memory or transfer efficacy studies on the old four-expert library and already inspected BTC/ETH/SOL periods. The single preregistered synthetic MPP comparison in C is the only exception to the old memory closure.
- [ ] No new feature mining or hyperparameter search on already examined financial windows. E is a diagnostic of existing predictions; it is not a new trading experiment.
- [ ] No paid data access, AWS account creation, credential collection, signing, order submission, georestriction circumvention, or unapproved subscription/service/schedule change. A quoted third-party proposal is not a user authorization.
- [ ] No real-money execution. Mandatory independent risk, reconciliation, causal timestamps, and failure handling must remain enforced.
- [ ] Keep the existing V2 and pilot test suites passing. Record any known legacy failure separately, do not pretend it passed or disable its test. Verify the actual baseline and CI at the current commit, not just the reported 129-test count.
- [ ] Preserve the original Hyperliquid 5,000 usable matched-row gate and frozen experiment identity. It may be deprioritized without being weakened, falsely completed or deleted.
- [ ] Never use the reserved Jan–Mar 2027 V2 confirmation window for development. Read its current reservation configuration and preserve its rules. A newly proposed liquidation test is a distinct experiment and must not consume the V2 reserve.

## 2. Package A — evidence, scope and research governance (first; offline)

### A0 — repository and evidence reconciliation

- [ ] Fetch latest `main`, verify current PR/CI status, task/gate counts, existing experiments, and active-operation checkpoint documents. Record exact SHA and date; distinguish published status from actual live status.
- [ ] Reconcile existing tasks with the scope table above. Do not overwrite historical reports or change frozen gates.
- [ ] Establish a clean work branch and one reviewable PR per package (or small logically related PRs if needed). Run the existing network-denied validation commands before and after changes.

### A1 — scope decision and evidence register

Create `docs/v2/SCOPE_DECISION_20261201.md` and `docs/v2/EVIDENCE.md`.

- [ ] Scope decision: source-linked evidence, tested-candidate closures, deferrals, approved active scope, unresolved data dependencies, conditions for reopening and current operating restrictions.
- [ ] Evidence table: question, target, method/comparator, data/window, effect and uncertainty, run ID, decision, principal limitation and report link. Cover prior pilot studies, M2/M3/M4/M5, memory resource follow-up, M7 engineering and longer utility. Include negative and inconclusive results. For tests/engineering, identify scope and avoid inventing confidence intervals.
- [ ] Link both documents from `GATES.md`, `PROGRESS.md`, `REVIEW_FOLLOWUP_20261130.md`, and README. Keep canonical 126 task IDs and historical statuses; record new work-package IDs separately. A closure or deferral does not validate an unfinished task. Keep `MASTER_ROADMAP.md` unchanged unless the user explicitly authorizes a versioned amendment.
- [ ] State that actual independent replication remains open. Prepare a compact reviewer package with commit, dependencies, data hashes, commands, accounting fixtures, representative M4/M5/M7 artifacts, and expected outputs; no need to rerun every large study.

### A2 — readable README

- [ ] Target about 100–150 lines, favoring clarity over an artificial line limit. Include project vision, current status and evidence, next package, explicit unresolved issues, actual operational limitations, commands, roadmap and gates links.
- [ ] Move the detailed architecture diagrams to `docs/v2/ARCHITECTURE.md` rather than delete them. Preserve a short full-target architecture overview and link to the full diagrams. Preserve the distinction between offline implemented, experimentally supported, planned and currently running.
- [ ] Put detailed stage counts, capacity targets and checkboxes in their existing progress/gate documents. Keep dated status and the current integration branch accurate.
- [ ] Verify all relative links, Markdown rendering and no stale "Stage 21 memory still pending" statement.

### A3 — forward-only artifact policy

Claude reports ~334 MB tracked artifacts, ~202 MB from the long utility run. Treat these as reported numbers, not verified sizes. Measure tracked bytes by `git ls-files`, working-tree size, `.git` size, and an actual clean clone size only if feasible; label each separately.

- [ ] Keep small configs, protocols, summaries, comparisons, manifests, hashes and reproducibility scripts in Git. Proposed default limit for **new** generated artifacts: 1 MB per file and 5 MB aggregate per run (state decimal or binary units consistently). Existing archived artifacts are grandfathered; do not move/rewrite them.
- [ ] For larger evidence bundles, prepare a compressed immutable archive with a run ID, SHA-256, file manifest, size, source commit, dataset/permission information and restore/verification instructions. Use GitHub Releases only for redistribution-permitted, reviewed material and subject to user approval if publishing large assets. Otherwise use local ignored evidence storage with clear availability/backup instructions. Never publish raw wallet-level data, credentials, unnecessary identifiers, or data whose licensing does not permit redistribution.
- [ ] Implement CI against new/changed artifact paths relative to the PR merge base, with documented grandfathered or explicitly approved exceptions and an aggregate per-run budget check. Do not break CI because old files already exceed the new threshold. Ensure expected references resolve when evidence is externally archived; no lossy downsampling of losing trials or critical audit records.
- [ ] Add a reproducibility check that can verify archive hashes and reconstruct expected reports. Do not claim independent replicability if required local data are unavailable to reviewers.

### A4 — standing statistical and research decision rules

Add a compact version to `AGENTS.md` and details to `docs/v2/EXPERIMENT_PROTOCOL.md`.

1. **Single decision per primary study:** specify what action a positive, negative, or inconclusive result changes, the primary target, metric, comparator, information budget, endpoint, search budget, and stopping rule. A study may have explicitly declared co-primary tests when scientifically necessary.
2. **Design-based informativeness gate:** before opening the primary sample, define the smallest effect size of practical/scientific interest (SESOI), direction, target power (default 80% where meaningful), adjusted significance level, and uncertainty design. Estimate paired loss/utility differences and dependence only from a design window or development simulations. For serial/cross-asset data use block-based or appropriately clustered simulation/power analysis, report dates, effective sample size and rare-event counts. Under a simple normal approximation, MDE ≈ (z_(1−alpha/2)+z_(0.8))*SE; document assumptions and use the one-sided/adjusted form when appropriate. Do not use the largest observed prior effect as the sole decision criterion: it can be selected, inflated or zero. Prior effects are context, not a hard denominator. If MDE is too large for the predeclared SESOI, defer, collect adequate data, narrow the question without accessing test outcomes, or label as a design/engineering pilot only. Precision-based noninferiority and simulation studies may use their own prespecified planning methods.
3. **Multiplicity:** define the family of primary superiority tests and use Holm correction or another justified prespecified familywise procedure; give raw and adjusted results and appropriate confidence statements. For conjunctive promotion or noninferiority, use the correct intersection-union logic or multiplicity-adjusted bounds as appropriate; do not apply Holm mechanically to every descriptive metric. Label secondary comparisons exploratory and never promote a post-hoc winner.
4. **No further speculative financial utility:** require credible design-window evidence of incremental value on the relevant proper forecast/risk/execution metric before running an efficacy portfolio study. It need not be lower return-MSE if the hypothesis concerns tail risk, volatility, calibration, costs or execution. Engineering fixtures, no-trade checks, and risk simulations are exempt from this efficacy gate but cannot establish profitability. Economic utility needs a separate risk/cost-matched protocol.
5. **Protect holdouts:** distinguish development, tuning, untouched confirmation and prospective data. Freeze feature/target definitions, models, eligible sample, comparators, code, costs, power, multiplicity, and decision thresholds before human authorization to open a locked test. Prior inspection of prices is not automatically prior evaluation of a new feature, but reused outcomes can still affect design; document contamination and use a fresh prospective confirmation before strong claims. Never call already inspected evidence untouched.
6. **Failure policy:** complete and archive negative comparisons; close a specific candidate rather than permanently banning a scientific question. Only a substantially new hypothesis and independent evidence justify reopening. No changing thresholds or selecting the best of multiple seeds/periods after outcomes.
7. **Hard gates:** no promotion when causal chronology, accounting, independent risk, actual data eligibility, reproducibility, or authorized access fail.

**Acceptance A:** documentation and policies committed with evidence links; previous numerical results and freeze hashes unchanged; scoped tests and lint pass; no holdout access, paid requests, or live operational changes.

## 3. Package B — liquidation intelligence (primary financial track; gated)

### B−1 — public-source feasibility and budget proposal (allowed first; no paid access)

Read current official/provider documentation. References to verify:

- Hydromancer Reservoir: https://docs.hydromancer.xyz/reservoir (if unavailable, record it and consult the official dataset card; do not guess).
- Hydromancer public dataset card: https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir
- Hyperliquid historical archive: https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data
- AWS Requester Pays: https://docs.aws.amazon.com/AmazonS3/latest/userguide/RequesterPaysBuckets.html
- AWS S3 pricing: https://aws.amazon.com/s3/pricing/ ; budgets: https://aws.amazon.com/aws-cost-management/aws-budgets/faqs/

The public dataset card currently describes a free dated copy with 13 position snapshots, longer liquidation fills/candles and minute-level order-book samples, and a more complete daily requester-pays archive. It reports daily updates on the following day, approximately 10:00–12:00 UTC. These are provider statements, not verified availability receipts or guarantees. Confirm actual paths, granularity, region, missing days, license, publication timing, and schema. In particular, the free sample may help with schema checks or labels without buying all fills; do not assume it supplies complete daily position history or historical mark prices. Trade OHLCV is not mark-price history.

- [ ] Inventory existing local/free data before requesting S3. Prefer free public subsets for fills and sample positions when their versions match and the license permits use. Use bounded column/day/venue reads, not multi-hundred-GB full downloads. Avoid reading test outcomes during feasibility work.
- [ ] Seek explicit source metadata for snapshot capture time, original creation/first publication, revision history and per-minute official mark/oracle/OI context. Ask whether the provider has a contemporaneous accessible feed or archival receipt evidence. Distinguish original on-chain state reconstructible at time t from a later generated file; do not assume direct access to the former.
- [ ] Determine whether daily snapshot timestamps and **actual usable availability** make the proposed predictive task possible. This is the first scientific feasibility question, before bulk download.
- [ ] Estimate all required bytes (positions, fills, mark/OI context, possible account-value data), disk/decompression needs, requests, retries, regional charges, applicable retrieval fees and transfer pricing. Include contingency. Account-value snapshots are optional unless needed for a declared cross-margin analysis; do not fetch them by default.
- [ ] Produce `docs/v2/RESERVOIR_ACQUISITION_PLAN.md` with sources, verified prefixes, date range, free alternative, estimated and maximum transfer/cost, commands in dry-run form and the exact approval required.

**STOP before any requester-pays LIST/HEAD/GET or other billable operation.** Require the user's explicit authorization for a budget and transfer cap and a locally configured least-privilege read-only AWS CLI profile name. Do not create an AWS account, request keys/passwords, print credentials, change cloud permissions, or assume a $5 budget alert is a hard spending cap. Claude proposed $5 estimated charge and 40 GB transferred; these are **proposed ceilings only**, not preapproved spending. The user may approve different limits. Requests, retries, egress, taxes, other services and billing lag can matter; never guarantee a final charge from an estimate. Check the actual profile/account charging arrangement without exposing identity details or secrets. If terms/access/prices cannot be verified, remain blocked.

### B0 — inventory after explicit approval (LIST first)

- [ ] Use confirmed provider prefixes only (position snapshots, relevant Hyperliquid liquidation fills, relevant context archive, account values only if needed). For Requester Pays use `--request-payer requester`; exact region and keys must be verified, not inferred. No geo-restriction bypass.
- [ ] List object keys, dates, sizes, ETag/VersionId where available and LastModified. ETag is not necessarily a file hash; LastModified is not necessarily first publication. Distinguish absent source/unknown coverage from documented zero-event partitions and market closures.
- [ ] Record total bytes, request counts, estimated cumulative cost, available dates, gaps, consecutive-day pairs, overlap between required inputs and potential design/test dates. Account for temporal dependence and overlapping label windows.
- [ ] Use a preflight per-batch byte/request estimate with conservative headroom; bound concurrency and retries, abort before a projected limit breach, log actual bytes and estimated charge. Never make uncontrolled recursive downloads. Halt for unknown pricing, permissions, missing sources, disk limits or budget exhaustion.
- [ ] Initial inventory threshold proposed by Claude: 300 consecutive-day pairs. Keep as a conservative **screen** for a broad daily study, not a universal statistical law; actual required sample depends on the task, gaps and power. If below the declared gate, stop full acquisition and report. A smaller feasibility-only sample or alternative design requires explicit approval and must not be marketed as confirmation.

### B1 — bounded design-only sample validation

- [ ] Select up to 10 representative dates **within the design window**, spread across eligible months; specify selection independent of predictive outcomes. Use available free sample first and download only missing approved files. Reuse `pilots/free/liquidation_feasibility.py` checks in a new V2 adapter without editing frozen pilot source files.
- [ ] Validate schema, precision, signed size, units, market and venue identity, duplicate position keys, finite values, long/short balance, account modes, metadata changes, and notional-weighted threshold coverage for BTC/ETH and other eligible markets. Explain excluded notional; null liquidation price means missing threshold, not zero risk.
- [ ] Use venue-specific keys (avoid conflating native BTC with other markets or HIP-3 venues). Check provider OI conventions: compare one-sided position size to one-sided OI in common units, not sum of long+short notional. Quantify stale/excluded rows, account-mode differences and coverage by side/time.
- [ ] Audit forced-close semantics and duplicates. Use documented `is_liquidation`, direction and liquidated-account side rather than blindly interpreting taker or ordinary trade-side flags. Distinguish ADL, backstop and market liquidation; don't count both sides of the same forced close. Validate known examples independently; no wallet-level output.

### B2 — separate economic timestamp, publication and usable availability

This replaces Claude's proposed snapshot-time-plus-60-minute rule. **That rule can leak future information.** Reservoir's public archive card says the files generally arrive the next day; the economic state time does not establish its accessibility.

Define three timestamps (UTC):

- `snapshot_event_time`: actual economic position state, documented or bounded estimate.
- `source_available_at`: earliest defensible time this exact version of the snapshot was accessible through the declared source, with provenance.
- `received_at`: actual receipt/ingestion time (observed for prospective data).

For a historical replay, record the availability assumption separately and define the decision cutoff at or after verified/conservatively modeled publication plus processing lag. For prospective data use actual first observed receipt and processing completion. Require *every* input, including OI, reference mark, funding, and features, to satisfy its own availability cutoff. Source publication times may be approximated only if justified; a conservative modeled lag supports a retrospective feasibility/exploratory study, not a point-in-time certification. If no defensible bound or version lineage exists, block tradable predictive claims and use actual prospective arrivals, or explicitly study hypothetical snapshot-time information as nontradable retrospective analysis. A generic next-day release schedule is not proof any specific file was available then.

- [ ] Prefer explicit event timestamp, block timestamp or provider metadata. If absent, estimate **economic** capture time using implied price `abs(notional)/abs(size)` across markets and dispersion across positions, only if the provider's notional definition makes that valid. Compare with verified actual-resolution official mark and oracle observations in a preregistered search window (Claude proposed 00:00–02:00 UTC, across 10 large markets). Do not assume per-minute context frequency; verify it. Do not substitute trade-close or present-time prices.
- [ ] Use robust median absolute log-price error, report all competing minima and sensitivity to mark/oracle conventions; provisional 2 bps and ±2-minute uniqueness criteria require source-resolution justification on development sample before primary freeze. If timestamps are not identifiable, report uncertainty intervals and exclude/flag ambiguous dates under the frozen rule. No inference of publication from price matching.
- [ ] Use S3 metadata only for what it supports: a current version's LastModified may reflect upload or replacement, not its first release. Preserve hashes/version IDs and distinguish publication, modification, and actual observed receipt. Obtain original archives/receipt evidence or report historical point-in-time limitation. Do not treat current archive contents as available in the past.
- [ ] Explicitly compare two distinct intended tasks: (i) *current* snapshot-time forecasts only if lawful contemporaneous source/state is verified, versus (ii) lagged maps evaluated at actual or conservatively justified next-day availability. Do not score events before cutoff as predicted. Measure map staleness, pre-cutoff band crossings, and deterioration under additional delays. If maps are too stale for predictive use, that is a valid result. Do not switch tasks after test outcomes.
- [ ] Freeze UTC rounding, processing lag, gaps, timing uncertainty, sensitivity lags, snapshot expiration and exclusion rules before outcome evaluation. Historical revisions append-only, no retroactive fill-in. Future-mutation tests must leave earlier features, decisions and labels as originally constructed until maturity.

### B3 — aggregate maps and economic validity (design only)

Proceed to larger design-window downloads only after sample validation, timing feasibility, power screen and separate user approval of updated cost estimate. Full file estimates (e.g. ~14 GB in Claude's proposal) are unverified. Do not download full fills or unrelated venues unnecessarily. Hash each source file, keep raw data ignored locally, publish permitted aggregates/manifests only. If the provider cannot support the proposed cutoff, prioritize the free/cheap retrospective validation or stop, not bulk acquisition.

For position j with signed base size `q_j`, estimated liquidation mark threshold `ell_j`, and snapshot reference mark `m`, define a band around return distance `d_j = ell_j/m − 1` (or log ratio, choose one and specify units). For each market and side aggregate absolute position notional by distance. Use a single consistent reference convention, e.g. `abs(q_j)*m`, or threshold notional as a separately labeled variant. Record quote/settlement conversion, bin edges, handling of wrong-side thresholds, and normalized values divided by comparable one-sided OI. Never sum longs and shorts as though they represented two independent copies of market OI.

- [ ] Use nonoverlapping distance bands 0–1%, 1–2%, 2–3%, 3–5%, 5–10% and outside/unknown, with exact boundary convention. Report coverage and uncertainty for each side. These are conditional vulnerability estimates, not executable resting liquidity or guaranteed future liquidations.
- [ ] Preserve frozen **absolute mark-price zones** derived from the snapshot. For prediction at a later cutoff, compute distance from the decision-time mark to these zones, age, and whether they were crossed before availability. Declare eligibility for stale/already crossed zones; never redefine zones using future realized paths. If exploring rebasing, treat as a separate past-only feature with a clear interpretation.
- [ ] Cross/portfolio margin thresholds depend on collateral and other positions; distinguish isolated vs cross, report missing/unstable estimates and scenarios. No fabricated exact thresholds. Partial liquidation and new/closed positions invalidate an assumption that all mapped notional must be realized.
- [ ] Reconcile aggregate one-sided position size with official OI for supported timestamps and markets. Plot/report discrepancy distribution; do not force agreement. Assess BTC/ETH median notional-weighted threshold coverage (Claude proposes ≥85%) and timestamp-identifiable dates (proposed ≥90%), with stratified distributions and predeclared tolerance justified on sample. Coverage is not proof of availability or predictive value.
- [ ] Confirm availability of a mark-price path for hit/volatility labels and observed liquidation marks/fill amounts for realized event labels. If only traded prices are available, use a separately labeled price-proxy feasibility study, not confirmed mark-hit or cascade claims. Use `liquidation_mark_px` to attribute threshold hits when reliable and compare execution-price slippage separately. Resolve incomplete label intervals as missing/censored, not zero.

### B4 — design-window map calibration (not final predictive evidence)

Use eligible **design** dates only. Proposed split: design through 2026-06-30; candidate historical test from 2026-07-01 to a fixed last complete date; prospective after protocol freeze. Audit whether those dates/results have already been examined, whether adequate dates/events remain after availability lags and warmups, and whether the horizon crosses split boundaries. If contaminated, underpowered, or unavailable, label as exploratory and propose a different genuinely independent prospective test. No read of held-out labels/outcomes for sample selection or parameter design. Restrict files/queries and reports; if file downloads contain held-out partitions, keep access isolated and record the boundary.

- [ ] For each asset-date-side-band, compare mapped vulnerable notional M with realized forced-close notional R over a clearly defined interval. The snapshot-relative 24-hour path is a **retrospective economic map check**; a forecast evaluation must start at or after source availability. Keep these studies separate. Compute R from verified forced-close labels and relevant mark band, with execution fill price separately analyzed. Count each forced closure once. Report uncertainty and rates of null, missing, new/closed positions and absent event partitions.
- [ ] Report R/M distribution where denominator positive, zero-M cases separately, rank correlation and date-block uncertainty. If conditioning on zones traversed, label it explicitly as a conditional diagnostic (selection by realized path), report number of traversed vs all eligible zones and use an unconditional matched analysis as well. Compare simple distance/volatility/OI baselines; correlation may reflect exposure scale or proximity and is not evidence of causal price attraction or a trading edge.
- [ ] Treat Claude's proposed Spearman lower confidence bound >0.3 as a possible **predeclared usefulness screen**, not an automatic data-validity rule. Justify threshold, effective sample size, target and correlation method on development evidence before primary freeze; if it fails, do not erase a valid dataset or conclude no risk prediction is possible. Record which study is uninformative/not supported and why.

### B5 — dataset-specific gate and explicit decision

Report a table of PASS/FAIL/INCONCLUSIVE/DEFERRED per requirement:

1. Sufficient dates, compatible source coverage, and planning precision for each intended endpoint.
2. Valid schemas, units, market/venue mapping, forced-close semantics, coverage, chronology and complete relevant labels.
3. Defensible event time **and** source availability or a documented exploratory/prospective-only restriction.
4. Resource/authorized budget compliance, redistribution restrictions and reproducible source manifests.
5. Design-only economic-map calibration and staleness/utility screen, clearly separate from dataset integrity.

If timing is unidentifiable or the public archive arrives after the intended horizon, block the same-day tradable task. If other conditions are not met, publish `docs/v2/L_LIQUIDATION_FEASIBILITY_FULL.md`, classify the precise failure, and stop the affected analysis. Do not mark all L1–L4 permanently failed because one source or one horizon is inadequate. A new source, availability method or estimand requires a new design and approval. Do not expand into options, unrelated collection or portfolio tests to fill time.

### B6 — preregister predictive liquidation studies (draft only; user checkpoint)

Only draft the applicable protocol after B5. Provisional primary universe: BTC and ETH (strongest coverage); up to 20 native perp markets selected by median **design-window** OI for a secondary panel if coverage and power support it. Freeze venue, symbols and inclusion criteria; preserve delisted/closed market information and avoid survivorship selection. Units are asset-date-side/band or event as appropriate. Correlated assets/bands and serially dependent dates do not create independent trials. Use paired date-block resampling that preserves same-day cross-asset dependencies, with block length and sensitivity fixed on design data; consider longer dependence due to overlapping windows and clustered stress events.

Draft `docs/v2/L3_LIQUIDATION_PROTOCOL.md` with one primary endpoint per eligible scientific question and named secondary diagnostics. Suggested studies (not assumed powered):

| Study | Outcome and comparison | Primary metric / decision |
|---|---|---|
| T1 cluster-hit | Mark touches a **frozen** eligible zone within 24h **after cutoff**, baseline logistic with distance in volatility units, trailing realized volatility, OI change, funding, age and causal context; candidate adds vulnerable notional/OI and side asymmetry. | Paired held-out log-loss improvement. Brier, calibration, PR-AUC/event count secondary. Decide if maps add event-probability value. |
| T2 conditional amplification | Given first eligible entry after cutoff, compare realized forced-close notional in a predeclared following window to mapped exposure, controlling for pre-entry volatility, approach speed, distance and OI. Model counts/notional with an appropriate positive/zero-aware or robust regression; signed subsequent mark move secondary. | One prespecified proper loss (e.g. MAE on log1p notional), effect/interval and event counts. This is conditional prediction/association; no causal cascade or manipulation claim. |
| T3 risk | Next-24h realized variance/volatility from verified mark returns, same HAR-style/regularized baseline with OI/funding/context, candidate adds near-band notional/asymmetry. | QLIKE for positive variance forecast (declare floor). Tail 5% quantile and pinball loss as secondary or separately registered endpoint only if sufficient events. Decide if risk intelligence is useful even if directional forecasts are not. |

To isolate map information, choose zones identically for both methods using a prespecified fixed grid or identical map-selected zone definition; report that map-selected targets condition on map information and separately include map-independent grid comparisons. No model should get additional outcome-dependent selection. If multiple candidates/targets are genuinely co-primary, define the test family and correction, not just three headings with multiple uncorrected metrics. For every endpoint freeze eligibility/missingness, estimation and forecast horizons, label maturity and censoring, fit schedules, feature transformations, model family, hyperparameter search and multiplicity, SESOI/MDE, protected regimes, power and costs. Regularized logistic/ridge/quantile or other simple target-appropriate controls first; one bounded nonlinear secondary only if justified and frozen.

For time-of-entry predictions, ensure features using the entry event are only used in a separately timestamped decision at entry; no future approach speed leaks into a pre-entry hit forecast. Treat partial liquidations, simultaneous side events and overlapping horizons with explicit deterministic rules. No portfolio/utility backtest now. If an endpoint succeeds on its own target, propose a separate downstream experiment after review, including risk value even without return prediction.

**STOP before opening any held-out outcomes, fitting on held-out labels for tuning, or starting prospective capture.** Send the frozen draft, data receipt evidence, power and cost analysis and open issues to the user. No automatic promotion. L1–L8 remain part of V2.2, with L5–L8 deferred pending relevant evidence.

## 4. Package C — Mixing Past Posteriors (one bounded offline learning comparison)

### Motivation and scope

Claude identified a meaningful missing comparator. Bousquet and Warmuth, *Tracking a Small Set of Experts by Mixing Past Posteriors*, JMLR 3 (2002), 363–396, https://www.jmlr.org/papers/v3/bousquet02b.html, studies online tracking when a small set of experts repeatedly becomes useful. This is closely related to our competence-memory recurrence experiment. Verify whether current code or literature register now includes it; if already present, assess existing tests instead of duplicating work. MPP does not itself establish neural continual learning, true partial-feedback routing, or market profitability.

### C1 — mathematically explicit implementation

Keep existing `OnlineAggregator` behavior unchanged. Add a separate experimental class/module, with exact reference tests, in the same delayed **full-information** comparison regime. Let `w_t` be the prior weights at matured update index t, `ell_t` the existing scaled/clipped expert-loss vector, `v_t = normalize(w_t * exp(-eta * ell_t))` the posterior, and `v_0` uniform. Index t counts **matured updates**, not decision timestamps. Store posterior vectors immutably before mixing; use stable log-space arithmetic. General update:

```
w_{t+1} = (1-alpha)*v_t + alpha * sum_{q=0}^{t-1} p_t(q)*v_q
sum_{q=0}^{t-1} p_t(q) = 1
```

Predeclare these adaptations of the MPP family:

- `fs_start`: `p_t(0)=1`. Must reproduce current fixed-share.
- `uniform_past`: `p_t(q)=1/t` for q=0,...,t−1; can use running posterior sum.
- `decaying_past`: `p_t(q)=(t-q)^(-1) / sum_{j=1}^t 1/j`. Verify normalization and time/space complexity; use an exact short-horizon reference. Report actual cost/storage rather than claiming efficient recurrence for arbitrary lengths.

Use the same original eta/alpha, loss scaling/clipping, registry, eligible masks, prediction-time context and update ordering. The existing missing-forecast mixture-loss substitution is a proxy under the old full-information comparison convention, not an observed counterfactual expert loss. Reproduce that convention only for comparability, label it and report fully available results. Never reuse it as genuine feedback for unevaluated sparse experts. No latent regimes as inputs, no hyperparameter search. Update `NOVELTY_CHECKPOINT.md` with the actual paper and assumptions; do not import its regret guarantees automatically.

### C2 — validation and cost

- [ ] `fs_start` agrees with current fixed-share to declared tolerance 1e−12 (absolute or appropriate combined tolerance) across deterministic random sequences, masks and delayed outcomes.
- [ ] All variants agree with independent brute-force mixing on tiny cases; include t=1, alpha=0/1, identical/extreme losses, normalized nonnegative weights, all-missing, late and duplicate updates, checkpoints/restart and future-label invariance.
- [ ] Measure gate/update CPU, end-to-end episode wall/CPU, peak memory, posterior storage and evidence/logging cost separately and together. Equal resource accounting and no hidden precomputation. State MPP history costs and any bounded variant separately; do not silently truncate history.

### C3 — one frozen comparison, then stop

Suggested identity `m5-mpp-control-001`. Use eight existing synthetic families and 12 fresh seed clusters not previously used, confirm seed registry and justify precision/power on development seeds. Keep this a modest CPU-only bounded comparison. If 12 seed clusters cannot answer the declared decision, report insufficient precision and request approval for a revised bounded count before running. No post-result expansion. Compare fixed-share, discounted, uniform-past MPP, decaying-past MPP, and fixed Stage 21 fast competence memory. Include clean context and prespecified protected stationary/remapped-context conditions using matched streams; do not drop earlier failure cases. MPP is noncontextual; document information-budget distinction and include the existing simple contextual control as a descriptive comparison if preregistered.

Primary endpoint: recurrence-origin raw MSE, paired seed-cluster bootstrap (2,000 draws or a justified frozen alternative), with all families in a seed retained and relative effects calculated consistently. Freeze one comparison strategy: select the stronger MPP on independent design seeds **before** primary evaluation, or require memory to beat **both** MPP variants using valid conjunctive/adjusted inference. Do not select the better observed test variant and then quote an unadjusted CI as if chosen in advance. Report all contrasts. Proposed meaningful margin: upper bound of relative MSE difference below −1%; confirm practical rationale and precision before run. Preserve stationary/context noninferiority checks, resource caps and the original Stage 21 rejection. A favorable recurrence comparison cannot reverse failed remapped-context or resource gates. No new memory algorithm or optimization in this package.

Decision:

- If memory does not meet the preregistered meaningful improvement against the MPP control(s), close **this competence-memory research line for the current roadmap cycle**. Preserve tested results; no automatic follow-up.
- If it does, report accuracy, protected-condition behavior and actual cost. No promotion, threshold relaxation, or additional run without explicit user instruction. A new hypothesis must address the known context-remapping and cost limitations.
- If insufficient precision, classify INCONCLUSIVE; do not conflate lack of evidence with equivalence or permanent impossibility.

Publish protocol, code/reference tests, frozen run manifest before primary execution, then all outcomes and a stop decision. C is separate from B and requires no financial data acquisition. No real-data efficacy study in C.

## 5. Package E — existing-expert quality diagnosis (bounded offline work)

Claude is correct that repeated weighting of the current four experts is low priority. But the assertion that no aggregation can ever help is too strong; the evidence concerns the tested models/periods. We need a small diagnostic to learn whether a future different expert population is worth research, without opening another backtest search.

- [ ] Use **only published/eligible already-inspected** forecasts/outcome artifacts and existing model snapshots. No new model fits, feature searches, holdout inspection, new data download, or financial trading runs.
- [ ] Report each existing expert's bias, MSE/MAE against zero, residual and forecast correlation, conditional error in predeclared causal contexts (volatility, momentum/funding if available), disagreement, common-window coverage, and conditional winner frequencies. Include uncertainty/rare-condition counts and recognize repeated outcomes across assets are dependent.
- [ ] Compute descriptive ensemble redundancy and leave-one-out analysis only on immutable cached forecasts under frozen simple arithmetic; no selection of an "optimal" new live ensemble. Clearly label hindsight best expert/switching oracle or oracle lower-loss diagnostics as unattainable and not evidence of prospective skill.
- [ ] Decompose what the existing results support: weak mean-return information, correlated errors, little conditional competence contrast, mis-specified context, or decision/optimizer sensitivity. Do not infer a cause beyond the evidence. Check no-trade/zero-return, target definition and execution assumptions without altering models.
- [ ] Produce `docs/v2/EXPERT_QUALITY_DIAGNOSTIC.md` with bounded next hypotheses. If useful distinct information exists in eligible OI/basis, verified order-flow or minute book data, describe an independent future feature-value experiment with target, controls, cost, power and test reservation; **do not execute**. If no meaningful hypothesis exists, stop.

This diagnostic is permitted immediately after A, independent of S3 or MPP. It should be small and use existing artifacts rather than create a new high-volume run.

## 6. Package F — MoE design checkpoint (retain, but do not overbuild)

We explicitly retain an optional MoE research direction. This is not approval to rewrite PopAgent as a transformer or to launch an unrestricted architecture search. Claude's stop list correctly prevents wasted scaling but should not be interpreted as evidence against untested shared-specialist or sparse-conditional computation mechanisms.

Read and cite primary sources, verify exact versions and related work:

- Jacobs et al., *Adaptive Mixtures of Local Experts*, 1991: https://www.cs.toronto.edu/~hinton/absps/jjnh91.pdf
- Shazeer et al., *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer*, 2017: https://arxiv.org/abs/1701.06538
- Dai et al., *DeepSeekMoE: Towards Ultimate Expert Specialization in Mixture-of-Experts Language Models*, ACL 2024: https://aclanthology.org/2024.acl-long.70/
- *Theory on Mixture-of-Experts in Continual Learning*: https://arxiv.org/abs/2406.16437 (verify publication and assumptions before citation).
- Bousquet/Warmuth MPP as a recurring-expert control, not a sparse neural router.

DeepSeekMoE studies fine-grained expert segmentation and shared-expert isolation in neural language models. Our application would be an adaptation to financial predictors and delayed learning, not a reproduction of the transformer FFN architecture. No novelty claim for top-K, shared experts, factorized weights, memory, or load balancing by themselves. A direct transplant is not warranted; the original M4 hierarchy was a different dense aggregation candidate and does not rule out genuine conditional computation.

### F0 — design only in current package

Create `docs/v2/MOE_RESEARCH_PLAN.md` (short, precise) after E and C reports, or draft literature/architecture boundaries before then. Identify what a proposed study changes and why this differs materially from M4/M5. Check existing archive masks, `learning.py`, `competence.py`, `experts.py`, synthetic generators and contracts to avoid repeating old experiments. Separate these four decisions:

1. Weighting available compatible forecasts (aggregation).
2. Choosing which expert to execute before seeing its prediction (inference routing).
3. Choosing which parameters/experts to update after feedback (training allocation).
4. Choosing which models to admit, archive or retire (population management).

For this package only 1–2 are possible future experimental scope. Items 3–4, fine-grained population expansion and GAUSE integration are deferred. MPP addresses recurrent weighting; it does not substitute for conditional-compute controls.

### F1 — proposed minimal synthetic go/no-go (NOT authorized until review)

If E/C or the literature/architecture audit provides a concrete mechanism hypothesis, propose **one** small CPU-only study with actual trained or explicitly modeled specialist complementarity and measurable inference costs. It may be justified independently of liquidation data if the scientific question is conditional-computation efficiency, but it must not claim financial advantage from synthetic success.

Candidate hypothesis: an always-available shared expert plus a small routed subset of complementary specialists reduces total measured compute at matched protected forecast quality compared with a dense expert ensemble and budget-matched conventional routing. A separate accuracy hypothesis is allowed only if preregistered as a distinct decision. No large transformer, GPU, 50–100 experts, new model API fees or huge sweep. Start with 4–8 modest experts (including shared) and one predeclared top-K budget (e.g. shared + 1 or 2 specialists); use a small preregistered context/recurrent benchmark and distinct design/primary seeds. Cap episode count/wall time, search candidates and compute before running; request approval of the final bound.

Possible candidate equation, where x contains only available information:

```
s_i(x) = lightweight causal router score for eligible specialist i
S_t = topK(s_i(x_t), eligible specialists)
a_i = exp(s_i)/sum_{j in S_t} exp(s_j)
yhat_t = f_shared(x_t) + sum_{i in S_t} a_i * g_i(x_t)
```

Here `g_i` is a **residual** prediction, trained on causal prequential/out-of-fold residual targets of the shared model. Use a simple normalized shared-plus-specialists mixture as a control if feasible. Do not average incompatible liquidation probabilities, return forecasts and funding costs. Match total capacity, available feature information, active inference budget, training opportunities and search budget in the appropriate comparisons; disclose any unavoidable differences. Do not make a shared/residual candidate succeed by allocating additional parameters/data unavailable to controls. If the shared predictor is absent or no specialist qualifies, specify safe fallback/abstention and keep risk mandatory.

Required controls in a future approved F1 protocol: dense fixed-share and contextual/full information, random/round-robin K, simple past-loss/competence K under same budget, sparse without shared expert, and shared-plus-sparse candidate; include MPP if recurrence is the relevant dense comparison. A small common-signal-plus-complementary-specialist generator and redundant, stationary, rare, abrupt, recurring, irrelevant/remapped-context and missing-expert controls must prevent building an environment that only favors the proposed architecture. Use meaningful measured specialist cost heterogeneity; label artificial cost counters as synthetic and report wall/CPU/memory separately.

**Critical implementation requirement:** routing selects eligible experts before expensive feature/model evaluation. Dense precomputed-forecast masking is an accuracy/weighting simulation, not measured inference savings. Shadow evaluations consume budget. Under actual sparse evaluation only computed experts' forecast losses are observed after maturity; uncomputed losses stay unobserved, not zero or mixture loss presented as truth. A deterministic top-K policy cannot identify unobserved counterfactual losses. If exploration or IPS is used, predeclare stochastic policy, log inclusion propensities, check positivity/support and variance, and use appropriate delayed-feedback controls; no claims of unbiased evaluation without assumptions.

Freeze a meaningful compute-saving/noninferiority or accuracy/compute target, protected performance bounds, context shift tests, cost accounting (router, features, inference, updates, logging and shadow calls), effective sample size and multiplicity before primary execution. Measure cumulative forecast loss, paired MSE and confidence bounds, recovery, utilization and actual inference/training cost; use the same information set for deployable controls. Rare specialists need not be uniformly activated. Any future actual parameter forgetting experiment must compare changing model parameters, not merely routing fixed forecasts. Context confidence fallback is a hypothesis, not permission to tune the rejected memory repeatedly.

**Decision gate:** if no specific unmet problem, meaningful achievable compute trade-off, distinct specialist competence, or informative evaluation design can be justified, defer F1. If the approved single study fails, archive and stop. If it passes, report and request approval for the next step. No direct financial integration or promotion without eligible real-data comparative evidence. Fine-grained specialization, selective retraining, GAUSE-inspired allocation, dynamic populations and higher scale remain future options, not dependencies of Package B.

## 7. Package D — operations and user decision checkpoints

The attached third-party prompt proposed withdrawing Binance access, cancelling the frozen forward schedule and leaving the Hyperliquid collector alone. This document does **not** infer that the user has made those decisions.

- [ ] D1: Report the last verified Binance status, schedule, source locks, missed slots and current limitations. Do not change a schedule, resume a paused job, make new Binance requests or alter standing permissions solely because of this work package. Never attempt VPN/geo-restriction circumvention. If access/eligibility is not established, do not initiate new access. Ask whether the user wants to close/pause the experiment; if separately instructed, preserve journals, record an offline/final checkpoint using existing local evidence, update authorization and schedule status, and stop the named activity without backdating or modifying the calendar. Do not claim a live action succeeded without verification.
- [ ] D2: After B0/B5 feasibility as appropriate, draft a bounded once-daily **prospective** capture plan (not installed). Specify source availability, actual first-observed UTC receipt, content hash, ETag/VersionId, LastModified, requests, size, cumulative charges, disk cap, append-only journal, archive/restore and no raw wallet-level publication. A once-daily download of delayed files yields receipt-time predictions, not same-day state forecasts. If earlier observation is essential, propose a lawfully accessible verified source; no unapproved new collector. Obtain separate authorization for budget, exact schedule and service before activation.
- [ ] D3: Preserve existing Hyperliquid collector configuration, caps and cancelled health automation as documented, subject to actual current user instructions. Do not claim live health or usable flow hours from stale status. Do not activate its frozen three-component model or reduce the 5,000-row requirement. Only existing authorized activity may continue under its existing rules; no new pilot activation in this package.
- [ ] D4: Minimal maintenance only: protect existing evidence, verify local disk/retention constraints and report imminent resource failures. Do not pursue new GS C1–C4 certification, scalable solver or distributed architecture until a separate decision. Routine safety/regression fixes are allowed but must not modify frozen experimental semantics.

## 8. Execution order, checkpoints and definition of done

The intention is a small series of decision-producing tasks, not simultaneous execution of everything in this file.

| Order | Package | Allowed now? | Output / next decision |
|---|---|---|---|
| 1 | A: documentation, governance, artifact policy | Yes, offline | Reviewable PR and concise scope/evidence index; frozen results intact |
| 2 | E: existing-expert diagnostic | Yes, offline after A | Diagnose information and redundancy; no new fit/test |
| 2 | C: one MPP comparison | Yes, after A and preregistered protocol | Comparator result and close/hold decision; no repeated follow-up |
| 2 | B−1: public-source and cost feasibility | Yes, public documentation/free bounded planning | Availability assessment, exact acquisition request; no billable operation |
| 2 | D: operational status and proposed actions | Report/design only | User decides whether to pause/close/approve collection |
| 3 | B0/B1/B2: approved inventory, sample and timing | Only after explicit paid-access/budget approval for any billable actions | Source coverage, cost, timing evidence; stop if blocked |
| 4 | B3/B4/B5: larger design-only acquisition and calibration | Only after feasible sample/timing/power and updated budget approval | Dataset-specific gate; stop or draft protocol |
| 5 | B6: liquidation predictive protocol | Draft only | Human checkpoint before held-out outcomes |
| 5 | F0: bounded MoE design | Design only; informed by E/C | One optional synthetic go/no-go proposal or documented deferral |
| Later | F1, any test/portfolio/scale expansion, capture activation | Separate explicit authorization required | Independent preregistered result; no automatic promotion |

Package C's protocol/code should be published before primary execution, but its once-only offline run is authorized by this work package subject to its bounds. No additional synthetic sweeps unless explicitly requested. Package E and free feasibility may proceed without waiting for AWS. A failure or block does not authorize tasks from the deferred list. Do not change this order to optimize for number of tasks completed.

### Per-package report (concise, evidence linked)

Return about 40 lines maximum per package, excluding linked reports:

1. Scope, exact commit/PR and run IDs; what was actually completed, what is proposed only.
2. Test/CI results and immutable-source preservation; known legacy failures or issues.
3. Primary comparison, uncertainty, effective sample size/power, relevant resource and data-quality metrics, and decision.
4. All gate results (PASS/FAIL/INCONCLUSIVE/DEFERRED), limitations, negative findings, blocked dependencies and approved follow-up.
5. Requests/bytes/estimated cost and actual charge if independently available (do not imply billing is settled); storage growth and any user action needed.
6. Source/model/data/protocol hashes, reproducibility instructions and independent-review status. Do not claim independently replicated solely from same-agent checks.
7. Next package or a single precise approval question. No background changes or automatic restart of a closed experiment.

**Final checkpoint for this work package:** A complete, E complete or evidence-limited, C completed once or formally underpowered/blocked, B feasibility decision with a justified acquisition/test request or explicit stop, F0 design/defer decision, D status only unless independently authorized. Preserve all open V2.2 tasks and frozen evidence. No obligation to promote anything. A useful negative result or an identified point-in-time data blocker is legitimate progress.

## 9. Long-term objective after this checkpoint

Do not confuse the near-term research focus with the final architecture. The six-domain target, joint portfolio optimizer, independent risk/ledger, optional adaptive specialist population, prospective evaluation and measured scaling remain the canonical ambition. We will integrate only supported modules, advance them in dependency order, and maintain the current simple offline reference. A well-designed liquidation risk model could be a valuable contribution even if the trading-direction hypothesis fails. An independently supported resource-efficient MoE could become a valuable algorithmic contribution even if liquidation data are blocked. Neither success is assumed or required to justify the other. Return to the user with evidence before advancing the next major research package.
