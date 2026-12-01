# XP6 prospective logger readiness — disabled, synthetic only

A local append-only hash-chain writer now validates all R0/R1/R2 variance forecasts,
all six P1/P2-by-risk target records, independent risk decisions, source permissions,
source/fit identities and explicit clocks. It does not acquire data, fit a live model,
start a collector or send orders. Default logging is disabled.

The dated December5,2026 fixture writes one on-time forecast, one missed slot and
one strictly mature synthetic outcome. Duplicate writes and scoring are idempotent;
conflicting identities, broken chains, incomplete writes and immature outcomes fail.
An exclusive file lock, append, flush and fsync protect durable ordering. A fresh
reader validates the full chain; a partial trailing write requires manual recovery,
not silent truncation. This is bounded local readiness, not operational resilience
or production concurrency certification.

```mermaid
sequenceDiagram
 participant S as Source receipt
 participant F as Frozen provider / risk caller
 participant L as Disabled-by-default logger
 participant T as Target interval
 S->>F: Event time + modeled availability + actual receipt
 F->>F: Strictly mature fit; finish processing before target
 F->>L: All risk forecasts and P1/P2 target decisions
 alt Recorded before target begins
 L->>L: Append immutable forecast and hash chain
 else Late receipt, processing or record
 L->>L: Append missed slot; never backfill on-time status
 end
 T-->>L: Later mature outcome (synthetic demo only)
 L->>L: Score once; actual scientific evaluation locked
```

The current demonstrator command is:

```sh
PYTHONPATH=. python tools/v2/xpr_forward_log.py --synthetic-demo --output /tmp/new-xpr-synthetic-log.jsonl
```

A possible future **manual local record** command, requiring separate activation
approval before use with actual forecasts, is:

```sh
PYTHONPATH=. python tools/v2/xpr_forward_log.py --record-slot APPROVED_SLOT.json --enable-manual --output .evidence/xpr-prospective/forecasts.jsonl
```

It reads a supplied, causally prepared slot and uses actual wall time for recording;
it is not an automatic prospective forecast producer. No such actual command was run.
Future providers must produce fresh fits/forecasts before cutoff; archived historical
receipts cannot be relabeled observed forward receipts. Actual receipt must precede
processing start, and processing completion plus the append must precede target start.
Late delivery produces a missed slot. The target remains the following24 hours with
features ending one hour before its start. All these clocks are UTC milliseconds.

Proposed schedule for future approval only: daily23:59UTC for the following00:00UTC
target. This is18:59 New York in winter and19:59 in summer. Nothing was installed,
no automation was created/resumed and no actual forward data was collected. The
existing Jan1–Apr1,2027 reservation is blocked in both the manual CLI and logger
contract. Actual outcome scoring is separately disabled; operational recording does
not authorize opening a confirmatory efficacy sample.

## Future point-in-time listing frame (not activated)

The frozen XP specification proposes Binance usdsm linear USDT native contracts in
crypto, metal, equity, ETF and energy classes. A future explicit freeze must precede
each admitted listing; require independently documented venue/namespace/native ID,
listing date uncertainty, units, raw source version and use-specific rights. Unknown
listing identity cannot establish a young-contract primary observation. Keep delisted,
failed and missing candidates in the registry; never replace by realized performance.
No new live listings are automatically admitted by this writer.

Require the frozen feature history, no silent gap filling, original model training
minimums, strict mature-label cutoff and >=30 synchronized mature covariance days
before applicable risk decisions. Preserve the age120 switch as an exploratory rule,
not a confirmed threshold. Same-underlying observations across venues must remain
clustered; additional correlated rows do not create independent listings or dates.
Future API/source budgets, calendar, cohort floors, missingness, training policy and
stopping rule must be frozen with activation approval; the present new-data budget
is closed and the default future collection allowance is zero.

[Demo receipt](../../artifacts/v2/xpr-logger-001-r2/demo.json) and complete synthetic
journal hashes are published with local archive/restore evidence. Tests cover default
inactivity, strict receipt/processing/maturity clocks, no backfilling, duplicates,
conflicts, tampering and reserved-date refusal. No real forecasts, schedules, keys,
provider requests or orders were used. Scientific confirmation remains deferred.

Accepted synthetic run `xpr-logger-001-r2` adds recorded outcome clocks and preserves
on-time/missed status across retries at different wall times. Initial demo001 is
retained. Repeated accepted journals have identical bytes. XP5 merged[#36](https://github.com/HowardLiYH/PopAgent/pull/36),
main dec8588b; CI46691389194/46691365227 passed.215 V2 tests pass.
