# XP3 historical risk-to-portfolio replay

**Accepted run: xpr-replay-001-r2.**39 declared combinations completed, including
cash once per accounting/sample group.585,232 states reconcile exactly to a separate
inventory cashbook (maximum discrepancy0 USDT); internal tolerance1e-18. Every
saved command is re-executed with the same risk admissions, order states and hashes.

Cross sample April7–October31,2026: one10,000 USDT research account throughout.
Gold/silver/WTI/Brent enter only in their June25-and-later complete funding suffix;
other instruments retain the original calendar. Actual model/covariance warm-up can
delay entry further.13 instruments are eventually held together. The four missing
June24 rates still block a complete original-period13-contract accounting claim.

The separate2025 BTC/ETH/SOL reference uses proxy funding or verified ordinary
funding references in distinct runs. Both have native-trade valuation and supplied
research rules. No exchange-account fidelity, corporate-event completeness or alpha
is established. Final positions remain valued, without fictitious closing trades.

## Every fixed policy and cost result

R0 archived EWMA; R1 local HAR; R2 fixed age switch. P1 long; P2 trailing60-day
log-return signs. Base5bp fee+1bp adverse slippage; double10bp+2bp per leg.
Returns below are cumulative over the actual sample, not annualized returns.
Volatility is annualized executed-equity daily volatility, distinct from forecast
target variance and the exposure-only price-risk diagnostic in the complete JSON.

| Sample / mode | Policy | Risk | Cost | Return % | Ann. vol % | Max DD % | Fees USDT | Funding USDT | Expired |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| cross / proxy | P0 | cash | 1x | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 | 0 |
| cross / proxy | P1 | R0 | 1x | 1.662 | 10.81 | -9.30 | 17.817 | -20.542 | 0 |
| cross / proxy | P1 | R0 | 2x | 1.447 | 10.81 | -9.34 | 35.595 | -20.523 | 0 |
| cross / proxy | P1 | R1 | 1x | 1.924 | 10.26 | -8.02 | 78.374 | -13.725 | 0 |
| cross / proxy | P1 | R1 | 2x | 0.991 | 10.26 | -8.12 | 156.043 | -13.630 | 0 |
| cross / proxy | P1 | R2 | 1x | 1.796 | 10.00 | -7.91 | 79.453 | -25.305 | 0 |
| cross / proxy | P1 | R2 | 2x | 0.849 | 10.00 | -8.02 | 158.178 | -25.203 | 0 |
| cross / proxy | P2 | R0 | 1x | -1.100 | 10.51 | -8.66 | 113.340 | -83.362 | 0 |
| cross / proxy | P2 | R0 | 2x | -2.457 | 10.54 | -9.65 | 225.166 | -82.655 | 0 |
| cross / proxy | P2 | R1 | 1x | 1.518 | 9.65 | -7.77 | 153.921 | -34.362 | 8 |
| cross / proxy | P2 | R1 | 2x | -0.364 | 9.66 | -8.80 | 305.043 | -34.614 | 8 |
| cross / proxy | P2 | R2 | 1x | 0.664 | 9.62 | -8.60 | 161.161 | -21.870 | 1 |
| cross / proxy | P2 | R2 | 2x | -1.296 | 9.63 | -9.83 | 319.253 | -22.129 | 1 |
| crypto2025 / proxy | P0 | cash | 1x | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 | 0 |
| crypto2025 / proxy | P1 | R0 | 1x | -0.620 | 11.03 | -9.95 | 10.377 | -83.414 | 0 |
| crypto2025 / proxy | P1 | R0 | 2x | -0.742 | 11.03 | -9.96 | 20.740 | -83.355 | 0 |
| crypto2025 / proxy | P1 | R1 | 1x | -2.071 | 10.70 | -10.42 | 49.797 | -80.580 | 0 |
| crypto2025 / proxy | P1 | R1 | 2x | -2.653 | 10.70 | -10.53 | 99.298 | -80.342 | 0 |
| crypto2025 / proxy | P1 | R2 | 1x | -2.071 | 10.70 | -10.42 | 49.797 | -80.580 | 0 |
| crypto2025 / proxy | P1 | R2 | 2x | -2.653 | 10.70 | -10.53 | 99.298 | -80.342 | 0 |
| crypto2025 / proxy | P2 | R0 | 1x | 3.977 | 10.83 | -7.61 | 83.377 | -31.379 | 4 |
| crypto2025 / proxy | P2 | R0 | 2x | 2.933 | 10.83 | -7.92 | 165.930 | -31.300 | 4 |
| crypto2025 / proxy | P2 | R1 | 1x | 4.212 | 10.43 | -6.97 | 120.609 | -28.920 | 2 |
| crypto2025 / proxy | P2 | R1 | 2x | 2.709 | 10.43 | -7.24 | 239.488 | -28.811 | 2 |
| crypto2025 / proxy | P2 | R2 | 1x | 4.212 | 10.43 | -6.97 | 120.609 | -28.920 | 2 |
| crypto2025 / proxy | P2 | R2 | 2x | 2.709 | 10.43 | -7.24 | 239.488 | -28.811 | 2 |
| crypto2025 / verified funding | P0 | cash | 1x | 0.000 | 0.00 | 0.00 | 0.000 | 0.000 | 0 |
| crypto2025 / verified funding | P1 | R0 | 1x | -0.620 | 11.03 | -9.94 | 10.377 | -83.414 | 0 |
| crypto2025 / verified funding | P1 | R0 | 2x | -0.742 | 11.03 | -9.96 | 20.740 | -83.356 | 0 |
| crypto2025 / verified funding | P1 | R1 | 1x | -2.071 | 10.70 | -10.42 | 49.797 | -80.587 | 0 |
| crypto2025 / verified funding | P1 | R1 | 2x | -2.653 | 10.70 | -10.53 | 99.298 | -80.349 | 0 |
| crypto2025 / verified funding | P1 | R2 | 1x | -2.071 | 10.70 | -10.42 | 49.797 | -80.587 | 0 |
| crypto2025 / verified funding | P1 | R2 | 2x | -2.653 | 10.70 | -10.53 | 99.298 | -80.349 | 0 |
| crypto2025 / verified funding | P2 | R0 | 1x | 3.977 | 10.83 | -7.61 | 83.377 | -31.393 | 4 |
| crypto2025 / verified funding | P2 | R0 | 2x | 2.933 | 10.83 | -7.92 | 165.930 | -31.314 | 4 |
| crypto2025 / verified funding | P2 | R1 | 1x | 4.212 | 10.43 | -6.97 | 120.609 | -28.935 | 2 |
| crypto2025 / verified funding | P2 | R1 | 2x | 2.709 | 10.43 | -7.24 | 239.488 | -28.825 | 2 |
| crypto2025 / verified funding | P2 | R2 | 1x | 4.212 | 10.43 | -6.97 | 120.609 | -28.935 | 2 |
| crypto2025 / verified funding | P2 | R2 | 2x | 2.709 | 10.43 | -7.24 | 239.488 | -28.825 | 2 |

The results are mixed: cross-asset long controls are positive in this inspected
window; several trend controls lose their gains under doubled costs.2025 crypto
long controls lose money while its trend controls are positive. No direction or
risk-model setting is selected from these outcomes. The14-day paired calendar
intervals for non-identical model return contrasts include zero.7/28 sensitivities
are retained, rather than counting correlated asset rows as independent samples.

Realized volatility can exceed10% (for example about10.81% for cross P1/EWMA).
The allocation cap applies to its forecast covariance; overnight movement, covariance
error, costs and actual holdings differ. Maximum observed gross is0.991171; no
gross-above-one hourly observations. Account risk rejects proposals when current,
target and pending endpoint reservations plus2% gap/fees do not fit collateral.
No automatic liquidation is used. Rejections/abstentions and every expired order
are retained; the execution model is a conservative hourly first-print approximation,
without capacity, queue priority or actual historical tick/margin certification.

## Costs, settlement and independent accounting

Orders exist before their next-hour opening prices are read. Quantity comes from
the last eligible valuation and equity at proposal time. Fill-price concentration
and pending/margin reserves are rechecked; reductions of already drifted positions
are permitted. Fees are separate; adverse slippage enters the fill once. Price PnL
is signed quantity accounting, not weight times a reused daily return.

The identity is initial10,000 + realized/unrealized price/execution PnL - fees +
signed funding = equity. External flows are zero. The independent reference instead
tracks an inventory cashbook (subtract signed fill notional and fees, add settlement
cash, then add current inventory value). This checks every state, not only final PnL.

Funding uses effective-time held quantity. All distinct observed records are charged
once; strict earlier native close+publication eligibility defines the proxy reference.
Each run reports unknown-classification events, held events and all funding rows.
Verified crypto rates/references are not transported to TradFi. Source gaps, corporate
events, vendor/reference rules and actual exchange constraints remain blockers.

All runs include fixed-quantity funding reference sensitivities ±1%/±5%; the equity
change is the signed funding cashflow times the price perturbation, not an uncertainty
bound. Actual-versus-proxy crypto comparisons use identical quantities and events.
For example2025 P1/EWMA BTC actual-minus-proxy total funding is about+0.01184 USDT;
that small difference in these crypto inputs cannot validate stock-perp proxies.

Base runs also retain a fixed-intent doubled-cost calculation with identical fills/
quantities and exact adverse tick rounding. Reallocated doubled-cost runs can differ
because costs change equity, admission and later quantities; the diagnostic separates
that feedback from mechanical transaction costs. No claim that higher costs help
identical trades. Gross/net exposure, turnover, cash, positions, fees/slippage/funding,
forecast risk and exposure-only realized risk appear in [all results](../../artifacts/v2/xpr-replay-001-r2/results.json).
[Paired daily-return comparisons](../../artifacts/v2/xpr-replay-001-r2/paired_returns.json)
report daily basis points and7/14/28-day intervals, not wealth confidence bounds.

## Execution audit and restore

The first39-run execution (`xpr-replay-001`) is retained as superseded engineering
evidence: concentration was checked at proposal but was missing at the later fill.
A final audit added that check and exact tick rounding in fixed-intent cost stress.
All39 combinations were rerun with unchanged models, sample, source gates and costs.
The new price-drift regression test covers a fill that passes gross limits but fails
concentration. No outcome-based parameter tuning was performed.

Accepted implementation commit `2aec56e03d277e00bff60cc88c7f63e785b15444`; execution 182.03 seconds,
162,117,556 local bytes;0 new market requests, $0.
The complete source batch remains132 requests/71,877 bytes/$0 from XP4, now closed.
XP4 merged[#34](https://github.com/HowardLiYH/PopAgent/pull/34), main483192637;
CI46685547917/46685523439 passed. Source archive, exact config and admission hashes
are retained. Full native data and row evidence stay local; small reports/hashes are
published under native CC BY-NC-SA4.0 terms. These archives are not remote backups.

Restore accepted serialized runs with:

```sh
PYTHONPATH=. python tools/v2/restore_xpr_replay.py .evidence/xpr-replay-001-r2 --receipt /tmp/new-xpr-restore.json
```

This recomputes every risk admission, fill and funding state. Native input reproduction
additionally needs the canonical XV archive and the pinned funding objects. The complete
XP replay bundle includes those dependencies, source modules and accepted/full prior
rows. Use the [final input-restore helper and commands](XPR_REPRODUCE.md): each nested
archive is verified into its own new directory before hash-checked inputs are installed
without overwriting files in a pinned checkout.
Use new run/output IDs; never overwrite an old result. Old run001 reexecution requires
its original c79c227 source; do not expect updated guards to reproduce that obsolete run.

Decision: bounded offline risk-to-account integration works under explicit research
assumptions. Continue only the already authorized weekend/logger/planning tasks.
No model/direction promotion, no new acquisition, reserve opening or schedules.
