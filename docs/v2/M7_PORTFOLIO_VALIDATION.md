# M7 shared-account replay — Stage 9

The BTC/ETH/SOL joint-account engineering boundary passes its tests and repeated
replay. This is one USDT ledger with one initial 10,000 balance, not the sum of
three independent portfolios. Broader financial/generalization acceptance remains
open; these results do not establish alpha or full historical venue fidelity.

[Frozen engineering protocol](M7_JOINT_PROTOCOL.md) ·
[foundation/golden tests](M7_FOUNDATION_VALIDATION.md) ·
[complete results](../../artifacts/v2/m7-joint-week-001-r2/summary.json) ·
[run manifest](../../artifacts/v2/m7-joint-week-001-r2/manifest.json).
Implementation and evidence: Stage 9 on [draft PR #7](https://github.com/HowardLiYH/PopAgent/pull/7).
Reviewer: Codex self-review; independent review is still outstanding.

## Evidence and supported scope

The sample is January 1–7, 2025: 168 hourly mark/trade observations per asset,
63 funding settlements and 42 shared decision clocks. Each trial emits 504 expert
forecasts, scores 492 against 123 mature asset outcomes, and retains three final
aggregate outcomes pending because their endpoints are outside the week. Forecasts
and contexts reuse the same frozen M2 experts and training-only scaling. The joint
covariance uses only the latest 180 complete, mature four-hour return vectors.

All 21 policy/cost/latency trials ran twice with identical complete results; all
21 final checkpoints restored identically. The 81-test suite passes, including
hand-calculated accounting, PSD/future-mutation checks, atomic concurrent admission,
pending reserves, partial fills, reversals, expiry, stale event clocks and unknown
paper status. Stage 8 also passed GitHub offline CI. Explicit target views include
asset, long/short/flat, signed quantity/notional, allocation, leverage, margin mode,
expected funding/execution costs and a separate bound risk decision.

Two bounded public reads supplied the ETH/SOL settlement reference prices; the BTC
receipt was reused. No credentials, signed orders or paid sources were used.
Historical feature availability is modeled, and execution uses completed-hour trade
close and aggregate volume. Tick/lot sizes and maintenance fractions are explicit
engineering assumptions; historical Binance tier schedules are not certified.
The supported cross-account initial-margin envelope is conservative 1×. Isolated
margin, non-USDT conversion, dynamic universe admission and automatic liquidation
remain unsupported. Missing/stale/unknown state fails closed.

## Financial observations, not a strategy ranking

Base execution uses 4 bps fees and 2 bps slippage, with all policies subject to the
same account and risk limits. Passive/static policies intentionally have different
market exposure from prediction-based allocations; equal constraints do not make
them risk-matched. No annualized CAGR or significance claim is made for one week.

| Policy | Final equity, USDT | Fills | Fees, USDT | Funding, USDT |
|---|---:|---:|---:|---:|
| Cash | 10,000.00 | 0 | 0.00 | 0.00 |
| Passive equal-notional long basket | 10,114.09 | 3 | 1.50 | −5.63 |
| Past-volatility-scaled long basket | 10,111.07 | 41 | 1.88 | −5.70 |
| Full-feature single model | 9,829.24 | 23 | 3.63 | −1.17 |
| Equal forecasts | 9,977.12 | 1 | 0.50 | 0.00 |
| Fixed-share | 9,977.12 | 1 | 0.50 | 0.00 |
| Flat contextual | 9,977.12 | 1 | 0.50 | 0.00 |

All results reconcile initial equity plus mark/execution PnL minus fees plus funding.
For example, equal has −22.37712537007 price/execution PnL and .499263 fees, leaving
9,977.12361162993. The long basket gains mainly reflect its market exposure. The
forecast ensembles show no advantage in this sample; hierarchy is excluded after
the failed M4 promotion test.

Increasing slippage to 6 bps changes both execution costs and the optimizer's
declared expected cost input. Consequently trades can change and net PnL need not
be monotonic: the single-model policy loses less under the higher-cost setting.
This is a policy-plus-execution sensitivity, not an identical-trades cost-only
experiment. Two-hour latency yields no fills under the two-hour TTL at this bar
cadence. Mark shocks, fee/funding shocks and supplied-rule margin states are logged
separately; they are scenarios, not observed forced liquidations.

## Gate decisions and reproducibility

P73/P74/P77 pass within the conservative joint paper scope. P71/P72 and local S04
were validated in Stage 8. P70 remains partial for currency conversion/dynamic
universe scope. P75 has the seven-policy engineering comparison but still needs
longer risk-matched evidence; P76 held-out asset/time generalization is not done.
G7's shared-account invariants pass, while its full comparative acceptance remains
**inconclusive**. No capacity tier or large-capital deployment is certified.

The first local run was followed by a log-format revision adding complete target
risk/cost views and aligning baseline weight logs with the prediction actually used.
No forecast, sizing policy, fill or financial metric changed: all 21 summary records
are identical. [Reproduction record](../../artifacts/v2/m7-validation-001/reproduction.json).
The published `r2` is the complete audit version. Code snapshots, input receipt and
model hashes, event fixture and all compressed result logs are included. Every log
was decompressed, typed records validated and joint checkpoint restored before
publication: [audit](../../artifacts/v2/m7-validation-001/publication-audit.json).

```sh
python tools/v2/run_joint.py PATH_TO_SEED NEW_OUTPUT_DIRECTORY
python tools/v2/check.py
```

External data/API spend: $0. Local compute/storage remain resources. Continue M5
learning controls, data feasibility and capacity/recovery work, with longer utility
studies separately declared and the unseen confirmation window still disabled.
