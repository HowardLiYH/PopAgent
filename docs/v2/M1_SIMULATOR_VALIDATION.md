# M1 deterministic BTC simulator validation

Engineering run `v2-tiny-btc-20261130` / artifact revision `m1-replay-20261130-r2`.
[V2 draft PR #7](https://github.com/HowardLiYH/PopAgent/pull/7), stacked on M0 audit.
[Manifest](../../artifacts/v2/m1-replay-20261130-r2/manifest.json) ·
[summary](../../artifacts/v2/m1-replay-20261130-r2/summary.json) ·
[40-test JUnit](../../artifacts/v2/m1-replay-20261130-r2/tests.xml).

G1 **passes for the disclosed single-asset offline engineering scope**. Forty V2
tests pass; Ruff lint/format pass. Independent golden expectations cover long/short,
weighted entry, partial close/reversal, fee/funding signs, external flows, no trade,
fixed-quantity leverage invariance and reserve. Reconciliation tolerance is 1e-18
settlement units using Decimal precision 40 for accounting. Ledger/OMS checkpoints
rebuild and reproduce continuation; corruption, conflicting duplicates and late
accounting events fail. Duplicate intent resubmission is idempotent. Risk binds the
approved target and state, rejects pending conflicting intents, checks staleness and
rechecks exposure/collateral at fill time. One pending intent is deliberately serial.

| Precommitted engineering control | Forecasts | Fills | Final equity | Bridge |
|---|---:|---:|---:|---|
| No trade | 11 | 0 | 10000.0 | unchanged initial collateral |
| Two-mark trend, signed 0.01 BTC target | 11 | 2 | 10000.0198677950 | 10000 + 0.033100 mark/execution PnL − 0.0132322050 fees |

Both runs repeated twice with byte-identical canonical results. Run artifacts include
forecasts, decisions, risk decisions, orders, fills, marked account states, outcome
array and restart state. **Both have zero matured four-hour outcomes**. The fixture is
about ten minutes of sampled receipts; the positive fraction of a dollar is not an
estimate of investment returns. There were no settlement events in this short sample;
zero recorded funding is not an assumption that historical funding was zero. Synthetic
golden cases validate the settlement accounting separately.

Receipt clocks drive a deterministic merge. Decisions occur strictly after context
receipt; fills require a later trade event and configured latency, with adverse price
rounding/slippage, 1% print participation and IOC remainder cancellation. The no-fill,
partial-fill, expiry and future-mutation checks pass. Labels require exact four-hour
mark endpoints and strict maturity. No same-bar open execution is supported.

Unsupported: executable order-book depth/queue priority, full exchange margin tiers,
liquidation/ADL, isolated margin, cross-currency collateral, rebates, realistic venue
price grids over arbitrary prices, historical settlement oracle reconstruction and
multi-asset simultaneous order admission. Missing/corrupt/unsupported inputs fail or
are excluded explicitly; these limitations prevent exchange-equivalence claims.

Commands:

```sh
python tools/v2/check.py
python tools/v2/run_replay.py artifacts/v2/hl-fixture-20261130 /tmp/new-v2-replay --revision <source-commit>
python -m trading_agents.v2 verify-manifest /tmp/new-v2-replay/manifest.json --root /tmp/new-v2-replay
```

The output directory must be new. Initial smoke `m1-replay-20261130` was superseded
locally by r2 after stronger fill-time exposure and resubmission checks; it is not an
additional scientific trial. G0 engineering inputs/contracts/decisions are now present;
F07 integration remains explicitly deferred to review. G2 real-data and all scientific
promotion gates remain open. Next: four-expert reduced runtime and frozen synthetic
controls, with real-data studies waiting for eligible mark endpoints.
