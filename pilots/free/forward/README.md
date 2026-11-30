# Frozen forward paper test

The rule is the unchanged equal mean of three forecasts, tested separately on BTC, ETH and SOL, with price-only, 0.5 long and zero-yield cash comparators. Each account starts flat with $10,000 of simulated equity. Monthly coefficient refitting follows the original fixed recipe; model settings are not tuned.

The fixed calendar starts **November 30, 2026 at 08:00 UTC (03:00 New York)** and ends 180 days later. All results before that start are historical or engineering fixtures, never forward performance. Delayed activation does not reset the calendar. See `protocol.json` for the immutable scientific and operating rules.

Stages are published separately: (1) this protocol, (2) runner and deterministic validation, (3) initialization, live-access smoke check, audit exports and recurring local run setup. Raw observations and SQLite state stay local. Compact checkpoints, predictions and simulated-trade exports can be published without raw market dumps.

**Access issue known before starting:** Binance's official futures endpoint returns HTTP 451 from this environment. Historical ZIPs can seed training but cannot replace current model inputs. The test must remain explicitly blocked until the same official feed is legitimately accessible. No prediction, fill, positive coverage or live-performance claim is inferred from a failed request.

Public API reference: [Binance futures market data](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data). The runner uses public GET endpoints only, requires no credentials and cannot submit exchange orders. Forward fills use a newly observed midpoint plus the fixed trading-cost assumption; they are simulation proxies, not executable fills or historical candle-open fills.
