# XV1 — native price coverage

Acquisition is complete: **229,739 hourly bars, 13 native Binance USDⓈ-M IDs, 322 source ZIPs**. 246 ZIPs reused from hash-verified caches; 76 new ZIPs and their provider checksums. **152 requests, 2,433,934 received bytes, $0**. Core download 40.16 seconds; extension 57.51 seconds. All requests succeeded; all checksums/CRC/schema/order checks passed; no hourly gaps. No remaining request budget is used.

| Symbol | First hourly open UTC | Bars | No-trade bars | Cohort |
|---|---|---:|---:|---|
| BTCUSDT | 2020-01-01T00:00:00+00:00 | 59904 | 1 | core |
| ETHUSDT | 2020-01-01T00:00:00+00:00 | 59904 | 1 | donor |
| SOLUSDT | 2020-10-01T00:00:00+00:00 | 53328 | 1 | donor |
| XAUUSDT | 2026-01-01T00:00:00+00:00 | 7296 | 0 | core |
| XAGUSDT | 2026-01-07T10:00:00+00:00 | 7142 | 0 | core |
| NVDAUSDT | 2026-03-26T14:00:00+00:00 | 5266 | 0 | core |
| SPYUSDT | 2026-04-06T13:00:00+00:00 | 5003 | 0 | core |
| QQQUSDT | 2026-04-06T13:00:00+00:00 | 5003 | 0 | extension |
| BZUSDT | 2026-04-01T09:00:00+00:00 | 5127 | 0 | extension |
| AAPLUSDT | 2026-04-06T13:00:00+00:00 | 5003 | 0 | extension |
| CLUSDT | 2026-04-01T09:00:00+00:00 | 5127 | 0 | extension |
| TSMUSDT | 2026-04-06T14:00:00+00:00 | 5002 | 0 | extension |
| TSLAUSDT | 2026-01-28T14:00:00+00:00 | 6634 | 0 | extension |

All series end October 31, 2026 23:59:59.999 UTC. This is native trade-price variance, not cash equity/ETF history or mark variance. Gold archives begin January 1 despite the public January 5 launch date: the engine conservatively excludes boundaries through January 6 (date-only launch uncertainty). Partial intrahour launch bars remain flagged. Crypto launch dates are UNKNOWN for age-specific claims; first cached dates are not assumed listing dates. Zero-activity endpoints are ineligible; missingness is never filled.

[Full candidate/exclusion frame](../../artifacts/v2/xv-data-001/candidate_catalog.json) preserves all prior bounded candidates plus TSM; no outcome-based replacement. Six extension IDs were frozen before prices/performance: QQQ, BZ, AAPL, CL, TSM, TSLA. Current-source survivorship/availability selection limits generalization. Authentic HIP-3 listing histories and dataset-use eligibility were not established in this bounded pass; no implication that interface terms ban a separate public API, or that 5,000 returned candles establish age.

[Source and receipt manifest](../../artifacts/v2/xv-data-001/sources.json), [request ledger](../../artifacts/v2/xv-data-001/receipts.json), [coverage](../../artifacts/v2/xv-data-001/coverage.json), [units/launch assumptions](../../artifacts/v2/xv-data-001/instruments.json), [license](../../artifacts/v2/xv-data-001/DATA_LICENSE.md). Raw inputs stay in ignored `.evidence/xv/raw/`; current file hashes, archive receipts and retrospective modeled availability are distinct.

Core launch/unit evidence: [XC contract report](CONTRACT_RULES_XC.md). Extension primary notices: [QQQ/SPY/AAPL/TSM, April 6](https://www.binance.com/en/support/announcement/detail/4cde981dc32d4268b7645e9d16e8d63a), [TSLA, January 28](https://www.binance.com/kk-KZ/support/announcement/detail/40c76b4deaa247f09774e5d1ee747cb8), [WTI CL / Brent BZ, April 1](https://www.binance.com/es-LA/support/announcement/detail/e7a10ca855524655ab3dea73add40ef4). Each timestamp/unit is frozen in instruments.json.
