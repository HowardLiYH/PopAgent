# PopAgent repository workflow

- Use [docs/v2/MASTER_ROADMAP.md](docs/v2/MASTER_ROADMAP.md) as the implementation specification and [docs/v2/PROGRESS.md](docs/v2/PROGRESS.md) as the live task checklist. Read the relevant task and gate before an implementation stage.
- At each completed authorized stage, update task checkboxes, evidence and gate decisions; update the root README milestone checklist when its status changes. Check a box only after its scoped acceptance evidence exists. Keep software validation, data readiness and scientific promotion separate. Publish reviewable stages to GitHub under the user's standing instruction.
- Preserve frozen pilot protocols, source locks, raw evidence and reports. Record new experiments with distinct IDs. Keep unrelated working changes intact; documentation changes do not authorize PR merges, new services, collectors, schedules, purchases or orders.
- **Binance permission gate:** wait for the user's explicit permission before any Binance network access, connectivity test, VPN-dependent request or Binance automation resume. The user will arrange the VPN. Connectivity alone is not authorization. Local cached Binance files may be inspected without network access; independent Hyperliquid and local research can proceed within their authorized scope.

- **Current authorization update (2026-11-30):** The user explicitly permitted Binance access and then directed all previously blocked work to continue. Public probes succeeded. This supersedes the waiting requirement for the current authorized work; retain read-only/no-order boundaries, frozen settings/calendars and evidence. The deleted Hyperliquid health schedule must not be recreated.

- **Integration authorization update (2026-12-01):** The user explicitly directed merging all current implementation PRs into main without requiring personal PR review. PRs #4–#9 were consolidated and merged. Keep completed authorized stages on main, with evidence/checklist updates; do not reintroduce a personal-review approval gate. Frozen-pilot, no-order and scientific acceptance boundaries remain in force.

## Reconciled bounded package (explicitly adopted by the user)

- Follow [scope](docs/v2/SCOPE_DECISION_20261201.md) and the separate [package checklist](docs/v2/WORK_PACKAGE_20261201.md): A first; bounded E/C/B−1/D; F0 design only. Older “Next” notes do not authorize deferred work. Keep the 126 master task IDs and original evidence unchanged. Use a reviewable package branch/PR and merge after scoped checks under standing authorization.
- Close tested M4/M7 and M5 variants for this cycle. C is one preregistered MPP comparator, not new memory tuning. E uses immutable inspected forecasts only. No new efficacy portfolio, feature search, speculative scaling or MoE implementation.
- Before any primary study declare the decision, target, comparator, information/search budgets, SESOI, direction, dependence-aware precision/power (normally 80% where meaningful), multiplicity, protected conditions, cost and stopping rule. Estimate planning variability only on development evidence. If uninformative, defer before accessing the primary sample; no post-result expansion.
- Use prespecified familywise correction for a superiority family; use appropriate intersection-union logic for all-must-pass promotion/protection. Do not mechanically adjust every diagnostic or select a post-hoc winner. Preserve negative and inconclusive results; reopen only a substantially new, explicitly approved hypothesis.
- Financial efficacy needs design evidence on its proper forecast/risk/execution target, plus a separate cost/risk-matched protocol. Engineering/no-trade/risk fixtures remain allowed, without profitability claims. Chronology, accounting, independent risk, eligibility, reproducibility and authorized access are hard gates.
- Keep confirmation reservations locked. Freeze models/features/targets, sample, budgets, uncertainty and decisions before explicit human authorization to open a held-out financial sample. Reused outcomes are not untouched; new liquidation studies cannot silently consume the V2 reserve.
- No requester-pays LIST/HEAD/GET, paid access, new collector/schedule/service, operational shutdown, credentials or orders from this package. Existing independently authorized pilots retain their rules. Report operational changes only after separate instruction and verification.
- New research evidence uses `artifacts/v2/<run_id>/` and the [forward-only size/archive policy](docs/v2/ARTIFACT_POLICY.md). Complete larger bundles stay ignored locally with manifests, hashes and restore instructions until publication is specifically approved. Never remove losing trials or critical evidence to meet a budget.

## Cross-asset package and later operational cancellation (December 1, 2026)

- The user adopted [XA scope](docs/v2/CROSS_ASSET_WORK_PACKAGE.md). It supersedes immediate A–F0 priorities: documentation first, then XA1–XA2 free public feasibility and liquidation source clarification; XA3–XA6 design only, XA7 locked. Preserve original reports, code, source locks, master denominator and confirmation/MPP primary reservations.
- All scheduled tasks in this chat were explicitly cancelled after the prior checkpoint. Do not recreate/resume the Binance paper schedule or Hyperliquid health automation, and do not invoke the paper runner as part of XA. This does not revoke the user's separately granted bounded public metadata access. Do not modify the separately running collector.
- The entire XA market-data batch is capped at 25 requests including failures/retries, 50 MB received payload and $0; <=45 elapsed minutes per execution phase. Ordinary documentation access is separate and recorded. No paid access, trading, credentials, new jobs or efficacy study. Current listing/HTTP success is not trading eligibility or historical-universe evidence.
- Publish and merge each checked stage under standing authorization. Stop after the final XA checkpoint; design deliverables do not authorize their implementation.

- **XA closed checkpoint:** [CROSS_ASSET_CHECKPOINT.md](docs/v2/CROSS_ASSET_CHECKPOINT.md) completes the authorized audit/design scope. Fifteen market requests are closed; do not spend unused request budget or start the proposed study/implementation without a new instruction. All original frozen artifacts and no-schedule boundaries remain.

- **New XC authorization (December 1):** The user explicitly authorized [free contract/history clarification](docs/v2/CONTRACT_HISTORY_WORK_PACKAGE.md) for the five Binance candidates and stage-by-stage push/merge. This supersedes XA's stop only for that scope. All schedules stay cancelled; no provider messages, paid access, efficacy run or reserved outcomes. Use a distinct bounded request ledger, not XA's remaining budget.

- **XC closed checkpoint:** [backtest readiness](docs/v2/BACKTEST_READINESS_XC.md) completes contract/history clarification. The 21-request batch is closed. Next panel implementation, source clarification or efficacy study needs a new scoped instruction; do not reuse unused quota or resume schedules.

## XV exploratory authorization (December 1, 2026)

The user explicitly adopted [XV](docs/v2/XV_WORK_PACKAGE.md). It supersedes the XC stop for this bounded implementation/acquisition/exploratory package. Engineering requires deterministic provenance/chronology; exploratory fitting/scoring of eligible native prices is authorized with frozen assumptions and complete reporting. Missing financial settlement or observed historical receipt clocks do not automatically block this retrospective price-only tier. Confirmatory untouched outcomes still need frozen precision/power and explicit approval; financial efficacy is not authorized. Do not demand another checkpoint between XV ordinary stages. Preserve source permissions and stop denied access. No new schedules, collector changes, VPN bypass, paid access, provider messages, orders or reserved outcomes.

- **XV closed checkpoint:** [XV results](docs/v2/XV_VOLATILITY_RESULTS.md) completes the authorized price-only exploratory package. Simple sharing is a lead; extra specialist slopes are not established. Stop after this checkpoint. Future confirmation, spending, new data/model search, financial efficacy or services require new scope. Retain cancelled schedules and untouched reservations.

## XP-R authorization (December 1, 2026)

The user adopted [XP-R](docs/v2/XPR_WORK_PACKAGE.md). Execute XP0–XP7 with frozen
[settings](configs/v2/xpr_frozen.json), additive code and actual bounded exploratory
results. This supersedes XV's stop only within XP-R. Preserve 1,399 protected files;
README/AGENTS/PROGRESS/GATES/EVIDENCE are current-status exceptions. No refit/search,
no new marks/vendor data, no holdout opening, scheduling, collector changes or orders.
Funding-only acquisition has its own fixed request manifest; no retries/redirects.
Proxy contracts must not weaken old mark/oracle guards. Merge each stage after scoped
CI. Close tested V4 increment this cycle. Canonical 66/126 stays unchanged unless an
original gate truly passes. Stop after the XP-R result checkpoint.

- **XP-R closed checkpoint:** [Results and stopping decision](docs/v2/XPR_CHECKPOINT.md) complete XP0–XP7 within their bounded scope. No new acquisition, forecast activation, schedule, confirmation, specialist search or production claim follows automatically. Exact TradFi/full-period funding constraints remain; all original gates and frozen reservations persist.

## Full-pipeline C0–C7 authorization (December 1, 2026)

The owner explicitly adopted [C0–C7](docs/v2/FULL_PIPELINE_EXECUTION.md). This supersedes
the XP stop only for the approved free-data, exploratory and offline engineering scope.
Follow configs/v2/full_envelope.json; commit exact request/protocol manifests before
acquisition/scoring. Preserve all 1,532 protected pre-C files except the five current
status documents. Source rights and denial are hard stops for the affected branch.
Continue independent permitted work, publish/merge after CI, preserve cancelled
schedules/disabled logger and untouched reservations, and stop after the C7 checkpoint.

- **C0–C7 closed checkpoint:** [Final bounded delivery](docs/v2/FULL_PIPELINE_CHECKPOINT.md) completes the adopted scope:73/126canonical tasks validated; no financial model promoted. The acquisition batch is closed at188requests/$0. Keep all schedules cancelled and loggers disabled. Do not automatically reopen failed candidates, collect new data, access reservations or activate operations; future work needs a new scoped instruction.

## Free follow-up authorization (December 1, 2026)

The owner authorized [SF1–SF3](docs/v2/FREE_FOLLOWUP_EXECUTION.md), starting with options and TradFi clarification and continuing justified free completion. Preserve prior studies and reservations; commit public source manifests before payload, honor source rights and the new zero-cost envelope. Push/merge each stage after CI. Schedules/loggers/live trading stay disabled; no collector changes or provider messages.

- **SF1–SF3 checkpoint:** [Free follow-up](docs/v2/FREE_READINESS_CHECKPOINT.md) completed:271 V2 tests,74/126 canonical tasks,8marketrequests/5,641bytes/$0. Preserve source/rule blockers and closed studies. Schedules/loggers/live trading remain disabled; no automatic collection, reserved-outcome opening or new efficacy search follows this checkpoint.

## EF execution-fidelity authorization (December 1, 2026)

The owner explicitly authorized [EF0–EF3](docs/v2/EXECUTION_FIDELITY_PLAN.md): free BTC/ETH/SOL frozen2025 execution-fidelity upgrade with fixed models and stage-by-stage push/merge. This supersedes the SF stop for this bounded scope. Follow the new exact acquisition/protocol/envelope, preserve1,687 pre-EF files and original models/results, and retain disabled schedules/loggers/live/test orders. No collector changes, paid/account/provider access, TradFi payload, held-out opening or efficacy search.

- **EF0–EF3 closed checkpoint:** [Frozen crypto fidelity result](docs/v2/EXECUTION_FIDELITY_RESULTS.md) completes the approved scope:13 cases, exact full-source reproduction,283 tests/$0. Models and prior evidence unchanged;74/126 canonical tasks. Acquisition is closed. Preserve disabled schedules/loggers/live/test orders, collector settings and reservations. No automatic new acquisition, model/feature search or operation follows this checkpoint.

## RA free audit and full-roadmap continuation authorization

The owner authorized [RA0–RA4](docs/v2/FREE_ROADMAP_CONTINUATION.md) and continuation through all feasible roadmap work, keeping models fixed, all work free, schedules and live trading disabled, and each completed stage pushed/merged. This supersedes prior package stop rules for this scope. Preserve all protected evidence, no-refit/reservation/denial boundaries and operational settings. Inspect each remaining canonical acceptance; do not mark external scientific/data/elapsed-time or optional prerequisites satisfied merely because broad completion was requested. Continue independent permitted tasks when one branch is blocked.

- **RA0–RA4 completed checkpoint:** [Final archive/source reproduction](docs/v2/RA_FINAL_CHECKPOINT.md) closes the authorized historical execution audit and feasible fixed-model engineering:78/126 canonical tasks,48 concrete remaining dependencies. The owner-approved RA reserve is3GB with150MB complete new evidence. No models, earlier results, collector settings, schedules or live/test transport are changed. Future source/model/scientific/operational gates remain explicit; do not treat an archived negative or incomplete study as promoted.

## ER post-RA authorization (December 1, 2026)

The owner explicitly adopted [ER0–ER6](docs/v2/ER_EXECUTION_PLAN.md) and instructed
resumption after freeing disk. Follow the committed ER protocol and envelope:
6 GB reserve, 150 MB complete new evidence, 45 minutes per compute phase, $0 and
zero market-data requests. No RA reserve exception is inherited. All original
models/results are protected; B/C reuse all 13 frozen 2025 cases. ER4 permits only
ordinary public documentation, not samples/HEAD, accounts/WRDS, provider contact,
requester-pays access or purchases. No fresh collector reads/changes, schedules,
loggers, live/test transport or reserved outcomes. Push and merge each tested stage;
stop after ER6 and retain unresolved canonical requirements as unchecked.

- **ER0–ER6 closed checkpoint:** [Final delivery](docs/v2/ER_FINAL_CHECKPOINT.md)
  completes the adopted package: all 26 frozen B/C cases and byte-exact restored
  source reproduction, 320 offline tests, 78/126 canonical tasks, 48 remaining.
  The documentary access review and scientific decision authorize no next payload,
  model fit, provider contact, account query, reservation access or operation.
  Stop here; preserve the 6 GB ER reserve, 150 MB cap, complete local archives,
  cancelled schedules, disabled loggers/live/test transport and collector settings.

## MR implementation authorization

The owner explicitly requests working trainable MoE and adopts [MR](docs/v2/MR_EXECUTION.md). This supersedes ER stopping and F1 deferral for this bounded new candidate. MR1–MR3 are primary: implement first, then assess scientific usefulness. Optional-domain data and prior lack of MoE superiority are not prerequisites. Use additive CPU-only code and the frozen MR envelope, preserve all previous evidence/defaults/reservations, and complete independent stages without routine permission. Push/merge after exact-head CI. No live/test trading, schedules, prospective logging, provider messages or collector changes. Stop after the MR checkpoint; negative experimental results still complete the research task.

- **MR completed checkpoint:** [Working architecture and actual experiments](docs/v2/MR_FINAL_CHECKPOINT.md) complete MR0–MR5. Retain the trainable shared/specialist/router implementation, all positive and negative results, and disabled opt-in status. The exact price-only router increment is inconclusive; do not tune it or automatically open a new study. Institutional permissions are owner-confirmed, but no account query or additional source request is authorized. Preserve archives, reservations, cancelled schedules and disabled live/test operation. Stop this bounded package here.


## Focused options-information authorization and blocked checkpoint

The owner adopted the single [options-information study](docs/v2/OPTIONS_INFORMATION_STUDY_RESULTS.md), superseding MR's stop only for that bounded A/B/C question. Preserve MR architecture/settings and all prior evidence; use the new frozen protocol/envelope, not prior quota exceptions. No MI, Learning Allocation/GAUSE, new provider/universe, feature search, reserved outcomes, schedules, logging, collector changes or live/test operation.

The authenticated WRDS surface catalog ends August 29, 2025 and lacks the required 2026 history. Stop before acquisition: zero exports/fits/results. The [conditional export request](docs/v2/OPTIONS_INFORMATION_EXPORT_REQUEST.md) records the missing entitled year, units/identity/release/version facts and permitted workflow. Do not automate website query downloads or load restricted WRDS rows into generative AI tools. Do not invent a 2026 relation, use nonoverlapping years, or treat readiness as an empirical result. Preserve the 6 GB reserve, 150 MB complete-evidence cap, 50 MB received cap and two-batch limit. Publication/merge of the bounded status checkpoint remains authorized after CI; no unrelated continuation follows it.

## Final PC research and paper authorization

The owner adopted [PC0–PC4](docs/v2/paper_completion/PROTOCOL.md), superseding open-ended continuation. Reuse fixed archives, zero fits/new market requests, one CPU BLAS thread,6GB reserve/150MB total new evidence/45min per compute phase. Preserve1941 protected files and all reservations. No FI started; OI remains blocked and must not automatically resume. No operations, account queries, schedules, collector access, paid services or new architecture. Merge checked stages under standing authority. Complete the empirical technical report, supplement and interview materials regardless of result; stop for author review without submission or renaming.

- **PC final checkpoint:** [Paper completion](docs/v2/paper_completion/PAPER_COMPLETION_CHECKPOINT.md) closes PC0–PC4. All frozen comparisons and source-driven reproduction are complete; no router promotion. Preserve the final paper/supplement, complete local archives and all prior evidence. Stop for author review. No new experiment, FI/OI restart, submission, repository rename, schedule, logger or live/test operation follows this checkpoint. Canonical78/126 remains unchanged.


## Repository presentation authorization (December 2, 2026)

The owner explicitly requested a README refresh and repository rename in the style of Learning Allocation. Use **Financial Risk and Control** (`financial-risk-control`) as the public identity and preserve PopAgent in historical code, source locks and reports. This supersedes the earlier rename deferral for this presentation change only. Follow [presentation provenance](docs/v2/REPOSITORY_PRESENTATION.md); preserve completed research, canonical counts and disabled operations. Push/merge the checked documentation under standing authority. No new study, authorship decision, preprint or submission is authorized.
