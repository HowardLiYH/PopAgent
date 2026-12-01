# V2 free-data feasibility checkpoint

2026-11-30; read-only local SQLite snapshot, no exchange requests. [Coverage and
sampling manifest](../../artifacts/v2/hl-fixture-20261130/coverage.json),
[normalized fixture manifest](../../artifacts/v2/hl-fixture-20261130/manifest.json).
The extraction verifies original per-record receipt hashes and raw metadata body hash.
The fixture contains 66 BTC events: 11 sampled contexts and the next five trades per
context. This deliberately sparse sample is sufficient for engineering, not execution
quality or market inference. Original local raw data and frozen pilot locks are intact.

| Source | Observed cache | What it can support / missing evidence |
|---|---|---|
| Hyperliquid candles | 5,002 per asset, BTC/ETH/SOL, May–November 2026 | Historical trade OHLCV; **not historical marks**. Actual download receipts are in November, not original historical availability. |
| Hyperliquid funding history | 5,004 rows per asset | Rates/premium; no exact settlement oracle in these records. Cannot replace missing oracle with candle close. |
| BTC public contexts | 1,401 rows, approximately 2.03 hours at snapshot | Mark/oracle/OI/predicted funding observed prospectively. Contexts lack an exchange event timestamp: local receipt is the conservative event time, explicitly flagged. Insufficient four-hour label coverage. |
| BTC trades | 46,019 rows in approximately 2.03 hours | Trade side/price/size/time with actual receipts; full hourly reconciliation is a separate pilot gate. Sampled prints cannot reconstruct L2 or queue position. |
| Metadata | Cached `metaAndAssetCtxs` response with body hash and receipt | BTC size decimals 5, maximum venue leverage 40 in this snapshot; historical metadata changes/margin tiers unavailable. Engineering fixture uses leverage 1, integer price ticks and conservative assumptions. |
| Historical L2 | No complete verified series in this cache | L2 execution/OFI research unavailable. |
| Liquidation positions/events | Earlier 13 sparse snapshot dates, unverified availability and margin states | Prototype aggregate scenarios only. No validated cascade/event or predictive label dataset. |
| Options/cross-market | No point-in-time chain or release-time dataset verified locally | Domain studies remain data-gated; no purchases or provider contacts initiated. |

Provider checks (official documentation, accessed 2026-11-30):

* [Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding): positive
  rates charge longs; settlements are hourly and use oracle notional. The simulator
  tests the sign independently and rejects a mark reference for Hyperliquid funding.
* [Price/size rules](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size):
  price validity depends on significant figures and size precision. A constant tick
  is an explicitly restricted engineering approximation, not a full venue adapter.
* [Fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees): the documented
  base perpetual taker rate is 0.045%; tier/discount/rebate histories are not inferred.
  This is a declared engineering assumption, not proof of historical account fees.
* [Public information API](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint):
  public data retrieval is documented. Anonymous public numeric observations already
  in the authorized local cache supply this tiny fixture. Commercial redistribution,
  long-term archival rights and other providers' terms are **unverified**, not granted
  by API availability. No full database or wallet identifiers are published.

Decisions: local fixture **eligible for engineering**; four-hour real mark-return
research **blocked by sample/endpoint availability**, not just Binance permission;
settlement-realistic historical financial evaluation **blocked by historical oracle**;
liquidation/options/cross-market **inconclusive pending their own data audits**.
Predictive funding rates are modeled features, distinct from settled funding cash flows.
No zero filling, mark-from-trade substitution, inferred historical receipt, changed
5,000-row pilot threshold or promotion of prior inspected periods to confirmation.
External data/API/cloud cost for this stage: $0. Existing collector/cap stays unchanged;
health automation cancelled and Binance automation paused. Independent synthetic
mechanism and engineering work can continue.
