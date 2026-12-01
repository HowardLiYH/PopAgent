# C2 settlement clarification and dataset readiness

**Clarification complete; exact TradFi backtesting remains blocked.** No new market request or financial replay was made. The original39 XP runs and June25 suffix rule remain immutable. The retained15,060 event records were hash-checked and independently audited, without classifying events from their rate sign or timestamp proximity.

## Exact unresolved records

XAUUSDT, XAGUSDT, CLUSDT and BZUSDT each lack the nominal June24,2026 04:00UTC event (1782273600000ms). Missing means unobserved, not zero funding. Their old complete-suffix restriction stays June25.

Five equity/ETF symbols contain **ten same-hour pairs**, two pairs per symbol. Both original event identities and their separate effective/actual receipt timestamps are retained in the readiness manifest. The daily times below are UTC; millisecond offsets remain intact in JSON.

| Instrument | Pair hours (UTC) | Classification |
|---|---|---|
| AAPLUSDT | 2026-05-11 00:00, 2026-08-10 00:00 | UNKNOWN |
| NVDAUSDT | 2026-06-04 00:00, 2026-09-10 00:00 | UNKNOWN |
| QQQUSDT | 2026-06-22 00:00, 2026-09-21 00:00 | UNKNOWN |
| SPYUSDT | 2026-06-18 00:00, 2026-09-18 00:00 | UNKNOWN |
| TSMUSDT | 2026-06-11 00:00, 2026-09-16 00:00 | UNKNOWN |

## Source and accounting decision

[Official connector schema](https://github.com/binance/binance-connector-js/blob/master/clients/derivatives-trading-usds-futures/src/rest-api/types/get-funding-rate-history-response-inner.ts) documents actual associated funding `markPrice` and `rateType` Regular/Special. That documentation is not evidence that our historical archive rows have these fields. [Dividend methodology](https://www.binance.com/en/support/faq/detail/7ced719b5e9a4859a1864c2fe657309f), published April14 and revised October1,2026, describes US special funding immediately after ordinary20:00ET settlement on the prior calendar day, with19:30 reduce-only and20:01 restoration. The current revision does not prove every historical event type or rule version.

For a signed linear quantity q held immediately before an event, rate r and actual settlement reference M, cashflow is -q*M*r. With special cash-dividend rate -D/M this becomes q*D; do not also book a stock dividend. A candle, trade close or current mark is not necessarily the actual event reference. Existing XP exact mode conservatively accepts only verified regular events; it is not extended with invented special-event history.

[Dated contract/source review](CONTRACT_RULES_XC.md) records gold/silver and equity vendor-data restrictions. [Vision terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md) retain third-party exclusions. We could not establish that TradFi mark-bearing API responses have the required research permission, so did not query/download them. A publicly documented API field is not permission. This is a source-rights stop, not a VPN or connectivity failure. No provider message was sent.

The smallest next source question: may these named contracts’ historical Binance-computed settlement references and Regular/Special classifications be used locally for noncommercial accounting research, with only aggregate results published, and can exact event references/inventory be supplied for these14 windows? Separate dated margin, fee, filter, session, roll and exceptional-event evidence is still needed for full venue fidelity. Native USDT perps are not cash equities or Hyperliquid HIP-3 contracts. Cross-venue/currency collateral cannot be shared implicitly.

## Evidence and verification

`artifacts/v2/full-c2-001/readiness.json` gives per-contract missing references/types, stable-interval gaps, distinct event instants, pair identities, clocks, units and exact-mode blockers. Independent gap/duplicate/conflict/type tests pass; **233 V2 tests pass**. This audit does not infer an exhaustive exceptional-event inventory from a nominal grid. Full price/funding/option readiness remains linked to XV/XP/C1; no source-count-only readiness claim.

Reproduce offline: `PYTHONPATH=. python tools/v2/audit_full_settlement.py --output .evidence/owner-c2-audit` after restoring XP funding inputs by [XP restore instructions](XPR_REPRODUCE.md). The command requires a new output directory; choose a fresh path for each reproduction. The new small archive includes the exact input, code and audit; its public manifest and tested restore are in this run. No raw settlement records are published.

C1 merged [PR40](https://github.com/HowardLiYH/PopAgent/pull/40) at3e0de88c, CI46708679307/46708641044 passed. Canonical66/126 remains pending final exact-acceptance reconciliation. D08 original HL matching gate remains blocked/inactive; D06 collector measurements are not replaced by historical-file counts.
