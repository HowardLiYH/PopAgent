# PopAgent — next bounded work package: cross-asset feasibility and expert specialization

**Purpose:** Send this entire Markdown document to Codex. Update documentation first, then execute the authorized bounded feasibility work.  
**Reference checkpoint:** `main` at `8b82dcba7389be78bfe9849480891fbe72503ea5`, published 2026-12-01 04:47 UTC. Reconcile with the actual latest commit before acting.  
**Canonical long-term plan:** `docs/v2/MASTER_ROADMAP.md` (V2.2).  
**Scope:** Research and simulation only. This prompt is not authority to trade, spend money, create accounts, change running jobs, or open a sealed confirmation window.

## 0. Executive decision

Preserve our full ambitious PopAgent architecture, but make the next research cycle informative and bounded. The immediate task is **cross-asset data and expert feasibility**, not another portfolio or weighting experiment on the same four crypto experts. US equity-, ETF-, index-, precious-metal- and eventually energy-linked perpetual derivatives are candidate additions, not assumed listings or guaranteed sources of alpha.

We will investigate whether heterogeneous markets supply genuinely complementary information and specialization opportunities. This is a new hypothesis. It is not a claim that expanding the universe solves the negative M4/M5/M7 findings. Keep liquidation-source clarification as a small independent feasibility task. Keep DeepSeekMoE-inspired shared/residual specialists and true sparse routing in design-only status until justified by evidence and separately approved.

This document supersedes the immediate priority order in the completed December 1 bounded package and older review follow-up. It does **not** supersede the canonical 126-task master roadmap, historical evidence, source locks, or existing authorizations. Do not mechanically execute the earlier Claude scope-reset prompt: its `6fcb16c` reference predates completion of Packages A–F0. Do not redo completed work.

## 1. Reconcile actual progress before execution

Verify latest `main`, CI and the reports below. Report differences from this checkpoint rather than assuming it is still latest. If any new task is already completed, validate its evidence and skip duplication.

| Work / source | Established checkpoint | Decision for this package |
|---|---|---|
| [Final checkpoint](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/WORK_PACKAGE_CHECKPOINT_20261201.md) | Packages A, E, C, B−1, D and F0 reached their authorized endpoints. 66/126 master tasks validated; 163 V2 offline tests reported passing. | Reconcile; do not rerun these packages. |
| [Expert quality](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/EXPERT_QUALITY_DIAGNOSTIC.md) | None of the 24 individual expert/asset/year MSE intervals lies wholly below the zero-return control. Highly correlated Ridge forecasts; residual correlation partly reflects a common realized target. | No new weighting or portfolio efficacy study on these forecasts; do not infer that every possible ensemble fails. |
| [M4 hierarchy](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/M4_HIERARCHY_ABLATION.md) and [M7 long utility](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/M7_LONG_UTILITY_REPORT.md) | Original hierarchy failed synthetic promotion and 0/8 longer financial continuation contrasts; 54 portfolio trials completed. | Close the tested candidate and experiment family; preserve original controls. |
| [M5 resource follow-up](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/M5_MEMORY_RESOURCE_REPORT.md) | 17.14% faster equivalent implementation, but discounted-control CPU and remapped-context protection failed. | No further tuning of this candidate. |
| [MPP report](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/M5_MPP_REPORT.md) | MPP implemented and validated. Design ran 384 cases; conservative marginal powers 10.4%/12.4%, below the frozen 90% each. Primary not run, inconclusive. | Retain MPP baseline; preserve primary seeds 9400–9411. No automatic sample expansion or claim that MPP won the unrun primary. |
| [Liquidation feasibility](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/L_LIQUIDATION_FEASIBILITY_FULL.md) | Seven sparse free design dates, zero consecutive pairs; original-version availability and continuous mark/OI unresolved. | Source clarification only; no requester-pays acquisition. |
| [MoE design](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/MOE_RESEARCH_PLAN.md) | F0 complete, F1 deferred. Existing experts neither demonstrate robust skill nor justify router overhead. | Extend design for heterogeneous markets; no MoE implementation or training yet. |
| [Operations](https://github.com/HowardLiYH/PopAgent/blob/8b82dcba7389be78bfe9849480891fbe72503ea5/docs/v2/BINANCE_PAPER_READINESS_20261201.md) | Existing Binance paper runner and Hyperliquid collector separately governed; successful access/refresh does not prove continuous operation or predictions. | Preserve latest explicit user instructions and independently frozen pilots. |

Preserve the compact evidence index, artifact policy and reproducibility package already implemented. A separate human/independent scientific reproduction is still outstanding; same-agent tests and audits do not satisfy it.

## 2. Scope and authorization matrix

Use `XA` work-package IDs so they cannot be confused with existing `G0`–`G9` acceptance gates, `GX`, `GS`, or the existing 126 canonical task IDs.

| Workstream | Current permission | Continuation rule |
|---|---|---|
| XA0 documentation and status reconciliation | EXECUTE | Evidence and links checked; no historical rewriting. |
| XA1 public market catalog | EXECUTE, bounded and read-only | Verify instrument identities, access and source provenance. |
| XA2 historical-data feasibility | EXECUTE, bounded metadata/design-only samples | No reserved outcomes or efficacy comparison; stop at unknown source/timing/cost. |
| XA3 instrument-aware infrastructure | DESIGN ONLY | Separate implementation approval after XA1–2. |
| XA4 financial expert studies | DESIGN ONLY | Distinct eligible signal/target, power and protocol; separate approval. |
| XA5 scalable N-asset optimizer and multi-account state | DESIGN ONLY | Demonstrated need, validated contracts and independent reference tests; separate approval. |
| XA6 shared-specialist/sparse MoE | DESIGN ONLY, F1 stays deferred | Distinct complementary experts and/or a justified conditional-compute question, powered protocol and approval. |
| XA7 integrated evaluation and prospective operation | DEFERRED / LOCKED | Eligible components, hard engineering gates, fresh confirmation authorization. |
| Liquidation source clarification | EXECUTE public documentary review only | Provider sample request drafted, not sent; paid/sample acquisition or new capture requires approval. |
| M4/M5 retuning, MPP primary, repeated M7 efficacy, new GS capacity tiers | STOP / DEFER | Do not run under this prompt. |

Hard limits:

- Preserve all prior code/config/report/source-lock and evidence hashes where frozen. No destructive migrations, force pushes, deletion of losing trials, or retrospective changes to gates. No modification of existing model settings, source locks, missed slots, schedules or calendars.
- No requester-pays LIST/HEAD/GET, paid data, new accounts, credentials, signing or order endpoints. No circumvention of geographic, platform or legal access restrictions. Separate public documentation access from permission to use an API and from eligibility to trade. A successful HTTP response is not eligibility evidence.
- Existing approved operational instructions remain in force. Do not interpret Claude's quoted withdrawal as a new user authorization change. Do not activate the Hyperliquid three-forecast candidate, weaken its 5,000 usable matched-row gate, or recreate its cancelled health schedule.
- For this proposed new feasibility batch, use existing local/public evidence first; at most 25 additional lawful public metadata/design-sample API requests total, 50 MB total received payload, $0 external charge, and 45 minutes elapsed per execution phase, or the stricter existing repository/user limits. Count retries; no uncontrolled pagination or recurring capture. Log endpoints, times, response sizes, content hashes and limits. Stop on unknown charge, authorization, licensing or holdout status. Ordinary documentation lookup is not market-payload acquisition; record separately when measurable. If meaningful coverage cannot be determined within these limits, report unknowns rather than increase the budget.
- Keep January–March 2027 V2 confirmation reservation untouched and disabled. No fresh-market outcome inspection for efficacy in XA0–XA2. Any new instrument sample must be specifically designated schema/engineering/design data and not overlap a sealed reservation. Preserve a later independent confirmation possibility. Do not infer that a newly listed asset is automatically an untouched test if its outcomes have already been inspected.
- Respect `AGENTS.md`, the existing artifact policy (new artifacts <=1 MB/file and <=5 MB/run in Git, decimal units), and stricter operational restrictions. Do not upload large archives without explicit permission and redistribution rights. Raw market samples stay local where required. No wallet-level rows, secrets or personal identifiers in public artifacts.

## 3. XA0 — documentation first

Read `AGENTS.md`, README, `docs/v2/MASTER_ROADMAP.md`, `PROGRESS.md`, `GATES.md`, `EVIDENCE.md`, `SCOPE_DECISION_20261201.md`, `WORK_PACKAGE_CHECKPOINT_20261201.md`, `MOE_RESEARCH_PLAN.md`, `ARTIFACT_POLICY.md`, and the current confirmation reservation.

- [ ] XA00 Record exact current commit, PR status, CI receipt, baseline test count, existing operation status (dated, not live inference) and protected files.
- [ ] XA01 Create `docs/v2/CROSS_ASSET_WORK_PACKAGE.md` with this package's scope, IDs, dependencies, stop rules, evidence and authorization boundaries.
- [ ] XA02 Update README's current focus and link the new package and supporting documents. Retain concise evidence summary and architecture link; do not replace the README with a new thousand-line specification.
- [ ] XA03 Add an explicitly versioned cross-asset roadmap extension (e.g. `docs/v2/CROSS_ASSET_ROADMAP.md`) mapping XA tasks to D0/M6/M7/GX/GS/M8/M9 without changing the existing master text or denominator. Expanded asset coverage is an explicit long-term objective, not a mandatory number of instruments.
- [ ] XA04 Update status references in `PROGRESS.md` and `GATES.md` only where supported. Preserve prior no-promotion decisions; design-only deliverables do not validate implementation tasks.
- [ ] XA05 Verify links, artifact budgets, Markdown, frozen hashes, current V2/pilot checks and known legacy failure status. Commit documentation as a separate reviewable change under existing repository instructions.

**XA0 gate:** no old result, protocol, protected hash, calendar or authorization changed; documentation agrees with observed evidence; tests and scoped checks pass or existing failures are disclosed. Stop on regression.

## 4. XA1 — verified cross-asset universe (actual read-only task)

### 4.1 Candidate universe, not assumed contracts

| Asset class | Candidate references | Purpose |
|---|---|---|
| Crypto | BTC, ETH, SOL | Retain existing reference and common research infrastructure. |
| Precious metals | Gold, silver | Non-crypto macro/industrial exposures. |
| US single equities | NVDA first candidate; AAPL, MSFT, TSLA, AMD as possible later candidates | Earnings, sector, stock-specific and corporate-action behavior. |
| US equity ETFs | SPY, QQQ, optional sector/commodity ETFs such as GDX | ETF-specific structure, flows and reference-price behavior. |
| Equity indices | S&P 500 exposure, deployer-specific technology index | Broad systematic exposures; not interchangeable with ETF shares. |
| Energy | WTI, Brent, natural gas where supported | Later commodity carry, roll/reference and supply mechanisms. |

A stock-linked perp is not a stock, a gold-linked perp is not physical gold, and an ETF-linked perp does not automatically confer ETF ownership or distributions. Perpetual derivatives are not calls or puts. Distinguish executable perpetual products, reference underlyings and additional options datasets. Do not assume any specific ticker or current availability from this proposal.

### 4.2 Source discovery

Use official exchange and deployer docs as primary evidence, current at execution time. Useful entry points (verify live URL and scope):

- Binance developer USDⓈ-M futures docs: https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Exchange-Information ; official TradFi product announcements and current contract specification pages. Verify which product family and metadata endpoint actually covers each candidate, rather than assume all symbols are in a single API.
- Hyperliquid info endpoint and HIP-3: https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint and https://hyperliquid.gitbook.io/hyperliquid-docs/hyperliquid-improvement-proposals-hips/hip-3-builder-deployed-perpetuals ; official deployer documentation (e.g. trade.xyz). Discover namespaces using documented `perpDexs`, `meta` and `metaAndAssetCtxs` semantics if access is lawful and already permitted. Do not assume the native crypto universe includes builder-deployed perps.

If documentation redirects, conflicts or is inaccessible, record the problem and seek an authoritative source; no guessing endpoints, bypasses or alternate access routes to defeat restrictions.

- [ ] XA10 Identify documented product families, legally accessible metadata, source dates and access limitations.
- [ ] XA11 Build a compact versioned instrument catalog. Use the canonical identity `(venue, deployer_or_market, native_instrument_id, metadata_version)`, separate from underlying economic identity; record aliases explicitly. Do not treat two venues' contracts as interchangeable.
- [ ] XA12 For each candidate record the following fields, with explicit `unknown` and evidence URL/timestamp: asset class, exact reference/security/index, contract type, active/listed/delisted status, observed listing date, units and multiplier, tick/lot/minimum, quote/settlement/collateral currency, margin mode and account boundary, funding interval/formula/reference, index/oracle and mark rules, reference/trading sessions, corporate-action/roll treatment, current liquidity/OI and available historical sources. Distinguish point-in-time evidence from current metadata; never use today's instrument eligibility as a past universe.
- [ ] XA13 Separate spot, ETF, stock, index, futures and perp references. A proprietary technology index is not automatically QQQ or the licensed Nasdaq-100; SPY is not the cash S&P 500 index. For gold/silver/oil identify whether the reference is spot, front-month futures, a continuous series or another index and its roll/adjustment rules.
- [ ] XA14 Record per-source access terms, licensing/redistribution and regional/venue restrictions; identify unknowns. No assertion that the user is eligible to trade. Do not request private account state or credentials.
- [ ] XA15 Rank research eligibility by data quality, documented history, liquidity and economic diversity, NOT observed historical returns. Keep all rejected/unknown candidates with reasons.

**Deliverables:** `docs/v2/CROSS_ASSET_UNIVERSE.md`, compact `artifacts/v2/xa-universe-001/catalog.json`, schema/receipt manifest. Separate VERIFIED / UNVERIFIED / NOT AVAILABLE / RESTRICTED status. A catalog row is not a data-readiness or strategy gate pass.

**XA1 gate:** at least one verified candidate in each feasible class of crypto, precious metals and US equity/ETF/index exposure, with reference, contract identity, settlement and oracle semantics either known or clearly blocking that instrument. Do not force a five-asset panel if data/access fail. A valid negative inventory is a completed feasibility result, not an accepted universe.

## 5. XA2 — point-in-time data feasibility (actual bounded task)

Use existing cached material and source metadata first. No new model fitting or efficacy study. If a small new sample is necessary and allowed by Section 2, limit it to declared schema validation dates; record dates and do not calculate candidate returns/skill to select the universe.

### 5.1 Data matrix

- [ ] XA20 For each contract audit native perpetual OHLCV, trades, continuous mark and oracle/reference prices, funding history with settlement references, OI, L2/depth where available, listing metadata and historical fee/margin rules. Include source/version, dates verified, sampling frequency, bytes, gaps, duplicates, coverage, raw vs usable rows, availability semantics, licensing, estimated cost and retention.
- [ ] XA21 Separately audit underlying cash equity/ETF/index/commodity reference data, session calendar, split/dividend/ETF distribution and index methodology, futures expiry/roll metadata, and public macro release-time data where relevant. Do not treat any candidate feed as approved or free until verified.
- [ ] XA22 Distinguish observed receipt, source publication/availability, economic event and processing/decision timestamps. Version corrected/revised values. Historical simulated availability assumptions must be conservative, documented and stress-tested later. No joining a later-published observation into an earlier decision.
- [ ] XA23 Determine whether a genuine **native-perpetual** historical replay is feasible. Do not synthesize pre-listing derivative prices, use underlying cash close as a perpetual fill/mark, or infer historical funding from current rates. Longer underlying data can support a separate underlying forecasting study, clearly labeled as such, not an executable derivative backtest.
- [ ] XA24 Audit reference-market hours versus actual perp trading hours per product. Record regular/extended sessions, weekends, DST, holidays, overnight futures maintenance, halted/stale oracle regimes and reopen gaps. Do not forward-fill a closed-market quote as fresh. Record oracle age and reference-market session as causal state.
- [ ] XA25 Assess listing survivorship, delistings, contract specification changes, missing/zero distinctions, cross-currency units and overlapping labels. Estimate feasible independent time blocks/event counts without reading protected outcomes. Data points across instruments on the same date are dependent. Power cannot be certified from raw rows alone.
- [ ] XA26 Propose a primary small universe of BTC + gold + silver + one liquid US equity (NVDA only if eligible) + one broad equity ETF-linked contract (SPY or QQQ only if eligible; explicitly labeled index-linked fallback if no eligible ETF contract). If both equity and ETF are available, retain them as distinct product types. Record why each admitted/excluded. Do not choose based on PnL or convenient results. Keep separate source-specific coverage and matched-window coverage; avoid forcing all future studies to the shortest common history.
- [ ] XA27 Classify each source/instrument/intended use: READY FOR SPECIFIED ENGINEERING USE, PARTIAL, BLOCKED, DEFERRED, or UNKNOWN. Distinguish ready for metadata/schema work from ready for predictive or financial evaluation. Identify minimum additional sample, date range, provider question, estimated cost and approval needed. No actual purchase or recurring collection.

**Deliverables:** `docs/v2/CROSS_ASSET_DATA_FEASIBILITY.md`, compact coverage matrix and candidate panel configuration (not runnable efficacy config). Include receipt hashes and source URLs. Report exact native instrument IDs only when verified. Record observed facts vs proposed thresholds and missing data.

**XA2 gate:** a distinct feasible scientific question can be specified with appropriate native/reference data, causal timing, sufficient potential independent observations, and legally usable data. If not, recommend a narrower design or source clarification; no model/portfolio expansion. Different questions may have different readiness decisions. Do not mark the parent GD/G6/G7 gates passed solely because this audit finishes.

## 6. XA3 — future instrument-aware infrastructure (design only)

Inspect current V2 `contracts.py`, `joint.py`, `portfolio.py`, `ledger.py`, `execution.py`, `replay.py`, `timing.py`, and metadata/guard modules. At the reference checkpoint, `InstrumentKey` is fairly generic, while `joint.py` requires exactly three distinct instruments, uses a USDT default and a conservative supplied-rule 1x cross-margin envelope; `portfolio.py` explicitly uses a three-asset exhaustive grid. Reconfirm actual code before documenting limitations.

- [ ] XA30 Write `docs/v2/CROSS_ASSET_ARCHITECTURE.md` describing additive adapters and interfaces for N assets, metadata versions, source namespaces, economic reference identity, multiple currencies and separate margin accounts. Avoid rewriting the validated core or touching frozen studies.
- [ ] XA31 Design separate market session, mark/oracle, reference age and availability contracts. Specify corporate actions, split price/quantity transformations, distributions (only if contract rules provide them), commodity contract rolls, halts, data gaps and funding settlement. Do not assume the economic underlying and perp follow identical adjustment rules.
- [ ] XA32 Design per-venue/deployer/settlement/margin-account ledgers and an aggregate reporting-currency valuation view. A centralized portfolio can coordinate economic exposure but cannot pool collateral across venues or margin silos without documented actual support. Missing/stale FX blocks affected new risk; conversion is not a free collateral transfer.
- [ ] XA33 Specify independent account-level and portfolio-wide constraints, collateral reservations, pending orders, conservative execution and funding, stale/unknown-state failure handling. Preserve deterministic single-writer semantics. Avoid reusing crypto margin or liquidation approximations for traditional-linked products without validation.
- [ ] XA34 Specify golden fixtures: different funding clocks/signs; same symbol across deployers; listing boundary; equity split and dividend according to contract rules; reference-market closed/holiday/DST; stale oracle/reopen; commodity reference roll; different settlement/collateral currencies; separate margin pools; rejected admission; duplicate fill and restart. Include expected invariants and no-future-mutation checks.

**Design gate:** an implementable module map, explicit unsupported assumptions and fixtures with independently calculable expected results. No runtime changes or real-market efficacy runs in XA3 under this prompt. Only write the plan after actual XA1–2 evidence; any implementation requires new approval.

## 7. XA4 — future expert research: targets and statistical discipline (design only)

Prioritize economically justified questions rather than a large feature search. First select one primary question per study using available data and a defensible decision that its result changes.

| Candidate question | Comparable baseline | Candidate addition | Target/metric |
|---|---|---|---|
| Does cross-asset/session information improve risk prediction? | Past-only EWMA/HAR-style volatility | Causal asset-class/session, market and macro context | Realized variance, QLIKE; quantile risk separately with pinball/calibration |
| Does observed perp/reference divergence predict basis changes? | Persistence/zero change or simple mean reversion | Freshness-aware basis, funding, OI or session state | Defined future basis change or convergence; explicit units and horizon |
| Is mean-return predictability improved by new information? | Zero return, past-only conventional linear model | One justified feature group, same model class | MSE/MAE and paired uncertainty; downstream utility separate |
| Do open/closed reference states affect liquidity/price discovery? | Time-of-week/session-only controls | Eligible microstructure/oracle-age features | Spread, price impact, reopening/basis events; no causal claim without identification |

- [ ] XA40 Propose first one or two bounded studies in `docs/v2/CROSS_ASSET_EXPERT_PROTOCOL_DRAFT.md`. Risk/volatility may be the first target if data support it; weak mean-return MSE does not imply that risk forecasts cannot be useful. Do not treat a risk gain as evidence of directional alpha. The above are candidate hypotheses, not an instruction to execute all four.
- [ ] XA41 For each primary target freeze information set, available time, outcome start/end, maturity, baseline, loss, eligible universe, fitting and refit budgets, chronological development/validation and independent confirmation rules, missing-data masks, meaningful effect size, search budget, error control and single decision. Funding cash flow, expected returns, volatility and event probabilities need separate contracts. Underlying-reference studies and tradable perp studies remain separate.
- [ ] XA42 Use train-only scaling and past-only refits, chronological folds, purging overlapping labels and embargo where needed. Compare one model with/without new features before learning how to weight many models. Include simple asset-specific and pooled/asset-indicator controls where relevant; match information, capacity and compute. Diagnose forecast diversity, residual correlation (with common-target caution), conditional competence and incremental value.
- [ ] XA43 Require dependence-aware precision planning using design-window variance only, meaningful effect relative to a predeclared threshold, target power (normally >=80% for the full decision), effective time/event clusters and sensitivity to block length/drift. Use Holm for declared families of multiple primary tests when appropriate, or a justified conjunctive/intersection-union rule for required protections. Do not use the largest historical effect as a universal stop criterion; do not invent power from counts or change thresholds after outcomes. If informative design is infeasible under budget, stop as underpowered/inconclusive.
- [ ] XA44 Record promotion rules independently of engineering. Directional efficacy claims require eligible out-of-sample evidence against strong baselines. A defensive risk/volatility claim requires its own proper-score/risk comparison, not necessarily improved directional MSE. Portfolio utility experiments require a defensible forecast/risk premise and a separate protocol; engineering tests are not subject to alpha gates.

**XA4 gate:** protocol draft and independent confirmation plan reviewed before any candidate fitting/efficacy execution. No held-out outcomes opened under this prompt. Failed/inconclusive findings remain valid evidence; no automatic feature search or tuning.

## 8. XA5 — scalable portfolio design (not an implementation authorization)

Retain the exact existing three-asset grid and frozen accounting reference. Prepare a proposed separate N-asset solver interface for when a new research question genuinely requires it. A synthetic engineering proof does not establish financial advantage or real exchange margin fidelity.

For compatible expected return vector `mu`, funding cost vector `f`, PSD covariance `Sigma`, prior signed weights `w_prev` and transaction cost `C`, a baseline objective is:

```math
\max_w\ (\mu-f)^\top w - \frac{\lambda}{2}w^\top\Sigma w - C(w-w_{\rm prev}).
```

Specify convex gross/net, per-asset, sector/asset-class, turnover, liquidity and stress constraints plus conservative account-specific collateral constraints. Use a convex solver only where the formulation is actually convex. Compare against independent small analytical cases and feasible grid objectives under identical assumptions; validate solver status, tolerances and rounded quantities independently. A solver result is never an authorization. Define safe fallback on stale/invalid state or infeasibility; no new risk and no blind flattening.

- [ ] XA50 Design a separate module/ADR, objective/constraint contracts, solver reference tests and capacity measurements for 1, 3 and the first justified larger panel. Keep account-level margin independent of aggregate risk. Generalized optimization alone is not multi-asset runtime acceptance.
- [ ] XA51 Plan bounded local profiling (actual decision workload, memory, latency, replay equivalence, recovery), only later C0/C1 certification after approval; no Kubernetes/Kafka/distributed service or C2–C4 workload expansion now.

**XA5 gate:** documented necessity and testable design, then stop. No optimizer rewrite, full-scale benchmark or new backtest here.

## 9. XA6 — MoE / shared-specialist research extension (design only)

Preserve existing `MOE_RESEARCH_PLAN.md` and F1 deferral. Add a concise cross-asset extension. Prior work includes Jacobs et al. (1991), Shazeer et al. (2017), Dai et al. [DeepSeekMoE](https://aclanthology.org/2024.acl-long.70/), Li et al. [Theory on Mixture-of-Experts in Continual Learning](https://arxiv.org/abs/2406.16437), and Bousquet & Warmuth [MPP](https://www.jmlr.org/papers/v3/bousquet02b.html). Reuse verified F0 literature map. Do not claim novelty for standard sparse routing/shared experts or transfer guarantees to financial markets.

Proposed long-term organization is two-dimensional: asset-class specialization (crypto, equity, ETF/index, metals, energy) and information-domain specialization (price, positioning, microstructure, liquidation, options/hedging, cross-market). These are metadata and potential inductive biases, **not** a Cartesian-product quota of experts. Preserve the six information domains and allow unsupported domains to remain disabled.

- [ ] XA60 Identify a feasible later question about shared information or specialist transfer. Compare independent asset-specific models; pooled model; pooled model with asset-class indicators; dense shared+specialist; sparse shared+specialist under comparable information, parameters, training/search budget and inference budget. Separate asset-class diversification from algorithmic skill.
- [ ] XA61 For a shared/residual model, define `yhat_a(t) = f_shared(x_a(t)) + g_selected(x_a(t))` for a compatible target on asset a. Train specialist residuals against genuinely past-only/prequential shared predictions; no in-sample leakage. A shared expert does not imply one identical return forecast for all assets. Compare pooled shared-only and matched-capacity controls.
- [ ] XA62 Require actual pre-inference routing: causal cheap router and eligibility masks select specialists before expensive feature computation and model calls. Precomputed forecasts masked afterward are not measured conditional computation. Count all router, shared, shadow, feature, learning and evidence costs. Sparse controls get the same observation budget; full-information controls must be labeled as such. Uncomputed losses are unobserved; no mixture-loss proxy as purported actual feedback. Stochastic exploration/IPS needs logged inclusion probabilities, support and variance controls.
- [ ] XA63 If a future protocol concerns continual learning, distinguish selection forgetting, actual parameter forgetting and population removal. Compare ordinary refits/replay, fixed-share, MPP where recurrence is relevant, global fallback, and protected-regime metrics. Test noisy/irrelevant/remapped context and rare specialists. Do not reopen rejected M4/M5 candidates or automatically run MPP primary.
- [ ] XA64 Require evidence of complementary information for specialization/transfer research; actual inference or training costs for a resource-saving claim. A distinct accuracy/transfer hypothesis may justify studying shared specialization even when inference is cheap, but a CPU-saving hypothesis requires a measured workload. Freeze one objective and protection margins before primary outcomes. No large neural networks, GPU/cloud spend, GAUSE dependency, broad top-K sweep or dynamic population management under this prompt.

**XA6 gate:** design with a justified scientific question, controls and data/compute prerequisites. No F1 implementation or execution. Ask user to approve a distinct future protocol only after evidence supports it.

## 10. Liquidation feasibility clarification (parallel, bounded)

Do not repeat the finished B−1 audit or buy the full Reservoir archive. Check whether new authoritative public information or a free provider metadata sample could resolve the existing blockers. Use `L_LIQUIDATION_FEASIBILITY_FULL.md` and `RESERVOIR_ACQUISITION_PLAN.md` as references.

- [ ] Clarify original snapshot block/economic timestamp, exact object/version lineage (including later regeneration), first usable publication evidence and revisions. Matching notional/size to mark/oracle may help identify event time, but cannot establish availability time. Never set prediction cutoff to snapshot time + arbitrary hour if actual source was unavailable then.
- [ ] Clarify compatible continuous mark/OI history, forced-close labels including fragmentation/backstop/ADL, and coverage. Do not replace marks with trade OHLCV or event-only liquidation marks.
- [ ] Draft concise provider questions (do not send on user's behalf): original per-object publication/version records, example metadata, licensed free sample, mark/OI resolution/units, availability semantics and source cost. Explicitly distinguish economic-time retrospective calibration from receipt-time tradable forecasts. No market-effect or manipulation claims.
- [ ] State whether the next authorized step would be free metadata clarification, a separately approved bounded paid sample, or future prospective receipt-time capture; no requests that incur charges and no new capture jobs. If no new evidence, maintain BLOCKED rather than perform redundant work. Source-specific budget alerts are not hard caps.

## 11. Future integrated roadmap (conditional only)

| Milestone | Required before proceeding | Deliverable |
|---|---|---|
| XA0–XA2 (now) | Current instructions and existing free-data limits | Reconciled documentation, verified catalog, data feasibility, proposed eligible panel and decision. |
| XA3 implementation | Explicit approval and eligible instrument scope | Golden instrument/calendar/ledger fixtures and adapters. |
| XA4 exploratory study | Separate frozen, informative protocol, eligible data, approved design | One focused cross-asset prediction/risk comparison, no premature alpha claim. |
| XA5 implementation | Genuine N-asset need; XA3 contracts/fixtures | Scalable solver and separate-account risk with independent reference checks. |
| XA6 F1 | New justified hypothesis, matched budgets, adequate sample, explicit approval | Small shared-specialist/sparse routing experiment; no automatic promotion. |
| XA7 | Relevant hard and scientific gates, eligibility, unused confirmation protocol and approval | Joint portfolio research, ablations and eventual frozen shadow validation. |

Indicative expansion: existing BTC/ETH/SOL baseline → five-reference feasibility panel → 8–12 eligible instruments → 20–30 if evidence/compute justify → optional 50+ capacity. These are planning targets only; not deployment or minimum expert quotas. A smaller system with useful forecasts and audited risk is preferable to a larger unsupported system.

## 12. Execution order, outputs and stop

1. Execute XA0 and verify/commit documentation first. Reconcile completed work instead of restarting A–F0.
2. Execute XA1 (inventory) then XA2 (feasibility) within free, lawful and bounded limits. Source clarification can proceed independently using documentation only.
3. Write concise XA3–XA6 and XA7 conditional plans based on the actual feasibility findings. Do not implement them. If the feasibility is blocked, identify the exact missing prerequisite and alternative design-only paths; do not substitute another speculative efficacy experiment.
4. Verify source links, manifests, protected evidence hashes, archive budgets, offline tests/lint/CI and known baseline limitations. Use small reviewable commits under existing merge instructions; do not change branches/worktrees of running pilots or force-push.
5. Publish a final `docs/v2/CROSS_ASSET_CHECKPOINT.md`, update README/progress links and STOP. No new work package begins automatically.

Final report (concise, with links): exact commits/PRs; task IDs and gate decisions; catalog counts by eligible/unknown/restricted status; verified native instruments and economic references; source/data coverage and missing fields; proposed panel and first scientifically informative question; independent sample/power feasibility or unknown; requests/bytes/cost/time; tests/CI; what was not executed; blockers; and the single next approval or provider clarification required. Report negative findings without implying project abandonment or scientific promotion.

**Success:** we learn whether PopAgent can responsibly broaden beyond crypto and whether those markets create a defensible opportunity for genuinely complementary experts. Success is not measured by the number of new tickers, more task checkmarks, a speculative MoE architecture, or additional backtests on already rejected signals. Keep V2.2's ambitious final architecture while making the next decision evidence-driven.
