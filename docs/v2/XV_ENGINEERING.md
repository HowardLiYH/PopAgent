# XV2 — causal implementation and reproduction

The additive `trading_agents/v2/cross_asset/` package reads only pinned native prices. Immutable rows preserve venue/namespace/unit, exact source/event/receipt timestamps and separately modeled +5-minute availability. Windows require consecutive eligible prices. Midnight forecasts exclude the boundary-t price; monthly fits reject labels whose maturity is at or after the cutoff. No old learning/execution/ledger behavior is changed.

`configs/v2/xv_frozen.json` records the fixed specification; it is not a tuning interface. V4/V5 are ridge partial pooling, not routed MoE. Empirical residual smearing, safe exponentiation and all fit capacities are logged. Real age uses verified notices and uncertainty; emulated history caps remove excluded target observations from every fit, transform, correction and donor context. Every attempted fit is retained, including unavailable local models.

```mermaid
flowchart LR
 A[Hash-pinned native ZIPs] --> B[Immutable hourly rows]
 B --> C[25-price targets and lagged HAR features]
 C --> D[Monthly mature-label fits]
 D --> E[Local / pooled / deviations / context controls]
 E --> F[All forecasts and masks]
 F --> G[Matched losses and calendar-block intervals]
 G --> H[Exploratory decision only]
```

Run with the pinned V2 requirements and single-thread CPU environment:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/v2/check.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/v2/run_xv.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/v2/analyze_xv.py
```

The runner disables network sockets and refuses to overwrite an existing outcome directory. Full normalized rows, features, forecasts, fit snapshots and attempted-fit counts remain local under `.evidence/xv-model-001/`; public aggregates use `artifacts/v2/xv-model-001/`. Hash-addressed fit snapshots include the input/config hash, cutoff and exact training-row hash. Tiny-fixture reruns must reproduce predictions and fits exactly. Statistical code publishes all 36 model pairs per frozen cell, plus the distinct primary triple mask; marginal loss tables with different coverage must not be used as a matched ranking.

[Validation receipt](../../artifacts/v2/xv-engineering-001/validation.json): full V2 179 passed (17 XV cases), including hand arithmetic, 25 endpoints, exact timing/future mutation, no-trade/gaps, launch uncertainty, ridge first-order conditions, smearing, unseen assets, cap isolation, deterministic restart and QLIKE identities. Bootstrap retains empty calendar dates and joint asset observations; require four full calendar blocks containing observations and twenty observed dates. The known old transfer-timing failure is unchanged; no frozen legacy experiment was rerun. Same-agent validation is not independent replication.

Actual XV3 runs completed from source commit `5b4892459a6d35302d86d722553b10109bedfb51`: 14 study/scenario runs, 26,530 row records, 4,730 fits. [Resources/input hashes](../../artifacts/v2/xv-model-001/run.json). No residual-smearing clipping occurred. A pandas future-dtype warning was logged; the pinned version completed normally.

The complete canonical input/model archive is local at `.evidence/xv-model-001.tar.gz`. Its [manifest](../../artifacts/v2/xv-model-001/archive.json) pins 422 members, including all native inputs and every fit in `fits.jsonl`. Redundant per-fit cache copies are losslessly reconstructed by `python tools/v2/restore_xv_fits.py RESTORED/.evidence/xv-model-001`; all 4,730 original byte hashes/sizes were verified after an actual restore. No trial or fit is omitted. Source code is pinned in Git; actual raw paths are in the manifest. Local-only archives have no independent remote backup guarantee; nothing is deleted.


For a later verification session, use fresh output directories. These commands read only the preserved local bundles and fixed forecasts:

```sh
python tools/v2/evidence_archive.py verify --archive .evidence/xv-model-001.tar.gz --manifest artifacts/v2/xv-model-001/archive.json --extract-to .evidence/NEW-model-restore
python tools/v2/restore_xv_fits.py .evidence/NEW-model-restore/.evidence/xv-model-001
python tools/v2/evidence_archive.py verify --archive .evidence/xv-analysis-001.tar.gz --manifest artifacts/v2/xv-model-001/analysis_archive.json --extract-to .evidence/NEW-analysis-restore
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/v2/analyze_xv.py --reproduce --input .evidence/NEW-model-restore/.evidence/xv-model-001 --artifact .evidence/NEW-reproduced-tables
```

The `--reproduce` wrapper verifies every original checkpoint hash/size before granting a fresh 45-minute analysis-only budget, refuses an existing output destination, and creates the new one. This fixes future restore usability; the forecast models, statistical calculations, source hashes and original reported outputs are unchanged. It never refits, downloads data or opens a new sample. Compare scientific JSONs byte for byte; `tables.json` legitimately differs in runtime and wrapper source hash. The original analysis snapshot and all row-level losses/masks are in the separate analysis archive. Derived-data attribution follows the data-stage notice; full bundles remain local.
