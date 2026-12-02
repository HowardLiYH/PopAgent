# MR4: one subordinate source sample

The adopted MR prompt authorizes one GET only:
`https://datasets.tardis.dev/v1/binance-futures/book_ticker/2025/01/01/BTCUSDT.csv.gz`.
No HEAD, redirects, retries, alternate dates, credentials or orders. Freeze the
loader before the request. Caps: 10,000,000 compressed bytes, 100,000,000 streamed
decompressed bytes, 900 seconds, $0, 6 GB free reserve and the aggregate MR cap.
The measured complete model/source archive estimate is 47,385,970 bytes; with
originals, two worst-case quote copies, 3 MB fresh restore and 20 MB closing
allowance, estimated retained envelope is 145,584,987 bytes before small final files.

## Source and rights basis

The official [API documentation](https://docs.tardis.dev/downloadable-csv-files/api)
defines this path template and first-of-month access without a key. The official
[schema](https://docs.tardis.dev/downloadable-csv-files/data-types#book_ticker)
defines native best-bid/offer records and microsecond event/arrival clocks.
[Terms](https://docs.tardis.dev/legal/terms-of-service), modified October 28, 2026,
permit internal research and retention of lawfully downloaded samples; section 9
restricts redistribution and externally available trained models. Accordingly raw
and reformatted records remain local, no model is trained on this sample, and only
non-reconstructive report statistics/hashes may be published. Internal use under
these stated conditions is the basis for this one authorized sample, not a claim
of broader licensing or annual execution coverage.

## Options and external dependencies

The owner confirmed institutional WRDS/OptionMetrics access, research-export and
model-sharing permissions in this chat. This resolves the owner-entitlement
question. It does not authorize a login or query: none is attempted in MR. A future
bounded owner-authorized export should prioritize SPY/QQQ/NVDA and include dated
contract identifiers/multipliers, expiry, exercise/settlement conventions, OI units
and as-of dates, quote/Greek conventions and delivery/version clocks. Verify these
fields in the exported data before any historical fit. The old O1 result stays closed.

For BTC/ETH options and liquidation/cross-market sources, existing dated-metadata,
release/label-rights and causal availability dependencies remain. No extra vendor
download, S3 operation or provider message is authorized here. Missing domains do
not impede the implemented price MoE. No independent backup destination has been
selected; final inventory will include the new MR bundle. No evidence is deleted.

## Actual result

The single allowed attempt stopped during TLS certificate verification: Python
could not find the issuing CA (`CERTIFICATE_VERIFY_FAILED`). No HTTP response or
market-data payload was received: **one connection attempt, zero payload bytes,
0.514 seconds, $0**. [Receipt](../../artifacts/v2/mr-quote-001/receipt.json).
This is a local certificate-chain blocker, not evidence that Tardis lacks the
object. No retry, alternate client/date, certificate bypass or new PnL replay was
performed. A future explicitly authorized request can follow repair/verification
of the local trust store. Gzip/schema/clocks/spreads remain unmeasured for this
object; the bounded parser is verified only on synthetic fixtures. MR4 closes with
this precise blocker, while the completed MoE results and final restore continue.
