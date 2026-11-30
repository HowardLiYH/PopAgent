# M2 integrated replay acceptance protocol

Frozen before execution, 2026-11-30. Engineering, not confirmation. One BTC week,
2025-01-01 through 2025-01-07, using the cached hourly mark/trade inputs and the newly
fetched 21 exact funding settlement rates/marks. Public receipt timestamps stay in
provenance; replay clocks are explicitly modeled historical availability.

Four M2 train-frozen experts, equal/Hedge/fixed-share/zero controls. Same signed
0.01 BTC sizing, 20% gross cap, one leverage, risk engine, conservative metadata and
simulated OMS for every method. Hourly completed-bar trade close is a low-fidelity
execution proxy; fills occur on the next completed hourly observation after a
four-hour decision (one millisecond after modeled five-minute bar publication), never on the decision bar's open. Orders expire after two hours.
A bar's total base volume provides an upper bound at 1% participation, not executable
queue liquidity. This assumption cannot prove real trading capacity.

Base fees/slippage 4/2 bp per side; stress slippage 6 bp with unchanged fees. Base
latency 1 ms; a two-hour latency stress tests no-fill/expiry behavior. Funding settles
using the exact returned rate and mark at the recorded funding timestamp. Accounting
settlement availability is modeled at settlement, while predictive funding remains
lagged one hour in features. Full margin tiers and liquidation rules remain unsupported.

Acceptance: deterministic repeat, reconciled equity, every eligible forecast scored
once after maturity, no order bypass of central risk, complete fees/funding bridge,
optional-domain and all-unavailable fallback tests. Report forecast errors separately
from equity/exposure/turnover/cost. No annualized return/Sharpe from this tiny week.
Negative or small results do not change the configuration. Exact raw/cached input
hashes, all method/cost/latency trials and event logs are retained.
