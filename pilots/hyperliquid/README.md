# Hyperliquid free pilot

This is an independent data-feasibility pilot for BTC, ETH and SOL using public Hyperliquid mainnet data. The Binance experiment stays paused and unchanged. No wallet, exchange credentials, order submission, paid API or AWS requester-pays download is used.

**Setup complete:** [observed results and operating status](results/SETUP_REPORT.md), [machine-readable status](results/status.json), and [draft PR #5](https://github.com/HowardLiYH/PopAgent/pull/5). Free continuous collection is active locally. The first historical price/funding diagnostic does not beat a zero-return forecast on MSE for any asset/model; full-model forward trading remains gated.

Stage 1 freezes `protocol.json` before evaluating model outcomes. Stage 2 adds acquisition, a continuous trade/context collector, coverage reconciliation, an exploratory price/funding diagnostic, and tested paper-accounting primitives. Stage 3 publishes real observations, diagnostic results and local operating status.

The original equal mean of three forecasts is **not ready for a new forward performance test**. The native endpoint supplies at most 5,000 candles, before warm-up/labels; the original minimum is 5,000 usable training rows. Historical signed flow and settlement-time oracle prices also need verification. Public trade-stream collection starts building an independent history. A disconnected or unreconciled hour cannot become a zero-flow observation.

An immediate diagnostic compares price-only, price-plus-funding, their two-forecast mean, and zero on matched historical periods. Its separately declared minimum of 3,000 training rows permits evaluation within the native history window. This is an exploratory forecast test, **not** the three-component equal model, a real forward prediction record, or a profitability backtest. Hyperparameters and cutoffs are fixed before outcomes. Missing historical oracle prices prevent claiming exact funding-inclusive trading returns.

Official references: [read endpoints](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint), [perpetual funding history](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals), [stream schemas](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/websocket/subscriptions), [hourly oracle-based funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding), and [historical archive costs and coverage](https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data). The official S3 archives have requester-paid transfer costs; this zero-spend pilot does not access them.

## Run locally

Python 3.11+, using `requirements.txt`. In the verified local installation use `/usr/local/bin/python3`, `SSL_CERT_FILE=/etc/ssl/cert.pem`, and `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`. TLS verification remains enabled. From the repository root:

```sh
python pilots/hyperliquid/pilot.py bootstrap
python pilots/hyperliquid/pilot.py stream --seconds 60
python pilots/hyperliquid/pilot.py side-check
python pilots/hyperliquid/pilot.py diagnostic
python pilots/hyperliquid/pilot.py start
python pilots/hyperliquid/pilot.py refresh
python pilots/hyperliquid/pilot.py status
python pilots/hyperliquid/pilot.py verify
python -m unittest discover -s pilots/hyperliquid -p 'test_*.py' -v
```

`bootstrap` freezes the initial historical sample ending November 30, 2026 00:00 UTC. Reruns verify that sample rather than selecting a new test window. `refresh` adds closed candles and hourly funding without overwriting existing observations. Actual funding event timestamps determine availability; rounded timestamps are used only for cadence checks. The diagnostic uses no Binance code or data.

`start` launches a detached local WebSocket collector with a single-process lock; it is not a cloud service. It collects public trades and samples current asset contexts every five seconds. No subscription to account/private streams is used. `side-check` uses publicly returned trade participants to match the stream side to a public fill marked `crossed=true`; public reports omit wallet addresses. Duplicate `(coin,time,tid)` records are ignored only if their payloads match exactly. Schema changes, conflicting data or the 5 GB local evidence budget halt collection. Transient disconnects trigger bounded backoff and leave explicit gap records. Full-hour trade count and volume must reconcile with official candles before flow is usable, even after reconnection.

The process depends on this computer staying awake and connected. There is no automatic OS login service. `stop` writes a stop request; `start` will not remove an explicit stop or integrity halt. Local raw data, the database and process logs live under ignored `state/`. `verify` checks the event chain, record hashes and retained REST response bodies. These are local integrity checks, not independently attested market records. A bounded stream sample establishes connectivity, not complete hourly coverage.

`results/historical_diagnostic_forecasts.csv` contains historical out-of-sample forecasts. `forward_predictions.csv` and `simulated_trades.csv` remain headers only during feasibility. `ledger.py` contains independently tested accounting primitives, not an activated forward trading engine. No performance calendar starts until a separate full-model forward protocol is frozen after the data gates pass. Do not lower the 5,000-row full-model threshold, invent historical flow, or use current oracle values for missing settlement oracles.

The implementation and protocol are pinned by `source_lock.json`, and the database pins that lock at initialization. An intentional implementation revision must preserve the existing journal and document the change; never silently regenerate a lock to bypass a failure.
