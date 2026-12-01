# EF2 accounting and replay acceptance

The new `crypto_mark_research_v1` mode is additive. All pre-EF source/model/result hashes remain unchanged; old account modes still reject this new mode. Only BTCUSDT, ETHUSDT and SOLUSDT are admitted. This stage validates engineering before the frozen historical run.

- [x] Separate hourly native marks for account valuation from later native trade opens for simulated fills.
- [x] Preserve actual verified funding references, Regular classifications and quantity strictly before effective time.
- [x] Reject missing/stale/mistyped marks, wrong-source fills and future/tied information; retain duplicate-event idempotency and exact checkpoint restore.
- [x] Independently reconcile every recorded state using signed inventory and cash movements, with tolerance 1e-18 USDT.
- [x] Revalue exact original fills separately from the unchanged-weight, mark-sized/admitted replay.
- [x] Export decisions, fills, attempts, settlements, state/equity history and complete command bundles for every frozen case.
- [x] Verify source/config hashes, preserved daily weights, zero-return cash and fixed-intent cost decomposition without any fitting calls or network access.

`tools/v2/check.py`: **283 tests pass**, including six new account/OMS tests, two end-to-end replay tests and the four EF1 source tests. Ruff passes. One independent one-day fixture with quantity 10, trade execution 105.0105, mark 100, fee 0.5250525 and funding charge 11 ends at 9,938.3699475 USDT. Revaluing its final mark at 120 adds exactly 200 without changing any trade.

```mermaid
flowchart LR
 W[Frozen daily model weights] --> A[Mark-based sizing and admission]
 M[Hourly native marks] --> A
 A --> O[Unchanged research OMS]
 T[Later native trade open] --> O
 O --> L[Quantity and fee ledger]
 F[Actual funding event reference] --> L
 M --> L
 L --> C[Independent inventory cashbook]
 L --> R[Saved commands and exact restore]
 OLD[Original frozen fills] --> V[Fixed-fill mark revaluation]
 M --> V
```

Account equity and proposal sizing use marks. The inherited fill-time risk check uses the executed instrument's proposed trade fill price with the other instruments' current marks, preserving the supplied research rule. Full-notional margin, 2% reserve, tick/step/minimum, fee and slippage remain frozen research assumptions. This is not historical exchange-margin or liquidation simulation. Full quantity at an hourly open is assumed; historical queue liquidity, filters, fees, maintenance tiers and capacity remain unvalidated. Positions are marked, not liquidated at the sample end.

The exact committed runner executes all 13 cases from the existing decision tapes; the original forecasting target and pre-admission omission masks are retained. State-dependent admissions and quantities may change. EF3 must report both valuation-only and adaptive-account effects, including all cost controls, without selecting a winner or claiming confirmation.

No canonical task is promoted at EF2. Schedules, logger, live/test orders and collector settings remain untouched. Market-data acquisition is already closed at 78 requests / 780,188 bytes / $0.
