# SF1 options metadata and actual-chain readiness

**Free clarification completed; historical GEX/chain backtesting still blocked.**
This stage adds a tested field-level metadata resolver and audits the existing actual
BTC/ETH October23,2023 sample. It does not reopen O1, refit a forecast or replace
unavailable history with today's chain. Zero new market requests and $0 external spend.

The January5,2026 [formal specification](https://bin.bnbstatic.com/static/cms/cg08ou2ak0tn7mcplvfg/file/443bcc67fde7274898ff8e3f7af23c7d89e654c5e609d250772e0ddaa96409be.pdf)
explicitly identifies European exercise, USDT quotation/settlement and unit1 for BTC/ETH
(also BNB/SOL); XRP/DOGE have different units. The PDF hash matches its content-addressed
URL and page2 was visually checked. These are documented2026 rules, not verified2023
metadata. A date-only publication gets an end-of-day conservative bound, never a claim
that it was observed at midnight. The current API's example `unit:1` is not a historical
instrument record or evidence of a uniform multiplier across every options product.

The [FAQ](https://www.binance.com/en/support/faq/detail/cdee5d43b70d4d2386980d41786a8533)
was updated January2,2026 and now points to legal terms effective January5. Its original
2020 publication date cannot date the current contents. The [May2023 daily announcement](https://www.binance.com/en/support/announcement/detail/15974bb3a80441e5bc7d6755e55512ec)
supports European daily options and08:00UTC expiry for that family. It does not supply
an instrument-level historical multiplier/Greek/OI record for our weekly/monthly/
quarterly sample. An attempted official historical documentation repository lookup
returned404; no mirror is promoted to primary evidence.

## What the actual sample establishes

| Underlying | Rows | Distinct contracts | Hours | Absent cells in the union-contract ×24h rectangle |
|---|---:|---:|---:|---:|
| BTCUSDT | 5,498 | 232 | 24 | 70 |
| ETHUSDT | 6,240 | 260 | 24 | 0 |

Both contain7expiry dates, fromOctober27,2023 throughSeptember27,2024. The rectangle
is a descriptive audit: changing listings and incomplete capture are not distinguished
without contemporaneous universe metadata. Zero absent ETH cells does not prove that
all exchange-listed contracts were captured. Across both sources,242 OI observations
are missing and224 quotes are crossed. Zero OI remains a valid zero; missing OI is not
replaced by zero. No negative/nonfinite Greek/IV or wrong-side delta flags were added
by the new arithmetic checks, but arithmetic consistency does not establish units.

**0rows are eligible for an economic exposure claim.** Exact expiry time, historical
multiplier, premium/Greek convention, underlying reference, OI units/as-of/publication
and contemporaneous chain completeness are not jointly established. OI-weighted
economic coverage is explicitly unknown. No GEX/dealer-inventory claim is derived.

## Implementation and evidence

`source_clarification.metadata` separates effective interval, asset/family scope,
publication, actual receipt, source hash and support type. It rejects current examples,
backdating, out-of-family rules, future disclosures and contradictory values. Conflicts
stay unresolved. `observed` mode uses receipt; retrospective documented mode is named
explicitly and still requires publication before the economic event. Four new tests
cover boundaries, conflicts/future mutation and quote/OI distinctions;261 V2 tests pass.

`free-options-001-r2` runs in0.331seconds with no fitting. The first audit retained a
midnight placeholder for a date-only2026 publication; the corrected run conservatively
uses end-of-day. Both runs produce byte-identical decompressed row decisions on2023
data; both are retained. The second complete row report is compressed without dropping
records. [Results](../../artifacts/v2/free-options-001/results.json), source/config hashes,
raw-input hash and per-row reasons are preserved. The source sample matches the old
C1 hash; no old study or normalized file changed.

Three public legal PDFs were downloaded for local inspection (1,593,294bytes total).
One preceding attempt failed before HTTP because Python lacked the local CA chain;
the separate corrected manifest used the system CA with certificate checks enabled.
No access/geographic denial was bypassed. PDF payloads stay local; only receipts/hashes
and factual summaries are published. Ordinary web documentation reads are separate
from the market ledger.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/audit_free_options.py --output .evidence/reviewer-free-options
python tools/v2/check.py
```

The smallest useful source request is the dated instrument and field dictionary for
these exact2023 archive contracts: multiplier, expiry clock, premium/Greek conventions,
OI quantity/as-of and original publication/version. A current API query or more rows
with the same unknown definitions cannot resolve it. No provider message or purchase
was made. D04/D67/D68 remain partial; D69's tested O1 candidate stays closed. The full
canonical count remains73/126 while independent settlement work continues.
