# Funding settlement acquisition — fixed scope before download

Collect only BTCUSDT, ETHUSDT and SOLUSDT funding settlements from January 1,
2025 through November 1, 2026 exclusive. These dates match the already cached M2
price/forecast period; no asset or date selection depends on new financial results.
Purpose: remove the remaining historical network dependency for longer joint
replays. This acquisition does not run a model or inspect strategy returns.

Use the existing read-only whitelist client and explicit current user permission.
There are 22 calendar-month windows per asset, 66 GET requests, limit 1,000,
20-second request timeout and 5 MB response cap each. Pause one second between
requests; no automatic retries, credentials or signed/order routes. Preserve
completed receipts on a transport failure; a deliberate resume validates existing
files and requests only missing months. A completed manifest is immutable.

Binance's [official funding-history documentation](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data)
was checked November 30, 2026: start/end timestamps are inclusive, results ascend,
limit is at most 1,000, and markPrice is the price associated with the funding fee.
The current page specifies 100 requests/5 minutes/IP for limits above 200; this
66-request acquisition fits that bound. Public access does not by itself certify
redistribution rights for unrestricted bulk datasets; publish this small research
receipt sample with attribution and avoid a separate data service.

Validate symbol, timestamps, finite rates, positive settlement marks and uniqueness.
Reject empty/truncated responses and unsupported nonregular rate types. Retain
exact event timestamps, including observed millisecond jitter. Report nominal
interval changes/gaps; do not fill missing settlements or infer historical arrival
latency from today's receipt time. Reconcile all 21 previously published funding
records per asset without overwriting them. No historical maintenance-tier or
liquidation fidelity follows from these funding references.

The subsequent financial-utility protocol must separately freeze policy variants,
portfolio/risk/optimizer parameters, chronological windows, costs, uncertainty and
promotion rules before strategy evaluation. Already examined historical periods
remain exploratory; they cannot become an untouched final confirmation set.
Cost is $0. No new collector/service/schedule or frozen-pilot changes.
