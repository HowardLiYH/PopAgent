# Frozen 2025 crypto execution-fidelity result

**The original result survives this mark-valuation sensitivity.** This does not establish robust alpha: the models and inspected 2025 sample are unchanged, and execution still uses supplied research assumptions. All 13 frozen cash/long/directional × risk-model × cost cases are retained in the [complete results table](../../artifacts/v2/ef3-replay-001/RESULTS.md) and [machine-readable results](../../artifacts/v2/ef3-replay-001/results.json).

| Frozen policy / risk | Original base return | New mark-valued base return | New double-cost return | New base hourly drawdown |
|---|---:|---:|---:|---:|
| Cash | 0.0000% | 0.0000% | — | 0.0000% |
| P1 long / R0 EWMA | −0.6201% | −0.6182% | −0.7407% | −9.9444% |
| P1 long / R1 HAR | −2.0705% | −2.0706% | −2.6531% | −10.4140% |
| P1 long / R2 age-switch | −2.0705% | −2.0706% | −2.6531% | −10.4140% |
| P2 trailing-60-day direction / R0 EWMA | +3.9768% | +3.9762% | +2.9327% | −7.6088% |
| P2 trailing-60-day direction / R1 HAR | +4.2118% | +4.2116% | +2.7087% | −6.9702% |
| P2 trailing-60-day direction / R2 age-switch | +4.2118% | +4.2116% | +2.7087% | −6.9702% |

The positive portfolio result is not shared by every asset. In the P2/HAR base-cost case, net contributions are:

| Asset | Net contribution (USDT) |
|---|---:|
| BTC | +275.95 |
| ETH | +532.27 |
| SOL | −387.07 |
| Portfolio | +421.16 |

These are contributions under the common portfolio's changing weights, not standalone asset returns. The [per-asset diagnostics](../../artifacts/v2/ef3-replay-001/diagnostics.json) retain every other policy/risk/cost case too.

R2 and R1 intentionally coincide for mature crypto: identical weights and action journals are verified. They are duplicate controls, not independent evidence. The cost stress changes the relative R0/R1 ordering; this is another reason not to claim a winning risk model. Risk forecasts size exposure; the separate P1/P2 rule supplies direction.

![All frozen equity comparisons](../../artifacts/v2/ef3-replay-001/equity.png)

## What changed and what was isolated

Actual hourly Binance-native marks now value inventory and size/admit the unchanged daily model weights. Native next-hour trade opens still supply simulated execution prices. Funding uses the original actual event-specific references and the quantity held strictly before the event. An independent signed-inventory cashbook checks every recorded state.

The second comparison keeps **every original fill and funding quantity fixed**, then values those positions at the new marks. Its identity is mark equity minus trade equity = sum over assets of held quantity × (mark minus trade price); cash, fees and funding cancel. The largest absolute hourly difference in this fixed-fill comparison is **14.7017 USDT**, on initial capital of 10,000 USDT. Across adaptive mark-sizing cases the largest absolute *terminal* change from the original result is only **0.1934 USDT**, or **0.001934 percentage points** of return. This small endpoint difference does not imply intrahour prices or paths are identical.

Some small order quantities cross the frozen rounding/minimum threshold, so four cases change fill count by one. The new run records 12,946 simulated fills across all 13 cases and **178,698 independently reconciled states**. Maximum independent discrepancy is **1e-34 USDT**, below the 1e-18 tolerance. All fills follow their decisions and use already-available marks; all 13 daily weight sequences match the frozen tapes. Cash has zero fills and zero return. Actual 2025 funding has 3,285 events per run. [Per-asset accounting and diagnostics](../../artifacts/v2/ef3-replay-001/diagnostics.json) retain BTC/ETH/SOL contributions separately.

The [results table](../../artifacts/v2/ef3-replay-001/RESULTS.md) separates gross reference-price P&L, adverse slippage, fees and funding. Each base-cost result also retains a doubled-cost calculation on identical fills, separately from the adaptive doubled-cost strategy path. Terminal inventory is marked, with no invented terminal liquidation.

## Scope and costs

Execution took **57.78 seconds**, offline, with **zero model fits, zero new run-time market requests and $0 spent**. The closed source batch used 78 requests / 780,188 bytes for 39 monthly mark ZIPs and their checksums. There are 28,512 raw mark rows, complete required hourly coverage and 365 evaluation dates per case. [Source eligibility and clocks](EXECUTION_FIDELITY_DATA.md) retain actual archive receipts separately from the assumed historical boundary-plus-five-minute availability.

The source/engine stages are merged: [EF0 PR50](https://github.com/HowardLiYH/PopAgent/pull/50), [EF1 PR51](https://github.com/HowardLiYH/PopAgent/pull/51), [EF2 PR52](https://github.com/HowardLiYH/PopAgent/pull/52). EF2 push and PR CI passed on both supported Python versions. **283 V2 tests** pass locally. The 1,687 protected baseline files and all 45 frozen benchmark inputs remain byte-identical. The fresh archive restore verified 579 files (103,525,981 uncompressed bytes); all 13 source-driven reruns matched exactly in 59.59 seconds, with 104 output files checked. [Archive](../../artifacts/v2/ef3-replay-001/archive.json), [restore](../../artifacts/v2/ef3-replay-001/restore.json), and [reproduction receipt](../../artifacts/v2/ef3-replay-001/reproduction.json) retain the proof; no fresh statistical sample is opened.

## Limits and next useful step

This is a better **retrospective research backtest**, not exact exchange execution. Historical tick/step/minimum, account fee tier, maintenance rules and liquidity are still supplied assumptions. Full quantity at an hourly open cannot establish queue priority, spread, market impact, capacity or intrahour liquidation. Trade-return forecasts have not been recalibrated to mark-return risk. Modeled historical latency is not an observed 2025 receipt clock. No profit significance, model superiority, forward validation or scientific promotion follows from this replay.

The next useful free prerequisite is a **dated execution-rule and liquidity evidence audit** for these same three contracts: establish which historical filters/fees are actually recoverable and whether public trade/depth evidence supports the proposed fill assumptions. Freeze any resulting fill-stress protocol before running it; do not retune the models or spend on data to chase the 2025 result. The present EF authorization ends at its checkpoint and does not start that acquisition, a schedule or live trading.

D05, P70 and P86 gain scoped evidence but remain partial: wider source lineage/readiness, point-in-time universe/currency conversions, other venues and real liquidity/drift stress are not all complete. The master remains **74/126 validated, 52 unchecked**. [EF stage checklist](EXECUTION_FIDELITY_PLAN.md) records the bounded work separately. Schedules, loggers and live/test orders remain disabled; collector settings and reserved outcomes are untouched.

**EF checkpoint closed.** All four scoped tasks are complete. The source batch is closed at 78 requests, and there are zero configured app automations and no logger activation. Retain the narrower research result and original negative findings; the broader master checklist is not waived.
