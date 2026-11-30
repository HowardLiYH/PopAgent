# Hyperliquid pilot: free collection active, full strategy still gated

Setup date: November 30, 2026. This is a separate Hyperliquid BTC/ETH/SOL feasibility pilot. The Binance automation remains paused. External data/API/cloud spending is **$0**; no wallet, credentials or exchange orders were used.

## Observed data access and engineering checks

- Official public mainnet and testnet metadata requests succeeded for BTC, ETH and SOL.
- The frozen initial sample contains **4,987 closed hourly candles and 4,989 hourly funding events per asset**, spanning candle opens from May 6, 2026 05:00 UTC through November 29, 2026 23:00 UTC. There are no internal hourly candle/funding gaps or duplicate canonical funding hours in that sample. Different counts reflect two extra funding observations used for past-only alignment.
- A later refresh successfully added 15 closed hours per asset. Retaining older observations locally can grow the local candle history beyond the endpoint's rolling 5,000-candle limit; it does not create historical flow or additional usable rows retroactively.
- The bounded live smoke check stored **1,138 unique trades** without reconnecting. The continuous collector subsequently started and its heartbeat and trade counts advanced for all three assets.
- Two sampled trades, one of each side, matched public fills marked `crossed=true` on coin, timestamp, trade ID, price, size and side. This supports interpreting B as buy aggressor and A as sell aggressor, but is a small schema check, not proof of completeness.
- A completed minute, **15:35:00–15:36:00 UTC**, reconciled against independent official one-minute candles: BTC **560** trades and **35.57205 BTC**, ETH **230** trades and **294.8999 ETH**, SOL **198** trades and **9,305.86 SOL**. Counts match exactly and volumes match within floating-point tolerance. This validates the aggregation path on that minute only. No complete hourly flow interval was available at setup.
- All **16 deterministic tests pass**, including causal monthly fitting, numerical ridge equivalence, actual-time funding availability, pagination, duplicates/conflicts, rollback, tamper detection, incomplete flow rejection, and signed oracle-based funding/accounting.

Evidence: [access](access_probe.json), [frozen input hashes](history_manifest.json), [trade-side check](side_validation.json), [minute reconciliation](minute_reconciliation.json), [tests](implementation_validation.json), and [current coverage/status](status.json). Raw responses and trade records remain local. No wallet identifiers are included in published reports.

## Immediate exploratory forecast result

The protocol was published before observing outcomes. The diagnostic uses price-only (A0), price-plus-funding (A1), their equal two-forecast mean, and zero. It deliberately uses a separate 3,000-row training minimum to allow a diagnostic inside the native history window. The full three-component candidate still requires 5,000 matched usable rows.

There are **359 matched four-hour decisions per asset**, from October 1, 2026 00:00 UTC through November 29, 2026 16:00 UTC. October fits use 3,372 training rows; November fits use 4,116. The last training label is available strictly before each monthly boundary. Preprocessing uses training observations only.

The table shows the percentage reduction in mean squared prediction error relative to predicting zero return. Positive is better; negative is worse. These are forecast-error percentages, **not investment returns**.

| Asset | Price only | Price + funding | Equal mean of two |
|---|---:|---:|---:|
| BTC | -0.532% | -1.101% | -0.770% |
| ETH | -1.048% | -0.044% | -0.426% |
| SOL | -0.483% | -0.369% | -0.391% |

All six family-adjusted intervals for A1 or the two-forecast mean versus A0 include zero. The bootstrap uses shared daily resampling across assets, seven-day circular blocks and 5,000 draws. Its estimand weights observed days equally; the last day has five eligible decisions, while the other days have six. This short exploratory window provides no clear evidence that the additional funding inputs improve forecasts.

This test does not evaluate the original three-component model because historical signed flow is absent. Its targets use trade-candle opening prices, rather than the original Binance mark-price series. It reports no net returns, Sharpe ratio or CAGR because an exact funding-inclusive backtest needs historical settlement oracle prices and a separately specified execution model. The result is neither a profitable-strategy claim nor proof that the full model cannot work.

Reproduction outputs: [metrics](diagnostic_metrics.csv), [historical forecasts](historical_diagnostic_forecasts.csv), [monthly fit audit](diagnostic_fit_audit.csv), and [adjusted intervals](diagnostic_results.json). The frozen sample cannot be reconstructed indefinitely from the rolling API alone; local retained data and published hashes identify the actual observations used.

## Running state and limits

The local collector runs continuously while this computer is awake and connected. The separate automation **Hyperliquid free pilot health** (`hyperliquid-free-pilot-health`) runs hourly at minute 7 to check the collector, refresh closed candles/funding, verify integrity and publish compact checkpoints daily or at the first fully reconciled hourly flow coverage for all assets. It does not resume Binance or activate a model. Scheduled supervision consumes existing Codex app capacity; no external cloud service is provisioned.

The collector retains evidence until a **5 GB local limit**, then stops without deleting it. This is a bounded collection pilot, not a promise of indefinite raw-tick storage. A longer collection campaign needs a reviewed retention/archive plan. Sleeping/offline time and reconnects remain visible; they are not silently repaired with invented zero flow.

**Zero forward predictions and zero simulated trades exist at setup.** Both live-export files contain headers only. The paper ledger is tested engineering code; no production forward execution loop is activated in this feasibility version. Full-model activation still requires sufficient matched price/funding/flow history, validated settlement-oracle evidence and a separately frozen forward protocol. Without an independently validated archive, collecting 5,000 hourly flow observations alone takes about 208 days, before warm-up, missing hours and monthly fit cutoffs. Do not buy data based on this diagnostic.

Stages are in [draft PR #5](https://github.com/HowardLiYH/PopAgent/pull/5): [protocol](https://github.com/HowardLiYH/PopAgent/commit/56e20b1298f858093c99b9c732f0b78fc0654df3), [implementation and validation](https://github.com/HowardLiYH/PopAgent/commit/c66bfd1c81fc8c9299c35c1c10a8ebee42d626d7), followed by observed results and operating evidence. This PR is stacked on the earlier free-pilot branch so its diff contains only the separate Hyperliquid work.
