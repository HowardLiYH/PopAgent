# Fixed-model runtime comparison — RA3b

**S10 completed:** one-asset and joint three-asset miniature workloads produce exactly identical serial/two-process forecasts, source trace hashes and restored account checkpoints. All four predeclared cells ran30 clocks. Four archived4h-return experts per asset remain auxiliary computational work; the separate existing24h-EWMA forecast and ordered joint ledger remain the authoritative portfolio fixture. No fitting, model selection or new financial backtest occurred.

| Assets | Inference processes | Auxiliary/risk forecasts | Full-cycle p99 (s) | Inference total (s) | Restore (s) |
|---|---:|---:|---:|---:|---:|
| 1 | 1 | 120/30 | 0.071775 | 0.006331 | 1.094 |
| 1 | 2 | 120/30 | 0.079676 | 0.008299 | 1.090 |
| 3 | 1 | 360/90 | 0.201449 | 0.016353 | 5.630 |
| 3 | 2 | 360/90 | 0.210944 | 0.024180 | 3.142 |

Full-cycle timing sums the measured inference batch and all ordered ledger events in that clock. Startup is separately measured at0.409seconds and excluded from the table's warm-workload totals. Both modes share one authoritative account-commit sequence; the test does not parallelize ledger mutations. The slowest full-cycle p99 is0.211seconds against the unchanged1second threshold. Sampled inference-process high-water RSS is at most110.15MB against the1GB threshold; this is not a simultaneous system-wide/parent-plus-children memory measurement. The largest checkpoint is491,325bytes. Performance is a bounded30-cycle engineering observation, not a production soak or extrapolation to many assets.

Parallel inference costs more overall at this tiny workload (BTC0.00830s versus0.00633s; joint0.02418s versus0.01635s), with no reliable speed-up established. **Keep serial operation; S11 production workers remain deferred.** The two temporary benchmark workers exit when the foreground script ends. No service, schedule or trading transport was activated.

The owner explicitly approved lowering only the RA resource envelope to3GB free disk while retaining the150MB total new-evidence cap. Original durability guards, model snapshots, forecasts and old results are unchanged. The initial distorted timing attempt and the earlier disk stops are retained; the accepted run is `.evidence/ra-capacity-001-r2`, using the committed v2 harness with one offline guard per process lifetime.

[All four cells and hashes](../../artifacts/v2/ra3-capacity-001/results.json) · [Frozen workload](../../configs/v2/ra_capacity_frozen_v2.json). The master is now **78/126 validated,48 unchecked**. RA3 and [RA4 archive/source reproduction](RA_FINAL_CHECKPOINT.md) are complete. Higher C2/C3/C4 tiers, full operational C1 deployment and scientific gates are not promoted by S10's scoped miniature acceptance.
