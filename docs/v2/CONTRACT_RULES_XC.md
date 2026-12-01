# XC1 — five-contract identity and historical rules

**Units and reference identities are resolved; exact historical execution rules are
partly resolved.** This additive audit does not revise the frozen XA findings.
Official contract specifications improve on launch marketing and today's metadata.
Sources were inspected December 1, 2026; publication, effective and receipt times
are different clocks. [Evidence](../../artifacts/v2/xc-contracts-001/sources.json).

## Exact instruments

All five are Binance USD-M linear perpetuals quoted and settled in **USDT**.
`q` is signed underlying quantity, not a count of fixed-dollar contracts. The
clearing definition makes contract size the underlying amount. For unchanged
quantity, price PnL in USDT is `q * (exit_price - entry_price)`; funding cash is
`-q * settlement_mark * funding_rate`. USDT is not assumed equal to USD.
[Clearing procedures, definitions 4.13 and procedures 72, 85–86](https://www.binance.com/en/about-legal/clearing-procedures).

| Native identifier | One quantity unit / economic reference | Historical specification |
|---|---|---|
| BTCUSDT | One BTC; virtual-asset perpetual, no corporate dividend | [Generic USD-M specification, January 5](https://www.binance.com/en/about-legal/contractspecs-usdsmperpetual) |
| XAUUSDT | One troy ounce gold; **spot** price index, not a rolled COMEX future or PAXG alone | [January 29 specification](https://www.binance.com/en/about-legal/contractspecs-goldperpetual-20260129) |
| XAGUSDT | One troy ounce silver; **spot** price index | [February 11 specification](https://www.binance.com/en/about-legal/contractspecs-silverperpetual-20260211) |
| NVDAUSDT | One NVIDIA common share, ISIN US67066G1040, Nasdaq Global Select | [March 26 specification](https://www.binance.com/en/about-legal/contractspecs-usdmperpetualnvda-20260326) |
| SPYUSDT | One SPDR S&P 500 ETF Trust share, ISIN US78462F1030, **NYSE Arca** | [April 2 specification](https://www.binance.com/en/about-legal/contractspecs-usdmperpetualspy-20260402) |

SPY's formal specification resolves the launch notice's loose “index”/Nasdaq labels.
It is not cash SPX and does not confer ETF ownership. The gold specification lists
PAXGUSDT 1%, dxFeed 33%, Massive 33% and Pyth 33%; silver lists three vendor weights
of 33.3%. These are **dated definitions**, not a verified daily constituent history;
the rounded silver weights must not be silently treated as an exact reconstruction.

The initial gold/silver specs use minimum quantity 0.001, price increment 0.01 USDT
and minimum notional 5 USDT; NVDA/SPY use minimum quantity 0.01 and the same price
increment/minimum notional. Minimum trade amount is not itself proof of quantity
step. Cached December exchange filters separately identify the current step; do not
backdate them. Price precision is not tick size. Exact fee tier, liquidation and
margin histories are not supplied by these initial parameters.

## Listing clocks

| Contract | Public launch evidence | Limitation |
|---|---|---|
| BTCUSDT | Already listed by January 2026 generic specification | Original 2019 launch instant not re-established here; unnecessary for the proposed September-only schema check |
| XAUUSDT | January 5, 2026, from Binance's [January 8 retrospective announcement](https://www.binance.com/en/support/announcement/detail/ecf7318c0d434c339e80878588e700d0) | Exact hour unresolved; current onboarding metadata predates public launch |
| XAGUSDT | January 7, 2026 10:00 UTC, [launch notice](https://www.binance.com/en/support/announcement/detail/bd92dee1018f421fae1ace119fc2f706) | Four-hour launch funding interval; not a promise of a constant historical interval |
| NVDAUSDT | March 26, 2026 14:40 UTC, [official Spanish launch notice](https://www.binance.com/es-LA/support/announcement/detail/1aa8f5f80e4a4afcab149e653fd3113d) | English URL redirected to the announcement index during this audit |
| SPYUSDT | April 6, 2026 13:40 UTC, [launch notice](https://www.binance.com/en/support/announcement/detail/4cde981dc32d4268b7645e9d16e8d63a) | Eight-hour launch funding interval, with later corporate-event exceptions |

Do not synthesize prelisting prices. Today's `onboardDate` is metadata, not a
point-in-time admission/universe log. All five precede September 2026, but continuity
and halts inside that month still require empirical checks.

## Rule changes that matter to a backtest

The [formal specification index](https://www.binance.com/en/about-legal/contract-specifications)
links old versions. The [October 30 amendment notice](https://www.binance.com/en/about-legal/amendment-notices-20261030)
retrospectively records parameter changes since January. For May 21 it gives NVDA
maximum market/limit quantities 600→3,000 / 6,000→30,000 and SPY 200→2,000 /
2,000→20,000. Silver's June 2 rows give 3,500→600 / 35,000→100,000. Gold has two
different maximum-market-order changes dated June 2, plus two limit-order changes;
the inconsistency is present in the original PDF page 19, visually checked, not an
extraction artifact. **Do not choose a convenient gold maximum.** Effective dates
lack intraday timestamps, and an October publication is not proof the notice was
available to a September decision. Full margin/fee/halt history remains missing.

| Effective UTC | Rule / implication | Primary source |
|---|---|---|
| May 8, 21:00 (commodities); May 16, 00:00 (equities) | Closed-reference index changes from fixed to order-book EWMA; a moving weekend index need not mean fresh underlying trading | [TradFi methodology](https://www.binance.com/en/support/faq/detail/fe7dcdf24f1943d98b368f5f9f744398) |
| July 16, 08:00 | US-stock/commodity index conversion accounts for USDT/USD; do not splice old and new formulas as one USD series | Same methodology |
| August 31, 08:15 | TradFi mark-price basis averaging changes from 30 to 60 seconds | [Dated mark-price amendment](https://www.binance.com/en/support/announcement/detail/1e9c1d2dff0b4d48a04c09f84a39fcb8) |

The current clearing procedures distinguish regular, extended, overnight and closed
reference modes, with discretionary session adjustments. Use `America/New_York`
and actual holiday/early-close/session records, not fixed UTC offsets. A 24/7 perp
bar is not evidence that its external reference was open. Exact historical mode,
vendor and stale-quote histories are still unknown; current rules cannot fill them.

## Dividends and funding event identity

The [dividend methodology](https://www.binance.com/en/support/faq/detail/7ced719b5e9a4859a1864c2fe657309f)
was published April 14 and updated October 1. For US equities it describes, on the
calendar day before ex-date: 15:30 ET announcement of hourly funding effective
16:00; 19:30 reduce-only and tighter mark/index band; 20:00 ordinary funding then
special funding; 20:01 restoration. Retain this as a retrieved version, not proof of
the exact September version. For a cash dividend `D` in settlement currency and
mark `M`, special rate is `-D/M`. For signed quantity `q`, cash becomes
`-q*M*(-D/M) = q*D`: a long receives, a short pays. Do not also add a separate stock
dividend. ETF funding can use an estimated distribution rather than the eventual
cash ETF payment. Splits/extraordinary events require the perp's own notices.

The [funding API](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data)
documents a settlement mark and `rateType` (`Regular` or `Special`). Preserve both
events if timestamps coincide; `(symbol, fundingTime)` alone is not a safe unique
key. Dates are inclusive, at most 1,000 rows per response, ascending; a full page
does not establish complete coverage. The current funding-info endpoint is not an
interval history. Archive schema and special-event coverage remain to be checked.

## Data-use decision and next stage

The formal TradFi specs expressly restrict reuse of vendor data (gold/silver clause
32; NVDA/SPY clause 34). Public visibility therefore does not license vendor-price
features or redistribution. Index/mark-derived research remains on hold pending
use-specific clarification. Native exchange trade bars and exchange funding-rate
records are a separate source category; the [Vision dataset terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md)
permit non-commercial historical research subject to attribution/share-alike and
third-party exclusions. This supports a bounded native-archive schema audit; it
does not establish a legal conclusion about all derived TradFi data or live trading.

XC1 is complete **as clarification**, including explicit unresolved fields. XC2
will freeze an independent-of-returns sample before any market request. No new
financial backtest, source-lock/core change, promotion, paid data or schedule.
