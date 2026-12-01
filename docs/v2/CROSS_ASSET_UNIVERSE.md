# XA1 — current cross-asset instrument catalog

December 1, 2026. **Catalog audit complete; new financial-study eligibility is not
established.** [Machine-readable catalog](../../artifacts/v2/xa-universe-001/catalog.json),
[request receipts](../../artifacts/v2/xa-universe-001/request_receipts.json) and
[manifest](../../artifacts/v2/xa-universe-001/manifest.json). No account or order access.

Five successful public metadata requests received **1,499,248 bytes**, cost **$0**.
Receipts span 05:34:29–05:40:11 UTC. They establish identifiers at observation time,
not historical membership, continuous operation or the user's trading eligibility.
Raw responses remain ignored locally; wallet/deployer addresses are not published.

## Observed identities and retained exclusions

| Venue / namespace | Exact native identifiers in this bounded catalog | Economic category |
|---|---|---|
| Binance USDⓈ-M | `BTCUSDT`, `ETHUSDT`, `SOLUSDT` | Crypto perpetuals |
| Binance USDⓈ-M | `XAUUSDT`, `XAGUSDT` | Gold/silver-linked; exact vendor/spot/future constituents unresolved |
| Binance USDⓈ-M | `NVDAUSDT`, `TSLAUSDT`, `AAPLUSDT`, `MSFTUSDT`, `AMDUSDT` | Equity-linked perpetuals |
| Binance USDⓈ-M | `SPYUSDT`, `QQQUSDT` | ETF-linked perpetuals, distinct from cash indices |
| Binance USDⓈ-M | `CLUSDT`, `BZUSDT` | Energy-linked; exact reference contract/roll unresolved |
| Hyperliquid native | `BTC`, `ETH`, `SOL` | Native crypto perpetuals |
| Hyperliquid `xyz` | `xyz:GOLD`, `xyz:SILVER`, `xyz:NVDA`, `xyz:TSLA`, `xyz:CL` | Builder-deployed metals/equities/energy |
| Hyperliquid `xyz` | `xyz:SP500`, `xyz:XYZ100` | Index-linked; distinct identities and methodologies |
| Retained absent aliases | `xyz:SPY`, `xyz:QQQ`, Binance `NGUSDT` | Absent in the inspected namespace, not globally nonexistent |

**24 current identifiers verified; three exact aliases absent.** All 24 returned
contracts remain partial/unknown for a *new historical financial study*; **zero are
admitted for that use**. No market API returned a restriction. One separate direct
XYZ documentation request returned 403 and was stopped; this is not proof the
instrument itself is restricted. No other deployer universe was exhaustively audited.

The full Binance response contains 958 rows: 705 `PERPETUAL`, 249 literal
`TRADIFI_PERPETUAL`, and four quarterly contracts. Native Hyperliquid metadata has
235 rows; `xyz` has 150. These are response counts, not counts of currently tradable
or researched assets. HIP-3 namespaces were discovered with `perpDexs` before
requesting `metaAndAssetCtxs`; the native universe alone is insufficient.
[Binance schema](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data),
[Hyperliquid schema](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals).

## Identity and contract semantics

Canonical identity is `(venue, deployer_or_market, native_instrument_id,
metadata_version)`, where this version is the response SHA-256. Economic reference
is a separate field. A metadata hash provides integrity, not proof of economic-time
validity or immutable historical versioning. Future adapters must retain both.

Binance identifies SPY and QQQ as ETFs. `underlyingType=EQUITY` in exchange metadata
does not distinguish ETFs from individual stocks. SPY is the SPDR S&P 500 ETF Trust;
QQQ is the Invesco QQQ Trust. Neither identifier denotes the cash index. The XYZ
S&P 500 licensing disclosure supports an index-linked interpretation for `xyz:SP500`;
it does not establish that `xyz:XYZ100` is QQQ or the licensed Nasdaq-100.
[ETF definitions](https://www.binance.com/en-PH/academy/articles/tradfi-assets-you-can-trade-on-binance-futures),
[XYZ S&P disclosure](https://docs.trade.xyz/legal-and-disclaimers/s-and-p-500-disclaimers/).

All selected Binance rows report USDT quote/margin assets. Both inspected
Hyperliquid namespaces report collateral token index 0, resolved to USDC by
`spotMeta`. This is not a universal HIP-3 currency rule. Deployer parameters and
account boundaries require explicit versions; no collateral pooling is inferred.
[HIP-3](https://hyperliquid.gitbook.io/hyperliquid-docs/hyperliquid-improvement-proposals-hips/hip-3-builder-deployed-perpetuals).

Binance tick/lot/minimum values are extracted from filters, not precision fields.
Hyperliquid uses a price-dependent precision rule and `szDecimals`, so one constant
tick is inadequate. Selected XYZ economic multipliers, exact commodity references,
rolls and event-specific corporate-action treatment remain **UNKNOWN**. Current
margin-table identifiers and maximum leverage are not full liquidation models.
[Hyperliquid tick/lot rules](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size).

## Material timing/accounting findings

- Binance XAU's metadata `onboardDate` precedes its publicly announced January 5,
  2026 launch. Keep both values; do not create synthetic pre-launch prices or assume
  the metadata date proves first public trading. Silver's announcement specifies
  January 7. [Launch notice](https://www.binance.com/en/support/announcement/detail/ecf7318c0d434c339e80878588e700d0).
- TradFi reference pricing differs across sessions and has changed historically.
  Commodity closed-session pricing changed on May 8, 2026; TradFi mark-price basis
  averaging changed on August 31. A current FAQ cannot be applied unchanged to
  earlier observations. [Commodity change](https://www.binance.com/en-AE/support/announcement/detail/d29b59c26a914c71b95e864369a6bfb0),
  [mark-price change](https://www.binance.com/en/support/announcement/detail/1e9c1d2dff0b4d48a04c09f84a39fcb8).
- Binance equity contracts can have **special dividend funding**. Ordinary funding
  alone is not established as a complete cash-flow history. ETF adjustments may
  use estimates that differ from final underlying distributions. Do not substitute
  shareholder dividends or adjusted stock closes. [Dividend methodology](https://www.binance.com/en-UZ/support/faq/detail/7ced719b5e9a4859a1864c2fe657309f).
- Hyperliquid funding uses **oracle price**, not mark price, for settlement notional;
  payments are hourly and HIP-3 parameters can differ. Current context funding is
  not historical funding. [Funding specification](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding).

## Quality ranking and access decision

The primary *conditional design* panel is Binance BTC/gold/silver/NVDA/SPY. It covers
five distinct references within one observed product family/account currency; SPY
retains the ETF role. QQQ is a documented alternate, not an outcome-selected winner.
The corresponding Hyperliquid alternative uses native BTC, `xyz:GOLD`, `xyz:SILVER`,
`xyz:NVDA`, and **index-linked** `xyz:SP500`; it is not an ETF panel. Energy and other
equities are deferred for scope and unresolved contract semantics.

This ranks metadata completeness and economic diversity, **not returns or assumed
liquidity**. Hyperliquid has a dated current OI/trailing-volume snapshot; Binance
volume, OI and both venues' historical spread/depth remain unknown in this batch.
NVDA is a candidate, not certified liquid at a proposed order size. No historical
survivorship correction or delisted universe can be derived from this snapshot.

Public endpoint access is confirmed. Intended TradFi/reference-history research and
redistribution permissions are not settled by API availability, documentation or a
code license. Binance's current terms distinguish IP use and third-party data; no
blanket data grant is inferred. The direct XYZ documentation 403 was not bypassed.
No raw historical sample will be acquired while its required permissions or source
status remain unknown under the [package stop rule](CROSS_ASSET_WORK_PACKAGE.md).
[Binance terms](https://www.binance.com/en/terms),
[XYZ disclaimer](https://docs.trade.xyz/legal-and-disclaimers/general-disclaimer/).

**XA10–XA15 complete as a bounded catalog audit. GD/G6/G7 and trading eligibility
are not passed.** The subsequent [XA2 audit](CROSS_ASSET_DATA_FEASIBILITY.md) adds a licensed native
trade-bar sample and distinguishes empirical coverage from use-specific readiness.
