# XP2 N-asset engineering acceptance

The additive research engine supports arbitrary N without changing the frozen three-asset
reference. Signed targets pass independent account/version/staleness/concentration and
pending-margin/fee/gap checks before becoming orders. Later prints can fill partially;
missing or expired prints cannot create a position. Quantities and all cashflows use
Decimal. The proxy account and verified-funding account have separate schemas; both
use explicitly native-trade valuation, never a fabricated exchange mark.

| N | Complete proxy/verified-funding cases | Cash cases | Repeated and restored |
|---|---:|---:|---|
| 1 | 2 | 2 | exact |
| 3 | 2 | 2 | exact |
| 5 | 2 | 2 | exact |
| 13 | 2 | 2 | exact |

All16 cases and every state are retained in the local bundle. Noncash fixtures contain
partial fill, expiry, nonzero positions and reversal; N>=3 contains simultaneous longs
and shorts. Distinct same-hour funding rows remain distinct. Negative rate is not called
Special. Exact effective ties use pre-fill quantity; the alternative tie cashflow is
reported as a synthetic precedence stress. Delayed records retrieve historical quantity.

An independently implemented inventory cashbook consumes the event/action records and
checks every state against the position-entry ledger. Funding and fees are separate;
slippage is embedded only in fill prices. Both the ledger's internal bridge and the
external reference satisfy the1e-18 tolerance. Cash remains10,000 with zero fees/funding.

Failure tests cover identity conflicts, duplicates, pending reservations, excessive
margin, stale snapshots/prices, early/expired prints, adverse price drift, unknown/late
events, proxy future-price ties, mixed settlement modes, tampered restore and durable
halt. No production capacity, real exchange filters, actual risk guarantee or financial
efficacy claim follows.10% is the allocator's forecast ceiling before actual fills.

Risk uses inverse volatility; it is not general equal risk contribution. Concentration
clipping can remove a hedge, so forecast variance is checked and scaled down again.
All parameters remain the supplied research assumptions in xpr_frozen.json.

[All case results](../../artifacts/v2/xpr-engineering-001/results.json) include exact
chains, fees, funding, effective quantities, tie stress and reference discrepancies.
Full local checkpoints/states are under `.evidence/xpr-engineering-001`; archive.json
lists all hashes, and restore.json verifies fresh extraction. These are local evidence,
not remote backups. Reproduce with `PYTHONPATH=. python tools/v2/run_xpr_fixtures.py`
from a checkout with an unused output directory; no network or real market data needed.

XP1 merged[#32](https://github.com/HowardLiYH/PopAgent/pull/32), main799c117d;
CI46682712439/46682688800 passed. XP2 source cdf0660;203 V2 offline tests pass.
Original joint/portfolio/ledger/execution and all prior evidence stay byte-identical.
The known legacy transfer-frequency test issue is unrelated and remains disclosed.
Canonical66/126 is unchanged; complete original M7/M8 gates are not implied.

Fixture execution: 0.343 seconds, 482,542 local bytes, $0 and0 requests.
