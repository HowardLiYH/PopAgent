# C0–C7 reviewer command pack

Use the existing repository environment with Python3.11+, pinned repository dependencies,
and `PYTHONPATH=.`; set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`. No credentials or
network are required for the following checks. Use a fresh output directory each time.
Do not overwrite a prior failed or accepted run. Keep6GBfree if using the unchanged
runtime guard; the owner's specific C6–C7allowance is recorded separately and does not
weaken archived capacity acceptance thresholds.

```sh
python tools/v2/check.py
python -m ruff check trading_agents/v2 tests/v2 tools/v2
python -m ruff format --check trading_agents/v2 tests/v2 tools/v2
python tools/v2/full_pipeline.py --assets 1 --registry configs/v2/full_release_registry.json --output .evidence/reviewer-btc
python tools/v2/full_pipeline.py --assets 3 --reference-fixture --output .evidence/reviewer-three
python tools/v2/run_full_release.py --output .evidence/reviewer-integration
python tools/v2/run_full_readiness.py --output .evidence/reviewer-readiness
```

The17-case release asserts independent cashbook equality, exact checkpoint replay,
minimal/full execution equality, six missing-domain cases and two stress cases.
The CLI inputs are explicitly synthetic; a generated HTML report is not a live dashboard.
A later reviewer may rerun the frozen serial capacity benchmark if resource limits permit:

```sh
python tools/v2/benchmark_full_pipeline.py --config configs/v2/scaling/full_c01.json --output .evidence/reviewer-capacity
python tools/v2/drill_full_process_recovery.py --output .evidence/reviewer-recovery
```

The last tool self-kills only its own synthetic child after an interrupted write. It must
run outside the test suite's subprocess-denying guard; child network remains denied.
Never kill a collector, user process or service to reproduce the fault.

## Local complete archives

Each `artifacts/v2/full-*/archive*.json` lists every relative path/hash, source commit,
compressed/uncompressed size and rights. Corrected C4bundle is`full-c4-001-r2.tar.gz`;
its earlier bundle and failed guard-test/capacity logs remain retained. C1/C3include
raw permitted data and all fit/prediction attempts locally. Public GitHub summaries
are not substitutes for those local archives. Request lawful access from the owner
before using a restricted bundle; a local hash is not a remotely available backup.

```sh
python tools/v2/evidence_archive.py verify --archive .evidence/archives/full-c6-001.tar.gz --manifest artifacts/v2/full-c6-001/archive.json --extract-to .evidence/reviewer-c6-restore
```

For actual source-study reproduction use the commands/protocol/hash manifests in
[O1](OPTIONS_INTELLIGENCE_RESULTS.md), [flow](FLOW_RISK_AND_SOURCE_RESULTS.md),
[settlement](FULL_SETTLEMENT_READINESS.md) and [XP](XPR_REPRODUCE.md). Restore local
bundles into an isolated checkout at their recorded source commits; do not refetch,
retune, reopen reserves, change source assumptions or silently substitute unavailable
files. O1/flow exact repeated numerical outputs and independent QLIKE arithmetic have
already been retained. A new human reproduction is still outstanding.
