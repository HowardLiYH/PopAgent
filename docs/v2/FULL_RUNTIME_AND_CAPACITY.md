# C4 runtime, faults and measured serial capacity

**Runnable offline integration, no alpha promotion or operational activation.** The
new capability layer calls the unchanged XP `ResearchEngine`, independent admission,
quantity ledger and reference cashbook. It is not a second backtester. Price risk is
an enabled research control; failed options/flow candidates and unavailable domains
stay disabled. Optional absence is explicit. Default CLI is cash with one BTC risk
forecast; full six-domain synthetic examples require `--reference-fixture`.

## Architecture and contracts

```mermaid
flowchart LR
  S[Versioned source and clock evidence] --> F[Typed features and explicit missing masks]
  F --> C[Capability registry: target, units, horizon, checkpoint]
  C --> Q[Bounded deterministic queue]
  Q --> R[Compatible variance forecasts and joint covariance]
  R --> A[Existing XP fixed reference allocator]
  A --> I[Independent account-version and pending-reserve admission]
  I --> O[Later simulated fills / partial fills / expiry]
  O --> L[XP quantity ledger and independent cashbook]
  L --> J[Atomic journal/checkpoint and mature outcome scores]
  J --> D[Local CLI and static report]
```

Registry fields separate source readiness, model status, research enablement and
promotion, with owner/rollback/evidence/coverage and measured cost. The costed release
registry is `configs/v2/full_release_registry.json`; unprofiled disabled sources have
null cost, not zero. Forecast contracts require the exact registered model/checkpoint,
target/horizon/units, venue/namespace/instrument, strictly available features and mature
training labels. Synthetic feature mappings bind their immutable feature hash and
source identity. Incompatible means, probabilities, variances and costs never average.

The scalar EWMA adapter reuses XV's .94/.06 daily-RV update, with contiguous clocked
history. Joint risk and inverse-volatility reference sizing reuse XP; this is not equal
risk contribution, an optimized expected-return portfolio, or guaranteed realized
risk. The default has no directional edge and does not place simulated orders. All
noncash fixtures have explicit fixed synthetic direction. Existing missing/stale
account checks, complete pending reserves, later-fill rechecks, fees and settlement
quantity-at-effective-time semantics remain mandatory. One USDT native linear account
is supported; no multi-currency collateral sharing, actual option positions or signed
transport is introduced.

Distribution interfaces include normal CDF/quantiles, mixture-CDF inversion, log score,
CRPS, quantile pinball and Brier/calibration. Independent numerical integration and
known-distribution fixtures check the mathematics. No learned distribution/tail model
is enabled; this does not establish calibrated financial tails or G6/G8 promotion.

## Durable state and faults

The queue holds at most64 pending events, copies input immutably, orders by known-time,
kind and namespaced identity, and rejects late or overflowing input without acknowledging
it. Consumers commit transactionally against one account version. The journal is capped
at10,000 records and16MB checkpoint bytes; reaching a cap blocks new work. Pending upstream
input must be replayed after restart; **RPO0 applies to committed events only**.

A file lock and expected previous hash stop stale writers. Complete canonical checkpoints
use fsync, atomic replacement and directory fsync. Each checkpoint retains the hash-linked
input/result journal and XP cashbook; restore replays and verifies both rather than trusting
serialized balances. Unsupported schema migrations are rejected. Rollback disables named
capabilities while preserving account quantities and pending reserves; it does not rewind
committed cashflows or flatten positions. Interrupted temporary files are retained for review.
At least6GB disk headroom is enforced. This local copy is not a remote disaster-recovery backup.

| Fault | Evidence and behavior |
|---|---|
| Duplicate/conflicting event; namespace collision | Exact duplicates do not apply twice; conflicts or invalid namespace rejected |
| Out-of-order, queue overflow, failed consumer | Deterministic sort/watermark; unacknowledged item retained; no silent queue drop |
| Stale/missing chain or delayed feature/model | Explicit mask/abstention; no invented zero input or automatic position flatten |
| Wrong units/checkpoint; invalid/NaN covariance | Rejected before new exposure; compatible typed target required |
| Unknown account, stale price, pending batch | Existing XP independent risk regression tests; reserve and version rechecked |
| Partial fills, later price drift, late/tied funding | Existing XP tests plus integrated fixture; exact independent cashbook reconciliation |
| Immature or duplicate outcome | Scoring only after horizon+publication delay; one immutable score per forecast |
| Interrupted write, killed writer, stale process | Prior committed checkpoint survives; process restart restores exact state |
| Commit succeeds but acknowledgement is lost | Restart recognizes committed event; duplicate retry does not apply twice |
| Config rollback/corrupt journal | Disable-only rollback retains account; tampered/unsupported state fails closed |

The new suite adds16 tests to235: **251 V2 tests pass locally**. An earlier full-suite
run correctly denied subprocess creation under the offline guard (249passed/1failed).
The guard stays intact: its test now asserts that denial, and the bounded outer process
drill self-kills only its own synthetic writer, with the child network guard active.
That separate drill restored committed state exactly in0.403seconds. All pre-C protected files remain unchanged except the
five authorized status documents. No existing collector, schedule, source lock or old
scientific result changes. Production process supervision and general schema migration
remain partial; a killed local writer drill is not a daemon deployment.

## Measured workloads and honest capacity scope

A development profile at0068486 measured five decisions per workload. Thresholds were
then committed atfaa7f20 in `configs/v2/scaling/full_c01.json`:30 decisions/workload,
60s deadline, p99<=1s, RSS<=1GB, restart<=300s, zero committed loss/accounting discrepancy.
The first acceptance run stopped on unsorted same-time fill IDs. Repairc727f84 sorts
those events before advancing the watermark; the failed directory/log is retained.
`full-capacity-001-r2` uses unchanged thresholds and passes the three serial profiles.

| Synthetic workload | Forecast jobs | Decision p99 | Peak RSS | State replay restore |
|---|---:|---:|---:|---:|
| BTC, one EWMA24h implementation | 30 | 0.0717s | 107.7MB | 1.08s |
| BTC, four M2 experts + EWMA | 150 | 0.0742s | 112.2MB | 1.13s |
| BTC/ETH/SOL, same five implementations | 450 | 0.1923s | 114.9MB | 3.03s |

The four M2 experts generate compatible synthetic4h return forecasts; EWMA emits24h
variance separately. There are12 trained instances plus3 EWMA states in the three-asset
profile, not15 different algorithms. Refits occur every five cycles; feature/inference/
fit/end-to-end-decision/event-commit percentiles, CPU, throughput, writes and trace hashes
are retained. Decision timing includes feature preparation, inference, scheduled serial
refits and risk admission. Max process
RSS is cumulative high-water;30 decisions give descriptive percentiles, not a long-run
real-time guarantee. Checkpoint writes totaled35.65MB/35.65MB/96.22MB, separate from final
stored evidence size. All profiles have zero backlog and committed loss, queue high-water1,
and zero independent arithmetic error. Exact serial trace replay and disk restart pass.

- **Capacity C0: PASS for this frozen offline serial workload and inherited G1 scope.**
- **Capacity C1: serial miniature measured/pass; full tier remains PARTIAL.** G2/G7 scoped
  engineering prerequisites already pass; parallel equivalence, operational worker/profile
  and representative live source-rate acceptance are not claimed. No worker bottleneck was
  measured, so S11 worker expansion is deferred rather than added solely to claim a tier.
- **C2/C3: deferred.** No12–24 eligible implementation concurrent profile or prior-tier
  justification; no20–25-asset multi-source soak. The13-asset ledger fixture does not certify
  either. C4 capacity optional/deferred. No distributed infrastructure or cloud spending.
- **S16 trading capacity: unresolved.** Band depth is not a verified executable L2 book;
  no extrapolation from these tiny synthetic orders to deployable capital.

## Run, inspect and recover locally

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/full_pipeline.py --registry configs/v2/full_release_registry.json --output .evidence/owner-minimal-btc
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/full_pipeline.py --assets 3 --reference-fixture --output .evidence/owner-synthetic-three
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/benchmark_full_pipeline.py --config configs/v2/scaling/full_c01.json --output .evidence/owner-capacity
python tools/v2/check.py
```

Each output path must be new. Inspect `report.html`, `summary.json`, and full checkpoint.
Use `Pipeline.from_store(AtomicStore(path))` for a verified restart; a corrupt/unsupported
checkpoint must be quarantined, not edited to force passage. The local research operator
owns incidents: stop new risk, preserve logs and pending upstream input, restore/reconcile,
then replay idempotently. Do not restart operational services or collectors from this CLI.

Complete development, failed and accepted traces, source/config/test logs and local
reports are archived in `.evidence/archives/full-c4-001-r2.tar.gz`. Corrected complete manifest `archive_r2.json` and fresh
restore evidence are in `artifacts/v2/full-c4-001/`. Generated raw/normalized/derived
files are retained without deletion; no collector retention change replaces its existing
5GB guard. Local restore success does not establish an off-host backup or human replication.
C3 merged [PR42](https://github.com/HowardLiYH/PopAgent/pull/42) atacf6ebd7;
CI46711337091/46710828532 passed. C5–C7 remain to reconcile learning, release and readiness.
