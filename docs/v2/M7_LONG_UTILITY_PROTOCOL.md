# Longer joint financial-utility protocol v1 — before strategy evaluation

Run identity: `m7-long-utility-001`. This is an exploratory extension of the validated
joint engineering replay, addressing L46/P75. It cannot certify alpha or satisfy the
untouched confirmation/generalization requirements by relabeling examined history.

## Inputs and chronological windows

Use the existing immutable M2-r4 four-expert predictions and pre-2024-trained model
versions for BTCUSDT, ETHUSDT and SOLUSDT. No refit, new model selection or threshold
tuning. Historical price/feature sources retain their seed-manifest hashes. Funding
comes from `binance-funding-history-001`, with actual provider settlement timestamps
and associated marks, preserved exactly. Features retain their original causal
funding lag; newly downloaded future settlements never enter forecasting inputs.

Two independent account runs: January 1, 2025–January 1, 2026 exclusive, and January
1, 2026–November 1, 2026 exclusive. Reset initial capital and gates at each start.
Use the same four-hour grid, five-minute modeled data availability and strict-before
feedback semantics as the engineering week. Prior covariance/context statistics
use only eligible past rows. Final pending outcomes stay pending. If the immutable
forecast file lacks a scheduled row at a data boundary, log common abstention;
do not fit or manufacture the missing forecast from a future outcome.

## Fixed policy/control budget

Nine policies, three execution profiles, two periods: **54 trials**.

1. Cash, no allocation.
2. Passive long: initial .125 notional weight per asset, hold base quantities;
   report as a natural-exposure reference, outside matched-policy claims.
3. Static risk-scaled long: inverse past volatility, gross at most .375, asset .25.
4. Static momentum: sign of causal 24-hour mark return, .125 per asset before caps.
5. Single full-feature model: the fixed `perp_ridge` expert.
6. Equal expert weighting.
7. Fixed-share.
8. Flat contextual gate.
9. The original frozen M4 hierarchy, included as a research comparison only.

The four-expert registry, contextual feature scaling and all gate settings remain
as previously frozen. Hierarchy uses the M4 local/domain rule with no retuning;
it is not enabled in the pilots or made a new default.

All predictive policies use the same grid mean/variance/funding/turnover-cost
optimizer, risk aversion 20 and two ±30%/40%/50% asset stress scenarios. Proposed
weights obey gross .375, absolute net .375, per-asset .25, turnover 1 and stress-loss
.15 limits. Static-risk and momentum proposals use those same exposure ceilings.
For every active policy except the natural passive reference, scale proposed
weights downward if needed so predicted four-hour standard deviation is at most
.005. Never scale up an optimizer proposal. Covariance uses the last 180 strictly
mature complete four-hour returns, minimum 30, .2 diagonal shrinkage and 1e−10 ridge.
These are common *risk-budget ceilings*, not identical realized volatility, beta,
turnover or average exposure. Report those quantities instead of claiming exact
risk matching. The independently validated engine retains its conservative hard
caps (.75 gross, .50 net, .30 per asset) and pending-fee reserves for all policies;
it may reject target transitions or drifted states. No new emergency-unwind rule.

Initial cash 10,000 USDT, 1× conservative cross-account envelope, same engineering
precision/minimum sizes as the week study. No audited historical venue tiers or
liquidation fidelity is claimed. The passive reference is subject to the same hard
engine boundary; record any rejected admission or breach explicitly.

Execution profiles: fee .0004, adverse slippage .0002 or .0006, one-ms latency; and
fee .0004/slippage .0002 with two-hour latency. All use the existing bar-close/base-
volume proxy, 1% participation and two-hour TTL. The latency/TTL profile can yield
no fills; report that limitation. Higher slippage also changes expected optimizer
cost, so its policies need not produce the same trades.

## Endpoints and fixed comparisons

Report every trial: hourly marked equity, total net return, drawdown, fees, funding,
price PnL bridge, turnover, long/short/gross/net exposure, predicted risk, realized
volatility, pending/unfilled/rejected orders, stressed margin and CPU/storage cost.
Annualized summaries require at least 30 days, explicitly using 365-day continuous
crypto sampling. Calendar duration alone is not an independent sample count.

Primary L46 comparisons: hierarchy versus fixed-share and flat contextual on paired
four-hour net equity returns, separately for both periods and each cost profile.
Secondary declared comparisons: fixed-share/contextual versus equal; each predictive
policy versus cash, static-risk and single-model; passive/momentum as descriptive
references. Forecast MSE remains separate from investment returns.

Use 2,000 paired moving-block bootstrap draws, seed 20261204, block length 42
four-hour observations (seven days), circular indexing; resample aligned policy
returns together within a period. Report pointwise 95% intervals and all tested
comparisons. No simultaneous-coverage or independent-asset claim. Also report
monthly outcomes and daily regression exposure to the same cached BTC mark return
with an intercept. The intercept is descriptive; it is not a causal alpha claim.
Do not select dates, costs, policies or endpoints after observing the results.

For this exploratory continuation decision, meaningful net improvement means the
paired lower interval exceeds .000025 per four-hour observation, drawdown is no more
than two percentage points worse, turnover no more than 2× its comparator, and CPU
no more than 2×. A missing/zero baseline for a ratio is reported as unassessable.
Every required period/base-and-high-cost comparison must pass before calling a
candidate worth independent confirmation; the no-fill latency sensitivity remains
explicit. Even a pass cannot reverse M4/M5 promotion decisions or enable deployment
without new independent evidence. Failures/inconclusive findings are valid outcomes.

## Validation and artifacts

Before the full run, preserve byte-identical defaults for the existing engineering
week and test the new window selection, common abstentions, risk-cap scaling and
causal funding boundary. Repeat each trial or verify exact complete replay identity;
restore all final shared-account checkpoints. Use a separate serial reference for
risk scaling and covariance invariance. No comparison accepts unreconciled equity.

Publish source/config/data hashes, all numerical summaries, paired comparisons and
compact decision/weight/fill/equity records. Shared immutable expert forecasts and
market events can be referenced once rather than copied for every policy. Preserve
complete local checkpoint/journal hashes and verify restore before compact export;
full raw checkpoint copies may stay local if their duplication would materially
inflate the repository. This storage choice is fixed before the run and must not
omit losing trials, rejected intents or missing observations.

External cost $0; no new network requests are needed for these inputs. No new
service, collection schedule, orders, credentials or frozen-pilot modification.
P76 remains open: these assets/windows have already been examined and are not an
untouched transfer/generalization benchmark.
