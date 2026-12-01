# XP4 funding coverage and accounting eligibility

132 fixed requests completed: **71,877 received bytes, $0**.66 ZIP/checksum pairs
verified. Existing70 native symbol-month objects include4 September TradFi archives
and66 crypto API receipts.15,060 exact-timestamp records retained, with source file,
row identity, receipt, raw signed rate, interval, reference and classification.

| Contract | Cross records | Missing nominal | Same-hour extras | Unknown type | Actual reference missing |
|---|---:|---:|---:|---:|---:|
| BTCUSDT | 624 | 0 | 0 | 0 | 0 |
| ETHUSDT | 624 | 0 | 0 | 0 | 0 |
| SOLUSDT | 624 | 0 | 0 | 0 | 0 |
| XAUUSDT | 1247 | 1 | 0 | 1247 | 1247 |
| XAGUSDT | 1247 | 1 | 0 | 1247 | 1247 |
| NVDAUSDT | 638 | 0 | 2 | 638 | 638 |
| SPYUSDT | 638 | 0 | 2 | 638 | 638 |
| QQQUSDT | 638 | 0 | 2 | 638 | 638 |
| AAPLUSDT | 651 | 0 | 2 | 651 | 651 |
| TSMUSDT | 638 | 0 | 2 | 638 | 638 |
| TSLAUSDT | 624 | 0 | 0 | 624 | 624 |
| CLUSDT | 1247 | 1 | 0 | 1247 | 1247 |
| BZUSDT | 1247 | 1 | 0 | 1247 | 1247 |

The four metals/energy series have4-hour cadence and each omit June24,2026 04:00UTC.
The initial8-hour-only audit incorrectly missed these gaps; its results are retained
as `xpr-funding-001` and superseded by the interval-aware `xpr-funding-001-r2` audit.
No new download or retry was used. Stable cadence gaps and source interval changes
are audited; exact seconds/milliseconds are never rounded in cash accounting.

Before any portfolio scores, [source admission](../../configs/v2/xpr_replay_sources.json)
freezes a complete-suffix rule: affected assets cannot enter until June25 00:00UTC.
Other assets keep the original April7–October31 dates. The account is never reset on
universe entry. This permits a restricted operational13-instrument proxy path, not
a complete13-contract financial backtest covering the whole original window.

2025 BTC/ETH/SOL each have1,095 ordinary events with actual positive settlement
references and explicit Regular classification. Verified-funding and proxy runs
remain separate; native trade valuations and supplied research margin rules mean
even verified funding inputs do not establish exchange-accurate complete P&L.

All TradFi events have unknown classification and no actual settlement reference.
Negative rate or proximity to a regular event does not establish Special semantics.
Two distinct same-hour extra records per NVDA/SPY/QQQ/AAPL/TSM are retained. No
shareholder dividend is separately booked. Exceptional-event and corporate/roll
completeness remains unverified; exact TradFi financial mode stays BLOCKED.

Proxy settlement uses last eligible native close published strictly before the event,
within1h+5min; absent/stale reference fails an exposed replay. Every observed rate
is charged once using the position held strictly before its effective timestamp.
The nominal-grid audit is not proof that unobserved exceptional events do not exist.

Public source: [Binance Vision terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md),
noncommercial native-rate historical research under CC BY-NC-SA4.0. No new vendor
marks/index, credentials, orders, services, retries or schedules. Old API receipts
are reused with immutable hashes, not described as current historical live receipt evidence.

Complete raw responses, failed first audit, accepted audit and normalized records
are local with archive/restore manifests. No raw rows are uploaded; this is not a
remote backup. Source byte costs are separate from CPU/local disk. All requests
remain in the exact frozen plan; unused XP quota is closed, not a new-study budget.

XP2 merged[#33](https://github.com/HowardLiYH/PopAgent/pull/33), main5c995945;
CI46684116127/46684086817 passed. The data adapter regression tests specifically
detect a4-hour missing event, preserve same-hour rows and reject future proxy prices.
XP3 historical outcomes are next; no model or financial promotion from this audit.
