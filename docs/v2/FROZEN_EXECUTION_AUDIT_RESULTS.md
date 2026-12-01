# Frozen 2025 execution audit — RA2

All 13 original cases and 12,946 complete simulated orders were audited offline. No model, weight, order, fee or PnL result was changed. Each original order is reconciled to exactly one full fill and the terminal signed inventory; partial fills are rejected by this audit rather than mistaken for small submitted orders. All fee identities and case totals match exactly at Decimal precision. The 5/10bp taker costs remain assumptions, not a verified historical account fee schedule.

The dated-rule scenarios flag **2,750 BTC orders below 100 USDT and 1,380 ETH orders below 20 USDT**. SOL's revised scheduled minimum-quantity scenario flags **1,024 orders**. These are substantial warnings about the frozen simulator's 1 USDT minimum and 0.000001 quantity step. They are not proven exchange rejections: complete effective rule histories and instantaneous submission marks are unavailable. Notional uses the latest strictly model-available native hourly mark close, explicitly a proxy. The ordinary-order count is reported alongside a hypothetical reduction-compatible exemption; no reduceOnly flag existed in the original OMS, so no exemption is silently granted. SOL's minimum-notional history stays unknown.

Applying the December 2026 snapshot counterfactually would flag **12,941 of 12,946 quantities as off-step**. This establishes a mismatch with current settings, not the exact 2025 rule. Minimum quantity, quantity step and maximum are checked separately; order-price ticks are not applied to average execution prices. [Dated evidence and historical uncertainty](FREE_EXECUTION_SOURCE_AUDIT.md).

The largest quantity/prior-hour-volume ratio is **0.005714% at decision time** and **0.005436% at fill time**, across all cases. Every lookup uses the last native trade bar available strictly before the relevant clock, under the frozen close-plus-five-minute retrospective assumption. Fill-hour volume is future information and is retained only as an ex-post diagnostic. Zero/missing volume returns unknown, never zero participation. These very small ratios do not measure instantaneous spread, queue position or price impact. Assumed execution prices lie outside the observed fill-hour range in **656 cases**; this is a diagnostic, not an impossibility proof, since hypothetical own impact could alter the market path.

**Decision:** preserve the old returns as exploratory research simulations. They do not yet establish a venue-executable strategy. A next financial replay would need a separately frozen rule-aware order admission/rounding policy and fee/filter scenarios, while retaining unresolved historical liquidity/maintenance assumptions. This audit does not rerun or optimize those choices. S16/P70 remain partial or blocked; no scientific promotion.

| Case | Orders | Dated notional flags | SOL quantity flags | Current off-step | Max causal fill/prior-volume (%) |
|---|---:|---:|---:|---:|---:|
| P0-cash-c1 | 0 | 0 | 0 | 0 | — |
| P1-R0-c1 | 1061 | 620 | 98 | 1061 | 0.000401 |
| P1-R0-c2 | 1062 | 621 | 98 | 1061 | 0.000401 |
| P1-R1-c1 | 1085 | 252 | 91 | 1085 | 0.001053 |
| P1-R1-c2 | 1084 | 251 | 91 | 1083 | 0.001047 |
| P1-R2-c1 | 1085 | 252 | 91 | 1085 | 0.001053 |
| P1-R2-c2 | 1084 | 251 | 91 | 1083 | 0.001047 |
| P2-R0-c1 | 1064 | 504 | 82 | 1064 | 0.004645 |
| P2-R0-c2 | 1065 | 505 | 82 | 1065 | 0.004624 |
| P2-R1-c1 | 1089 | 218 | 75 | 1089 | 0.005436 |
| P2-R1-c2 | 1089 | 219 | 75 | 1088 | 0.005409 |
| P2-R2-c1 | 1089 | 218 | 75 | 1089 | 0.005436 |
| P2-R2-c2 | 1089 | 219 | 75 | 1088 | 0.005409 |

[Machine-readable all-case/all-asset results](../../artifacts/v2/ra2-audit-001/results.json). Complete 12,946-row CSV/Parquet remains local under `.evidence/ra-audit-001/`; no wallet/account data. These cases share data and include duplicated R1/R2 tapes: pooled counts are an audit workload, not independent statistical observations. All 39 native trade ZIP hashes and 34 pinned config/input hashes are verified before calculation.

Reproduce with `PYTHONPATH=. python tools/v2/audit_ra_execution.py` from the source tree with the local inputs present, using new output paths for every run. The fresh restored bundle can be passed through `--root`; run `run(root, output, artifact)` under the offline guard for a source-only restore without a Git checkout. Public archive/restore manifests record exact input and output hashes. This is no-network, no-fit, no-order work; schedules and trading remain disabled.
