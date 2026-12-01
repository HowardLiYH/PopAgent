# RA final archive and verification

This checkpoint closes the free historical fee/rule/liquidity audit and eligible fixed-model roadmap engineering. The live checklist is78/126 validated;48 remaining scientific/data/operational conditions are listed in [the remaining-task register](RA_REMAINING_TASKS.md). [Runtime results](FIXED_MODEL_RUNTIME_RESULTS.md) preserve all four serial/parallel cells and their deterministic hashes. [Order diagnostics](FROZEN_EXECUTION_AUDIT_RESULTS.md) preserve the material minimum-size/step scenario gaps; none of the positive research returns is promoted to verified venue execution.

## Resource approval and archive structure

The owner explicitly approved a3GB free-disk reserve and150MB complete new-evidence cap. This changes only the current RA envelope. Original6GB durability guards, collector5GB cap, frozen model/data settings, no-schedule and no-trading controls remain unchanged. Failed first measurements and original evidence are retained; no files are deleted.

The final bundle stores complete RA3 readiness/collector/runtime inputs and code. Raw data and forecast files with identical SHA-256 are stored once under content-addressed object names, with every original file/reference retained in a lossless index. It includes all991 original raw-archive references, every saved forecast table, six frozen Hyperliquid candle/funding histories, the numeric collector snapshot, all four accepted runtime outputs and the failed initial timing outputs. It contains no wallet-level records and is kept local. This is storage deduplication, not sampling or trial removal.

The independently verified RA1 and RA2 bundles remain separate complete packages; their names, byte sizes and compressed hashes are pinned in the final input index. The full-source RA2 restore already reproduced every order diagnostic exactly. The final bundle does not duplicate these large prior bundles. Keep all three packages and their public manifests together for complete audit lineage. A local archive and restore do not establish an independent backup (S02 stays unchecked).

## Reproduction procedure

From the repository, `PYTHONPATH=. python tools/v2/ra_final_archive.py` validates all original hashes, builds a deterministic archive in memory, reserves the archive/restore footprint plus closing-output allowance, and stops before writing if either approved resource limit would be exceeded. Archive creation and extraction use new exclusive paths; every member is an ordinary relative file with a hash and byte count. Existing outputs are never overwritten.

For an existing package, use `tools/v2/evidence_archive.py verify` with the public manifest and a new destination. Then change into the fresh restore, set `PYTHONPATH=.`, and run `python tools/v2/reproduce_ra_final.py --manifest /absolute/path/to/ra4-final-001/archive.json`. The verifier first checks every restored member. It then recomputes collector growth/gap fields, hashes all991 raw archive references, recalculates all17 saved forecast-table masks/counts, checks six frozen Hyperliquid histories, and reproduces both serial and two-process runtime modes from the pinned snapshots and traces. All four deterministic output files must match byte-for-byte; wall-clock timings and RSS are measured anew and are not expected to match exactly.

The public closing receipts under `artifacts/v2/ra4-final-001/` record actual archive/restore sizes, reproduction outcomes, protected-file checks, total evidence footprint and final CI status. These closing receipts accompany the source archive; they are not recursively embedded in the archive they hash. No original pilot directory, live database, credentials or network access is required by the restored calculation.

## Operational and scientific boundaries

Schedules and paper/live/test transport remain disabled. The pre-existing separately authorized data collector is neither stopped nor reconfigured. The synthetic runtime benchmark's temporary processes exit at completion. Parallel inference offers no useful benefit at this scale, so serial operation remains the recommendation. Hardware capacity, forecast skill and financial execution are separate gates; the final archive certifies reproducibility, not alpha, exact historical tradability or a large-scale production deployment.
