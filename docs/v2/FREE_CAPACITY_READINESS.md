# Free readiness and collector capacity checkpoint — RA3a

**Historical RA3a checkpoint, now superseded by [completed runtime comparison](FIXED_MODEL_RUNTIME_RESULTS.md) and [verified final archive](RA_FINAL_CHECKPOINT.md).** The earlier disk stops below are retained history. The owner approved3GB reserve/150MB cap and RA0–RA4 is complete;78/126 tasks are validated.

Three scoped master acceptances are complete: **D05** (maintained dataset readiness register), **D06** (actual collector/storage measurements and retention/recovery plan), and **S00** (host and collector inventory). The master reaches **77/126 validated,49 unchecked**. This completes inventory/measurement tasks, not source admission, operational deployment or financial validation. S10 is still pending its corrected benchmark and S02 still lacks an independent backup.

## Source lineage and readiness

[Readiness register](../../artifacts/v2/ra3-readiness-001/readiness.json) carries forward all seven previously audited data groups and adds four preserved pilot groups. All **991 archive-file references** match their original manifests (255 first-pilot and736 robustness references; these are references, not991 distinct independent datasets). Seventeen original forecast tables are inspected for complete forecast/target rows and excluded rows, across all saved primary and sensitivity variants. The historical Hyperliquid database reproduces all six frozen candle/funding hashes exactly:4,987 candle rows and4,989 funding rows per asset under the original cutoff; all359 saved matched forecast/target decisions per asset remain intact. None of these data were newly fitted or rescored.

The cancelled Binance forward checkpoint has4,617 observations,6 missed decisions,**zero predictions and zero simulated fills**. Its published status is an earlier dated checkpoint, not a new runner invocation. The current collector snapshot is a separate data-only source. Later EF/RA manifests cover matched2025 native crypto marks/trades/funding and the execution-rule unknowns. Exact independent-sample counts remain unknown for dependent historical studies; source clocks, modelled availability, units, exclusions, rights and costs stay explicit. D05 asks to maintain the readiness register; this register is now maintained across the preserved pilots, while unresolved source fields continue to block their respective data/model tasks.

## Actual read-only collector observation

[Snapshot](../../artifacts/v2/ra3-readiness-001/collector.json) at2026-12-01 22:07UTC:8 logical CPUs,16GiB RAM,Mac14,7/macOS15.3.1. Wall time since boot is110,852seconds; that includes sleep and is not continuous awake uptime. No collector setting, running process, source lock or protocol was changed. SQL uses a read-only transaction and extracts only numerical counts/times; no wallet fields are published.

Across3,247 heartbeats over30.558hours, recorded local bytes rose from3.115MB to444.120MB: **346.36MB/day endpoint growth**, including initial loading and WAL/checkpoint effects. It is an observed average, not a guaranteed steady-state growth rate. Peak stored unique-trade activity is **2,332 records per event-time second** across BTC/ETH/SOL; this is not received websocket-message throughput or loss-free capacity. The database contains813,834 trade rows and25 connection-gap events. There are14 heartbeat gaps over120seconds; the longest is1,970.805seconds. Heartbeat visibility cannot establish uninterrupted connection or complete flow coverage.

The raw candle/funding tables include5,002/5,004 rows per asset, distinct from the4,987/4,989 rows under the frozen historical cutoff. New stream trades do not have a continuously refreshed matched historical candle/oracle panel. The full5,000-hour three-component Hyperliquid gate therefore remains blocked.

## Retention and recovery procedure

Keep the original **5GB collector cap** and stop-rather-than-delete policy. At the observed endpoint average, the remaining4.556GB would cover about13.2days; this is a planning extrapolation with gaps/startup effects, not permission to run that long. Available host space can bind sooner than the collector cap. No automatic pruning, rotation, new collection, monitoring schedule or cap increase was installed.

Raw observations, normalized inputs and derived results remain separate and hash-manifested. The existing complete EF and RA2 archives have fresh source-driven restore proof; the new aggregate collector snapshot preserves the observation window without copying its growing database. Before any future retention change: freeze a consistent database snapshot under an approved storage budget, verify a complete manifest, copy it to an approved separate failure domain, restore and compare hashes, then obtain any deletion decision separately. A same-disk archive is insufficient for S02. No separate backup destination or its quota/retention is established in the current repository, so no cloud upload is inferred from this checkpoint.

## Fixed-model serial/parallel benchmark

The new loader restores archived M2 parameters without fitting and verifies a canonical snapshot roundtrip. The bounded benchmark compares one and three assets, four original4h-return implementations plus the existing separate24h-EWMA joint-risk trace,30 clocks, one versus two ephemeral processes. Auxiliary returns never enter the variance allocator or establish a new strategy. It retains authoritative ordered account commits and verifies equal forecasts and restored checkpoint hashes.

The first measurement installed an offline audit hook per job, causing accumulated-hook overhead. It was interrupted during the three-asset restore; its two completed one-asset output files are retained. A unit fixture initially used integer bucket edges where exact canonical snapshots contain floats; that test fixture was corrected without changing real model parameters. The corrected v2 harness uses one guard per process lifetime, separately times process startup, and reports full inference-plus-ledger cycle timing and restore time. **The corrected run has not yet executed: its2MB reservation fails the unchanged6GB free-space guard.** S10 remains unchecked; no speed-up or latency pass is claimed.

Schedules and paper/live/test order transport remain disabled. The separately authorized pre-existing data collector was only observed, not stopped, restarted or reconfigured. [Scope and remaining package checklist](FREE_ROADMAP_CONTINUATION.md).
