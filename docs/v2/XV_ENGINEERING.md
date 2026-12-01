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
