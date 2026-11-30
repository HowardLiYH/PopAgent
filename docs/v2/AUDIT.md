# M0 source audit — PR-00 stage 1

**Audit date:** November 30, 2026. **Run ID:** `m0-audit-20261130`. **Reviewed source:** [`a1ea777ad751`](https://github.com/HowardLiYH/PopAgent/commit/a1ea777ad7513c4e0ace997e17246c300791ca90) on the Hyperliquid pilot branch, with an isolated `codex/m0-source-audit-2026-11-30` worktree. This report completes **F00**, not M0/G0. The next stage supplies the migration map, legacy default isolation and run-identity register.

The pilot software has useful reusable pieces, but the legacy backtester is not a valid financial baseline. All 14 issue groups in master §2.1 were rechecked. None is certified repaired in the reviewed baseline. Detailed findings distinguish executable reproductions, source traces and the optional execution branch that cannot run because its package is absent.

## Source, dependencies and artifacts

- [Source snapshot](../../artifacts/v2/m0-audit-20261130/baseline/source_snapshot.json): commit/tree, SHA-256 and Git blob for **240 tracked files**, including the original legacy code/configurations and frozen pilot reports. This records an immutable legacy snapshot without renaming or modifying it.
- [Environment](../../artifacts/v2/m0-audit-20261130/baseline/environment.json) and [resolved audit requirements](../../artifacts/v2/m0-audit-20261130/baseline/requirements-audit.txt): Python 3.11.1, macOS arm64, **65 packages** in the project/test dependency closure; no missing or incompatible requirement in that closure. The original pyproject has mostly unpinned dependencies, no console-script entry and no test extra. The audit venv inherits installed host packages; these pins are a resolved snapshot, **not a clean-environment or wheel-hashed deployment certification**. pip reported unrelated inherited host-package conflicts; no host packages were changed. API dependencies such as FastAPI/uvicorn are also not declared in the project dependencies.
- [Saved artifact checks](../../artifacts/v2/m0-audit-20261130/baseline/artifact_checks.json): source/protocol hashes and saved robustness-output hashes checked. Both frozen forward/HL source locks match. Local ignored raw observations are not present in a fresh worktree; no historical data acquisition or financial rerun was performed.
- [PR review](../../artifacts/v2/m0-audit-20261130/baseline/pr_review.json): PR #4 remains an open draft into main; #5 remains an open draft into #4's branch. Current remote heads, merge bases and changed paths are recorded. Connector base SHA fields reflect older snapshots; actual current Git refs were used. `git merge-tree --write-tree --messages` found **no conflicts** for either current base/head pair. This computes trees only and does not merge a branch. F07 remains partial until integration decisions and any later post-merge reconciliation occur.

## Offline test baseline

| Suite | Passed / failed | Evidence |
|---|---:|---|
| Existing legacy tests | 40 / 1 | [Result](../../artifacts/v2/m0-audit-20261130/baseline/legacy.json), [log](../../artifacts/v2/m0-audit-20261130/baseline/legacy.log) |
| Free historical core/experiment | 9 / 0 | [Result](../../artifacts/v2/m0-audit-20261130/baseline/free.json) |
| Cross-asset robustness | 6 / 0 | [Result](../../artifacts/v2/m0-audit-20261130/baseline/robustness.json) |
| Frozen forward runner fixtures | 13 / 0 | [Result](../../artifacts/v2/m0-audit-20261130/baseline/forward.json) |
| Hyperliquid fixtures | 16 / 0 | [Result](../../artifacts/v2/m0-audit-20261130/baseline/hyperliquid.json) |
| Total | **84 / 1** | 85 tests; zero recorded network attempts in every suite |

The legacy failure is `test_should_transfer_respects_frequency`: it writes `_iteration_count`, whereas `should_transfer()` reads `iteration`. This is a test/implementation contract mismatch, not evidence of a validated transfer schedule. It is retained as an existing failure; the audit does not silently rewrite historical tests to obtain green output. Passing pilot tests establish their fixture behavior, not G1, G2, predictive value or a joint portfolio.

The [offline runner](../../tools/audit/offline_tests.py) denies Python socket connect/DNS/datagram operations before loading tests, fixes seeds, disables external pytest plugins, and records outcomes/log hashes. It is intended for these in-process Python suites, not a sandbox for arbitrary native code. No downloader, collector command, exchange endpoint, signing client or notification function was invoked. Binance automation remains paused.

Reproduction after provisioning the documented dependencies:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/audit/offline_tests.py legacy --output /tmp/popagent-audit/legacy.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/audit/offline_tests.py free --output /tmp/popagent-audit/free.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/audit/offline_tests.py robustness --output /tmp/popagent-audit/robustness.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/audit/offline_tests.py forward --output /tmp/popagent-audit/forward.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/audit/offline_tests.py hyperliquid --output /tmp/popagent-audit/hyperliquid.json
python tools/audit/legacy_probes.py --output /tmp/popagent-audit/legacy_probes.json
```

## Rechecked legacy issues

The line links below refer to the immutable reviewed source, so subsequent isolation changes do not move this audit's evidence. [Executable probe observations](../../artifacts/v2/m0-audit-20261130/baseline/legacy_probes.json) substantiate the numeric examples. Probe reproduction is not a passing financial acceptance test.

| ID / priority | Source / finding status | Observation | Migration action |
|---|---|---|---|
| A01 / P0 | [population/selector_workflow.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/population/selector_workflow.py#L543); **REPRODUCIBLE** | Synthetic reward combines retrospective return, method-name bonuses, loss clipping and Gaussian noise. Flat receives +0.0001; adding only TemporalFusion adds +0.001 with noise fixed. | Exclude from financial evaluation; retain explicitly labeled legacy mechanism example. |
| A02 / P0 | [population/selector_workflow.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/population/selector_workflow.py#L49); **REPRODUCIBLE; optional branch UNVERIFIED** | The referenced trading_agents.execution package is absent; HAS_REAL_EXECUTION is false despite use_real_execution=True. Default falls back to the simulator. Optional branch estimates PnL from latest observed return/expected_pnl, not a settled outcome. | No silent fallback in V2; unavailable implementations must be explicit. |
| A03 / P0 | [backtesting/engine.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/backtesting/engine.py#L353); **REPRODUCIBLE by source trace** | Current-bar history produces pipeline rewards; max reward selects the pipeline before order submission. Single-asset fills are processed before the decision and normally occur on the next bar: do not misstate this as a proved same-open fill. The reward/decision/outcome identities are nevertheless conflated. | F11/F17 causal snapshots, independent matured outcomes and leakage tests. |
| A04 / P0 | [backtesting/engine.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/backtesting/engine.py#L609); **REPRODUCIBLE** | Both execution helpers choose LONG whenever pipeline PnL is positive and hardcode leverage 3. A profitable short-method probe produces LONG. | F14/F24 explicit signed forecast targets and independent risk. |
| A05 / P0 | [backtesting/executor.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/backtesting/executor.py#L82); **REPRODUCIBLE** | Touch-to-fill limits; TP wins over SL when both touched (unless liquidation fires first); 0.9/leverage liquidation approximation. Same entry yields $100 or $200 PnL solely when unrelated closing capital changes. No fees/funding in close_order; engine commission is stored but not applied there. | Reject ledger/execution math for migration; F12–F16 replacement with independent quantity-based cases. |
| A06 / P0 | [services/order_manager.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/services/order_manager.py#L103); **REPRODUCIBLE by source trace** | ExecutionSummary has no symbol; manager defaults to BTCUSDT, treats position_size as quantity, compares lowercase long/market/limit although producers emit uppercase. LONG/MARKET can become Sell/Limit. No real order probe was run. | Reject this order conversion; F03/F14/P73/P95 typed units/enums and separately authorized adapter. |
| A07 / P0 | [backtesting/engine.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/backtesting/engine.py#L159); **REPRODUCIBLE by source trace** | Sharpe uses per-trade returns with a bar annualization factor; multi-asset metrics use selected pipeline rewards. Drawdown is not a regular marked equity series. | F25 ledger-derived regular equity and distinct forecast scores. |
| A08 / P0 | [inventory/researcher/forecasting.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/inventory/researcher/forecasting.py#L10); **REPRODUCIBLE** | ARIMAX/TFT are explicitly documented EMA/momentum surrogates. ConformalICP maps 0.1 to 0.09 without calibration residuals; it is not fitted conformal coverage. | Retain as labeled proxies only; no reuse under algorithm/coverage claims. |
| A09 / P1 | [population/selector.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/population/selector.py#L267); **REPRODUCIBLE with qualification** | Every selected method receives the same pipeline reward, binary Beta increments and multi-step updates without stable decision/outcome IDs. Code DOES add a capped reward-magnitude increment and continuous preference updates; it does not wholly ignore reward magnitude. | L20/L40 independently scored experts with delayed outcome IDs; legacy selector comparison only. |
| A10 / P1 | [population/selector.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/population/selector.py#L453); **REPRODUCIBLE by source trace** | Preferences, Beta parameters and contextual baselines are blended from the global best without independent future validation. | L54 gated compatible transfer; preserve no-transfer/partial-pooling controls. |
| A11 / P1 | [optimization/inventory_pruning.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/optimization/inventory_pruning.py#L47); **REPRODUCIBLE by source trace** | No-stat and low-usage/low-success methods can be removed; inventory filtering does not preserve an evidence-backed reversible archive. | L52 archive/reactivation; fixed registry for first comparisons. |
| A12 / P1 | [population/inventories.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/population/inventories.py#L23); **REPRODUCIBLE by source trace** | Feature names, forecast methods, execution styles and mandatory risk checks are selectable roles; nominal inventory membership is not a working typed implementation registry. | F21/P80 compatible predictive registry; risk remains mandatory. |
| A13 / P1 | [agents/trader.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/agents/trader.py#L219); **REPRODUCIBLE** | Fallback HOLD maps to SHORT; confidence chooses size/leverage; LLM proposal can supply direction/leverage. | Reject numerical authority; F14/F24 centralized sizing and explicit flat. |
| A14 / P2 | [workflow.py](https://github.com/HowardLiYH/PopAgent/blob/a1ea777ad7513c4e0ace997e17246c300791ca90/trading_agents/workflow.py#L90); **REPRODUCIBLE coupling; reuse review required** | Data pipeline, config, admin, notification and order services are coupled through the legacy workflow and mutable summaries. Dashboard serves legacy result semantics. | Component-level migration decisions; never import whole WorkflowEngine into V2. |

## Entry points and boundaries

| Entry point | Behavior and migration decision |
|---|---|
| `python -m trading_agents.cli` | Legacy orchestration CLI. At baseline it imports workflow eagerly (including dotenv loading); no installed `trading-agents` script is declared despite help examples. Stage 2 will gate synthetic research modes before these imports. |
| `selector`, `population`, `backtest` | Synthetic/proxy reward workflows; default access must become explicit legacy reproduction. Historical CSV inputs do not make these financial experiments. |
| `run`, `multi`, `paper`, `report`, `status` | Legacy workflow; may load providers, credentials, order or notification services. Not executed here; not an approved V2 entrypoint. `paper` can place Bybit testnet orders and is not read-only shadow. |
| `api`, `export`, `RUN_DEMO.sh` | Legacy reporting/demo surfaces. API presently serves logs rather than a V2 execution engine. Treat labels/metrics as legacy; no new server started. |
| `pilots/free/acquire.py`, robustness `download.py` | Public Binance archive downloaders, including subprocess curl; **do not run until explicit Binance permission**. Offline test guard is not a subprocess firewall. |
| Free `experiment.py`, robustness `run.py`/`validate.py` | Historical offline studies against local raw files; preserve frozen protocols and outputs. Do not run over existing output directories as part of migration. |
| Forward `paper.py` / `bootstrap.py` | Frozen Binance runner/seed handling. Fixture tests use fake feeds and temporary stores. No runner tick or bootstrap invoked; existing operational pause remains. |
| HL `pilot.py`, `collector.py`, `probe_stream.py` | Public information/collection, diagnostic and status operations; source-locked. Existing collector continues in the other checkout. No new collection or refresh in this audit. |
| Future `trading_agents.v2` | Not implemented; no V2 runtime or entrypoint accepted. F02–F06 must supply contracts and guard tests before financial execution. |

## Migration constraints discovered in the pilots

1. **Point-in-time storage needs an adapter.** HL `Store.records()` returns payloads without received metadata; the retrospective diagnostic uses bar/event times and conservative delays, not a general availability-filtered event replay. Preserve received/source/version fields in V2 snapshots; never promote a later historical download to contemporaneous availability.
2. **Targets are different.** The HL diagnostic predicts four-hour *trade-candle open* return, whereas the master sets simple *mark-to-mark* return as the initial V2 target. Model fitting arithmetic may be reused; labels/protocols must not be silently renamed or pooled.
3. **Ledgers are primitives.** Free `Ledger` tracks marked quantity PnL; HL `PaperLedger` uses a cash-plus-quantity value representation. Neither supplies complete exchange collateral, entry basis, realized/unrealized separation, external flows, pending margin, liquidation or joint-portfolio semantics. HL midpoint plus fixed cost is not executable bid/ask/impact simulation.
4. **Integrity checks need explicit runtime errors.** Forward `Store.verify()` uses Python assertions; optimized Python can disable them. Port with explicit invariant errors and optimized-mode regression tests. Preserve the frozen file itself.
5. **Status is not an activation engine.** HL `quality()` hardcodes a gated status and zero forward predictions/trades because this pilot has no forward strategy loop. Increasing flow coverage does not automatically start a full paper model.
6. **Asset loops are not a portfolio.** Forward accounts are separate per asset/model. Atomic writes across them do not establish one shared margin/equity budget; M7/P77 remains required.

## Decisions and remaining work

**F00 validated as an audit deliverable.** F01 has immutable snapshot/config evidence but still needs default-path isolation. F07 has a source/test/base review and conflict simulation, but remains partial without approved integration. F08 migration classifications and F09 distinct configurations/identities follow in the second stage. No PR merge, pilot source change, protocol revision, scientific rerun or spending on data/API/cloud occurred. Package downloads were for the isolated local audit environment.

**G0 remains INCONCLUSIVE / not evaluated:** typed V2 contracts, mode guards, target/timing policy, ADRs and a reproducible legal data fixture are still outstanding. The source audit is a prerequisite to those implementations, not the whole M0 milestone.
