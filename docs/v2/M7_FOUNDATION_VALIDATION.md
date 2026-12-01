# M7 joint portfolio foundation — Stage 8

81 offline tests pass, including 12 new joint-account/optimizer cases. Ruff lint
and formatting pass. [Protocol](M7_JOINT_PROTOCOL.md), [test evidence](../../artifacts/v2/m7-foundation-001/tests.xml),
implementation on [draft PR #7](https://github.com/HowardLiYH/PopAgent/pull/7).

The three-asset engine owns one ledger and shared state version. A locked admission
checks all targets before any OMS changes, reserves the worst intermediate exposure
for partial completion, and rolls back the whole admission if any leg rejects.
Conflicting concurrent batches cannot spend the same collateral. Exact retries are
idempotent, stale versions fail and returned state cannot mutate the authority.
Outstanding orders and conservative execution costs reduce available risk budget.
Fill-time checks include adverse prices, price/mark gaps and stale original event
times, rather than treating a late receipt as fresh market data.

Hand calculation: from 1,000 USDT, buy 2 BTC at 100, sell 5 ETH at 20 and buy 10 SOL
at 5, paying 0.1% fees. Fees total .35. Marks 110/18/4 contribute +20/+10/−10;
equity is 1,019.65. A 1% funding settlement at the entry reference prices contributes
−2/+1/−.5, leaving **1,018.15**. The one ledger reproduces this exactly. It never
creates three independent initial balances. Restore and continuation reproduce
the same complete checkpoint, including pending batches and fills.

Past-only covariance uses complete observations, diagonal shrinkage and a positive
ridge; duplicate clocks and insufficient coverage fail. Mutating future returns
does not change the estimate. Joint correlation changes optimal exposure in an
independent constraint test. The bounded three-asset grid optimizer includes signed
expected funding, covariance risk, turnover costs and gross/net/per-asset/liquidity
limits. Invalid inputs propose zero exposure, subject to independent risk approval.
The solver is exact over the declared grid, not a continuous optimum.

The supported margin calculation is a conservative 1× cross-account envelope plus
supplied maintenance fractions. Exact joint price/fee/funding shock tests pass;
currency conversion, isolated margin and unknown venue liquidation/tier mechanics
remain unsupported. Unknown paper execution status freezes admission and consumption
until explicit ledger-hash reconciliation; no blind retry or exchange-status claim.
The runtime is one process with a local lock, not a distributed transaction system.
If existing exposure breaches a cap, admission fails closed; automatic venue
liquidation or emergency unwinding is not implemented.

The existing single-asset OMS now removes fully filled orders from its active set.
Its exported checkpoint format and financial rules are unchanged. Existing 69 V2
tests continue to pass. Frozen live pilot code/settings are untouched.

P71/P72 and scoped S04 are validated. P70/P73/P74/P77 have implementation and golden
fixtures but remain open pending the full shared BTC/ETH/SOL replay and evidence.
G7 is not yet accepted, and P75/P76 efficacy/generalization require larger separate
studies. Next: two bounded public funding-history reads, then deterministic joint
replay on the existing free one-week sample. External spend remains $0.
