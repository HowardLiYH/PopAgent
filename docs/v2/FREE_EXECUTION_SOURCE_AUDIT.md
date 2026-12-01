# RA1 — historical fees, execution rules and liquidity sources

**Free sources resolve several rule changes, but do not certify exact 2025 venue execution.** The seven-request batch completed at1,195,609bytes/$0. All three named2025 bookTicker prefixes are empty, current metadata is strictly current-only, and complete historical filter/fee intervals remain unavailable. [Source results](../../artifacts/v2/ra1-sources-001/sources.json), [request ledger](../../artifacts/v2/ra1-sources-001/requests.json), [dated evidence](../../artifacts/v2/ra1-sources-001/documentation.json).

## Historical rule audit

| Item | Dated evidence | Consequence for the frozen benchmark |
|---|---|---|
| BTC minimum notional | [2023 notice](https://www.binance.com/en/square/post/1522577):5→100USDT by November2,2023; [2026 notice](https://www.binance.com/en/support/announcement/detail/10999fd17dc045de801c0c78ab29e6fc):100→50USDT from April14,2026, about4hours | Today's50 cannot be backdated.100 is a supported diagnostic assumption for2025, not a proven continuous change log. |
| ETH minimum notional | Same2023notice:5→20USDT; current snapshot20 | The old research1USDT minimum is not evidence of the actual contract minimum. Continuous history still unverified. |
| SOL minimum quantity | [Original notice](https://www.binance.com/en/square/post/22162302172841):1→0.01SOL initially scheduled April2,2025 09:30UTC; [April1 postponement](https://www.binance.com/en/support/announcement/detail/b2cecfd1006947e18bf029c11d19c351):new scheduled date April9 09:30UTC | Preserve both versions; use revised schedule only in labelled diagnostics. Minimum quantity is not quantity step. Numeric historical step/tick and actual activation remain unverified. |
| Existing orders | Notices preserve existing orders | Judge submitted quantities/creation times, not assume every small partial fill is an invalid order. |
| Reduce-only | [USD-M errors](https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/error-code) describe a minimum-notional exception | Frozen simulated orders have no exchange reduceOnly flag. A reduction in inventory alone does not establish exemption. |

The current native snapshot has BTC/ETH quantity minimum/step0.001, SOL0.01, and minimum notionals50/20/5USDT. These are **December2026 observations**, not2025settings. API precision fields are not tick/step; ignored margin percentage examples are not historical maintenance brackets. [Metadata definitions](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data).

English support links for the original2023 and SOL notices redirected during direct browsing; their indexed primary text and verified official-account English syndications were cross-checked. The postponement and2026BTC notice were directly readable. Current copies and their displayed publication dates do not establish immutable original-vintage receipt times. No provider was contacted. [Contributor clarification](https://github.com/binance/binance-public-data/issues/539) confirms this public repository has no exchangeInfo history; it is source-availability evidence, not certification of every exchange rule.

## Fees

The [current fee FAQ](https://www.binance.com/en/support/faq/detail/360033544231), updated May1,2026, illustrates maker0.02% and taker0.05% on executed notional and a conditional BNB discount. It also labels examples hypothetical and fees changeable. Its2019publication date does not make the current text a2019–2025fee history. The public fee-table extraction returned no rows. No user account, VIP history, BNB balance or promotion entitlement is available or requested.

Keep the frozen5bp taker-style baseline and10bp stress as explicit supplied assumptions. Do not substitute maker fees for market-style fills or treat a discount as earned. RA2 will verify the exact fee formula against every retained fill without refitting or rerunning profitability.

## Liquidity availability

[2025bookTicker catalogs](../../artifacts/v2/ra1-sources-001/sources.json) are complete and empty for the three exact daily prefixes. This agrees with the [repository contributor's2024discontinuation statement](https://github.com/binance/binance-public-data/issues/334). This is not a universal claim that no third party has history, and current websocket quotes cannot reconstruct2025.

The fixed January2,2025 aggregate-trade ZIPs exist:BTC18,947,850bytes;ETH18,857,707;SOL4,886,865. Catalog listing is not checksum/payload verification. These trade prints could document transaction granularity, but would not supply historical bid/ask, depth or queue state. The initial audit therefore uses the already cached native hourly volume/range/counts, with prior-hour and future fill-hour diagnostics strictly separated. No bulk download or extrapolated capital capacity is justified by file existence alone.

[Filter definitions](https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/common-definition) distinguish quantity bounds/steps and mark-based market-order notional. Full future-hour volume, aggregate depth bands and ignored mark-bar volumes cannot justify an instantaneous fill. No spread/impact/participation calibration or exchange liquidation fidelity is certified.

## Completion and continuation

RA1source audit complete;286offline tests pass (three new source cases); original1,729protected files unchanged. The market batch is closed at7requests/$0. Models, schedules, logger, collector and live/test trading remain unchanged. RA2 now quantifies all frozen orders under the clearly separated historical assumptions/current-only counterfactual and available volume diagnostics. [Roadmap continuation](FREE_ROADMAP_CONTINUATION.md) remains active.
