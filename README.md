# PopAgent: Perpetuals Research and Adaptive Expert Selection

PopAgent investigates whether combining predictive experts and preserving specialist knowledge can improve decisions in perpetual-futures markets. The current work establishes reliable data, causal evaluation and derivatives accounting before adding adaptive populations, liquidation intelligence or options models.

**Status reviewed: November 30, 2026.** We have completed several free-data research pilots and started independent Hyperliquid collection. The integrated V2 runtime is still under construction. The research evidence has **not** established a robust trading advantage.

## Where we are now

| Area | Current state |
|---|---|
| Free historical research | Corrected price/funding/flow backtests, BTC/ETH/SOL robustness checks and liquidation-data feasibility audit completed within their declared pilot scope. |
| Hyperliquid pilot | Public BTC/ETH/SOL trade and asset-context collection active locally at the status check; closed candles and funding refreshed by an hourly supervisor. |
| Hyperliquid strategy | Full three-component model remains gated. **Zero forward predictions and zero simulated trades at setup.** Tested ledger primitives are present; a production forward execution loop is not activated. |
| Binance forward experiment | Runner and audit infrastructure built; live requests returned HTTP 451. Its automation is **paused at the user's request** until explicitly resumed. |
| V2 integration | No `trading_agents/v2/` namespace yet. New validated work lives in isolated `pilots/` modules on the research branches. |
| Legacy application | Original agent, selector, dashboard and CLI code remains in the repository. Synthetic reward paths and surrogate models still require replacement/isolation. |
| Budget | External data/API/cloud spending for these pilots: **$0**. No exchange credentials or orders used. Local collection depends on the computer; scheduled supervision uses existing Codex app capacity. |

This README tracks work across branches. The pilot implementations are published in [PR #4](https://github.com/HowardLiYH/PopAgent/pull/4) and [PR #5](https://github.com/HowardLiYH/PopAgent/pull/5); this status update does not imply that their code has merged into `main`. PR #5 is stacked on the earlier free-pilot branch.

**Start here:** [Hyperliquid setup and results](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/SETUP_REPORT.md) · [Hyperliquid operating guide](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/README.md) · [Latest published coverage checkpoint](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/status.json)

The status above is a dated observation. Published checkpoints may lag the live local collector; they are not a hosted monitoring service.

## Completed pilot work and what it established

- [x] **Repair the research backtest in a separate implementation.** Added signed-quantity accounting, fees/funding, chronological feature construction, matured labels, matched comparisons and reproducible artifacts. The primary flow-addition evidence gate did not pass. [Matched experiment](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/results/STAGE2_RESULTS.md).
- [x] **Check other periods and ETH/SOL.** The original encouraging BTC equal-forecast window reproduced, but broader cross-asset replication failed and results were sensitive to costs/delay. This does not establish a transferable strategy. [Robustness report](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/equal_robustness/results/FINAL_ROBUSTNESS.md).
- [x] **Audit free liquidation data before spending.** Thirteen sparse position-snapshot dates supported aggregate-map prototypes. Missing precise cutoff/availability evidence and sparse coverage prevented a credible daily predictive backtest. [Liquidation feasibility](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/results/STAGE3_LIQUIDATION.md).
- [x] **Build the frozen Binance forward runner.** Implemented source locks, audit journals, prediction-before-fill ordering and simulated-trade exports. Setup validation recorded 28 passing tests across the relevant pilot suites. The feed was blocked and the automation is now paused; no successful forward performance is claimed. [Setup evidence](https://github.com/HowardLiYH/PopAgent/blob/codex/free-pilot-2026-11-29/pilots/free/forward/results/SETUP_REPORT.md). That report records the original setup schedule; the pause in this README is the later operating status.
- [x] **Build an independent Hyperliquid feasibility pilot.** Public mainnet/testnet information access succeeded. The initial frozen sample contains 4,987 closed hourly candles and 4,989 funding events per asset, without internal hourly gaps. Continuous public trades/contexts, deduplication, integrity checks and coverage reconciliation are implemented. Sixteen deterministic tests passed. A sampled complete minute matched official trade counts and volumes for all three assets. [Setup evidence](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/SETUP_REPORT.md).
- [x] **Run an immediate Hyperliquid price/funding diagnostic.** Across 359 matched four-hour decisions per asset in October–November 2026, all tested models had slightly higher mean squared forecast error than predicting zero return. All six adjusted pairwise improvement intervals included zero. [Diagnostic results](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/diagnostic_results.json).

The Hyperliquid diagnostic uses a separately declared **3,000-row** training minimum and a **two-forecast** mean. The full candidate still requires **5,000 usable matched rows** and averages price, price-plus-funding, and price-plus-funding-plus-flow forecasts. These are different experiments. Historical diagnostic forecasts are not forward predictions; forecast-error reductions are not investment returns.

## V2 implementation roadmap

The phases below track the implementation plan's dependency order. **Partial** means working pilot components exist but the complete V2 acceptance gate has not passed. Testing assets independently does not constitute a joint portfolio implementation.

| Phase | Status | Implemented or investigated | Remaining acceptance work |
|---|---|---|---|
| **0 — Scientific foundation and feasibility** | Partial | Source audit, experiment protocols, data manifests/hashes, free-data coverage checks and evidence gates. | V2 typed contracts, explicit run modes, architecture decision records, legacy CLI isolation and regression fixtures for old failure modes. |
| **1 — BTC replay and derivatives accounting** | Partial | Separate causal backtests; signed quantity, costs/funding, reconciliation and audit tests; Hyperliquid ledger primitives. | Integrated Hyperliquid event replay, entry basis and realized/unrealized accounting, external flows, conservative execution, margin baseline, deterministic risk and order-state handling. |
| **2 — Predictive baseline and microstructure** | Substantial pilot work; partial V2 | Ridge price/funding/flow comparisons, equal/fixed-share baselines, simple signed target sizing, matched chronology and cost/delay sensitivity. | Complete Hyperliquid matched flow history, OI/basis integration, book/spread/depth/OFI features, calibration and end-to-end risk-controlled replay. |
| **3 — Liquidation intelligence** | Feasibility/prototype | Dataset audit and aggregate-map prototype. | Reliable point-in-time coverage, frozen hit/cascade labels, distance/volatility baselines, predictive models, calibration and incremental-value tests. |
| **4 — Crypto options and joint fragility** | Not started | Deferred pending simpler evidence and data feasibility. | Options metadata/quotes/Greeks/OI, inventory-proxy scenarios and gamma/depth/liquidation interaction tests. |
| **5 — Multi-asset portfolio and adaptive population** | Early partial | BTC/ETH/SOL tested separately. | Shared covariance/scenarios, joint portfolio constraints, typed expert registry, compatible targets, contextual/hierarchical aggregation and recurrence ablations. |
| **6 — Memory and validated transfer** | Not started in V2 | Legacy transfer code exists but has not earned validation under the corrected framework. | Reversible archive, specialist memory, versioned evidence, gated transfer and controlled comparisons; advanced models only after simpler baselines. |
| **7 — Prospective operation and reliability** | Partial | Frozen Binance runner; independent Hyperliquid live collection, audit logs and hourly supervision. | Integrated Hyperliquid forward predictions/trades, settlement fidelity, full fault injection, sustained coverage and final reproducible reporting. Testnet execution adapter remains unimplemented. |

## Next implementation procedure

The next acceptance milestone is one auditable BTC loop:

```text
available market events -> causal forecast -> risk-approved signed target
-> later simulated fill -> reconciled marked equity -> matured outcome
```

1. **Create the V2 foundation.** Introduce `trading_agents/v2/` with validated configuration, instrument/quantity units, availability timestamps, forecast/target/outcome contracts, and replay/shadow modes. Document decisions and isolate synthetic legacy rewards from the default financial research path.
2. **Integrate the accounting and replay components.** Connect Hyperliquid events to the signed ledger. Specify fees, fill timing, entry basis, partial closes/reversals, external flows and mark-versus-oracle semantics. Add a conservative supported margin baseline and explicit unsupported cases.
3. **Add deterministic risk and order handling.** Validate freshness, exposure caps, instrument metadata, margin and rounding. Include flat/reduce-only outcomes and explicit failure states. Forecasts must be committed before later fill observations; rewards arrive only after their labels mature.
4. **Pass the first end-to-end demonstration.** Run hand-computable long/short, partial-close, reversal, fee and funding fixtures, then a small supported historical BTC replay with cash and price-only baselines. Require exact equity reconciliation, future-data mutation tests and duplicate/restart checks. This engineering work can proceed while longer flow history accumulates.
5. **Complete the Hyperliquid data gates.** Reconcile full hours of signed trade flow, establish enough matched training history and verify settlement-time oracle evidence. Do not lower the full-model minimum or substitute current oracle prices for missing historical settlement values.
6. **Freeze and activate a separate Hyperliquid forward experiment.** Specify the model, execution/cost assumptions, calendar, accounting rules, comparison set and coverage threshold before its first prediction. Keep the earlier Binance record and the exploratory diagnostic separate.
7. **Expand only when evidence supports it.** Evaluate liquidation information first, then options and adaptive population/memory mechanisms through matched ablations. Publish negative results. Additional data costs or model complexity require demonstrated usefulness.

### Outstanding checklist for the next milestone

- [ ] Add the V2 namespace, contracts, run-mode guards and architecture decisions.
- [ ] Isolate legacy synthetic reward and unsupported model claims from the financial research entrypoint.
- [ ] Integrate Hyperliquid replay, complete ledger accounting, risk checks and order-state transitions.
- [ ] Add margin, stale-feed, partial-fill, failure/restart and golden accounting fixtures.
- [ ] Produce one reconciled end-to-end BTC replay with cash and price-only comparisons.
- [ ] Establish sufficient matched price/funding/flow history and settlement-oracle evidence.
- [ ] Freeze the new Hyperliquid forward protocol and start genuine prediction/trade logs.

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
| Supervisor | Local Codex automation `hyperliquid-free-pilot-health`, hourly at minute 7. Refreshes closed candles/funding and checks health/integrity. Cloning the repository does not install this automation. |
| Publication | Compact daily checkpoints, plus the first reconciled complete hourly flow observation for all assets or a persistent integrity halt. |
| Storage | Raw observations, response bodies and SQLite state stay local under ignored `state/`. Collection stops at 5 GB; a longer campaign needs a reviewed retention/archive plan. |
| Missing data | Gaps remain visible. Partial hours are not zero-filled; trade count and volume must reconcile with official candles before flow is usable. |
| Historical reproducibility | Frozen hashes identify the original samples. The rolling candle API cannot reproduce the same historical window indefinitely; retain the original local observations. |
| Source changes | Protocol and implementation locks are checked. Preserve journals and document intentional revisions; do not regenerate a lock to bypass a failure. |
| Binance | `frozen-popagent-paper-test` stays paused until the user explicitly resumes it. Do not restart its calendar or merge its results with Hyperliquid. |

The current collector records trades and asset contexts; it is not a complete liquidation-position collector, historical oracle archive, or full L2 order-book engine. At setup there were no complete hourly flow intervals yet. The [published coverage file](https://github.com/HowardLiYH/PopAgent/blob/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid/results/status.json) records later progress. Acquiring 5,000 hourly flow observations from scratch takes about 208 days before warm-up, gaps and monthly fitting cutoffs; no immediate full-model activation is promised.

## Repository map and evidence

| Path | Role |
|---|---|
| [`pilots/free/`](https://github.com/HowardLiYH/PopAgent/tree/codex/free-pilot-2026-11-29/pilots/free) | Corrected historical research, accounting primitives and liquidation feasibility. |
| [`pilots/free/equal_robustness/`](https://github.com/HowardLiYH/PopAgent/tree/codex/free-pilot-2026-11-29/pilots/free/equal_robustness) | Frozen period/asset robustness and sensitivity tests. |
| [`pilots/free/forward/`](https://github.com/HowardLiYH/PopAgent/tree/codex/free-pilot-2026-11-29/pilots/free/forward) | Frozen Binance paper runner; currently paused. |
| [`pilots/hyperliquid/`](https://github.com/HowardLiYH/PopAgent/tree/codex/hyperliquid-pilot-2026-11-30/pilots/hyperliquid) | Independent free collector, data gates, exploratory forecast diagnostic and paper-ledger primitives. |
| `trading_agents/v2/` | Planned integration namespace; not implemented yet. |
| `trading_agents/`, `data_pipeline/`, `configs/`, `tests/` | Legacy application and reusable infrastructure; require component-level audit before V2 reuse. |
| `dashboard/`, `docs/ARCHITECTURE.md`, `paper/` | Existing UI and historical design/paper material; not evidence that the V2 roadmap is complete. |

Hyperliquid stages were published separately: [protocol](https://github.com/HowardLiYH/PopAgent/commit/56e20b1298f858093c99b9c732f0b78fc0654df3), [implementation and tests](https://github.com/HowardLiYH/PopAgent/commit/c66bfd1c81fc8c9299c35c1c10a8ebee42d626d7), and [observed results/collection setup](https://github.com/HowardLiYH/PopAgent/commit/fd303a0f168488102d876706e911bfedba9d410f).

## Legacy research context

The original project explores populations that select methods from inventories, online updates, contextual preferences and knowledge transfer. These remain research hypotheses. The existing selector contains synthetic reward bonuses/noise, and some named forecasting/calibration methods are surrogates. Their outputs do not validate financial performance, novelty, or superiority of a particular update schedule.

Historical descriptions and commands remain available in Git history and the legacy source. The current pilots do not run through the original `trading_agents.cli` backtest/live paths. The planned `trading_agents.v2.cli` commands will only be documented as runnable after implementation and acceptance tests.

## Maintaining this status

For each completed stage, commit the implementation/protocol, validation evidence and result report, then update this README's date, phase status and links. Distinguish **implemented**, **tested**, **currently running** and **empirically supported**. A passing software test or an active feed does not establish predictive value. Record paused/blocked states and negative results, and keep frozen protocols and prior experiments intact.

## License and attribution

This implementation builds on **TradingAgents** (Apache-2.0) and **Population-Based Training** research.
