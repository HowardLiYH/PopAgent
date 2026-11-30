# M7 joint-account engineering protocol v1

The next stage covers P70–P74/P77 and S04 at a conservative engineering boundary.
BTC, ETH and SOL use one USDT-settled linear-perpetual ledger, one state/version,
and simultaneous target admission under one global risk budget. This is an offline
paper simulator. There are no credentials, signed requests, orders or new services.

Supported scope: cross-account cash with a conservative 1× initial-margin envelope,
asset-specific tick/quantity precision, exact Decimal fees/funding and supplied
maintenance fractions. Isolated margin, tiered venue liquidation and currency
conversion are rejected, not approximated as supported exchange mechanics.
Instrument metadata is explicit engineering metadata, not an audited historical
Binance tier schedule. Static universe membership is frozen before the sample.

Initial equity 10,000 USDT; gross cap .75, absolute net cap .50, per-asset cap .30,
turnover cap 1.0 per decision, reserve fee buffer .002, maximum mark age 360 seconds.
Joint admission checks worst intermediate exposure for any subset of fills:
per-asset max of current and rounded endpoint absolute notional, sum across assets;
net bounds sum per-asset interval endpoints. No batch borrows collateral released
by an unfilled reduction. Pending batches block overlapping admission. Expected
version is compared atomically under a local lock; exact retry is idempotent and
conflicting retries fail. Unknown execution status freezes new admission until an
explicit local reconciliation against the ledger/checkpoint.

Covariance uses only complete, strictly past four-hour returns, minimum 30 rows,
.2 diagonal shrinkage and positive diagonal ridge. Missing assets are not filled
with invented returns; inadequate samples fail closed. A deterministic bounded
three-asset grid optimizer evaluates signed weights {-0.25,-0.125,0,0.125,0.25}
plus current holdings, with full covariance, expected funding and turnover cost.
Objective is expected simple return minus 20/2 times variance minus transaction
cost. This is exact optimization over the declared grid, not a continuous solver.
Global/per-asset/net/turnover/liquidity limits apply to every candidate. Invalid
inputs use a no-new-risk fallback; independent risk still validates it.

Engineering acceptance: hand-calculated joint accounting; PSD and future-mutation
tests; shared-equity admission; concurrent/conflicting submissions; pending reserve
and adverse-price recheck; lot rounding; partial fills/expiry/reversal; stale feed
and unknown-state freeze; checkpoint restore; deterministic ordering/replay.
Reject unsupported currency/margin modes. Same-clock events are consumed in a
declared stable sequence before decisions; every fill follows its decision.

The real-data smoke uses the already inspected January 1–7, 2025 cached mark/trade
bars for all three assets. Up to two additional public read-only funding requests
obtain ETH/SOL settlement reference prices; the BTC receipt is reused. Features
and mark availability remain modeled. Execution is the existing next completed-hour
trade-close/aggregate-volume proxy with 4 bps fees, 2 or 6 bps slippage, one-ms or
two-hour latency, two-hour order TTL and 1% participation. Exact paired repeats,
all-cash and independent accounting bridges are required. This week proves joint
engineering, not P75/P76 generalization, financial efficacy, exchange fidelity or
capital capacity. No M4 hierarchy is enabled by default.
