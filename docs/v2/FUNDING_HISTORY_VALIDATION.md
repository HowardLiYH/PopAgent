# Historical settlement cache — Stage 15

The fixed 66-request acquisition completed successfully for **$0**, covering
BTCUSDT, ETHUSDT and SOLUSDT from January 1, 2025 through November 1, 2026 exclusive.
Each asset has **2,007 settlements**, for **6,021 total records**. All 22 monthly
receipts per asset are retained with request/receipt times and response hashes.

The independent audit matches every timestamp to the complete expected eight-hour
settlement grid. There are no missing or duplicate nominal settlements. Exact
provider timestamps are preserved; deviations from the nominal grid are at most
26 ms. This jitter is not a measurement of historical publication latency. Rates
are finite, settlement reference prices are positive, and all 21 records per asset
from the previously published engineering week match exactly in time, rate and mark.

- [Acquisition protocol](FUNDING_ACQUISITION_PROTOCOL.md)
- [Dataset manifest](../../artifacts/v2/binance-funding-history-001/manifest.json)
- [Coverage](../../artifacts/v2/binance-funding-history-001/coverage.json)
- [Independent grid/hash audit](../../artifacts/v2/funding-history-validation-001/audit.json)

The local price/feature cache and these settlement references cover the planned
longer historical portfolio study. That study can now run without Binance network
access. Historical receipt availability, venue maintenance tiers, liquidation
mechanics and unrestricted data-service redistribution are not certified by this
cache. No model was fitted and no strategy PnL was inspected during acquisition.
The frozen Binance forward paper test still requires ongoing live public access.

Downloader/contract validation passes **96 offline tests**. Frozen pilot sources,
calendars and journals were not changed. The next step is the separately frozen
[longer utility protocol](M7_LONG_UTILITY_PROTOCOL.md), followed by runner validation
before strategy evaluation. These already examined historical dates remain
exploratory and are not the reserved final confirmation period.
