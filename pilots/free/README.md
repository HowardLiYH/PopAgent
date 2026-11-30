# Free research pilot

This isolated pilot replaces the audited approximate backtest with a signed-quantity ledger and causal comparisons. It does not change the legacy trading engine or submit orders.

The protocol is frozen in `protocol.json` before pilot model runs. All dates, feature sets, costs, horizons, comparisons and prior exposure to results are declared there. The extra mark/trade basis feature is a separate ablation; it cannot be mistaken for the contribution of trade flow. Cross-venue OI is omitted pending independent timestamp/data verification.

Stages, each published as a separate commit:

1. Freeze protocol; correct accounting and feedback timing; validate golden fixtures.
2. Download free official archives, run matched price/funding/flow comparisons, publish every planned result.
3. Assess public liquidation-map data quality and availability; publish the feasibility gate and final decision.

Use Python 3.11+ in a separate environment with `pip install -r pilots/free/requirements.txt`.
Run tests with `python -m unittest discover -s pilots/free -p 'test_*.py'`.

From the repository root:

```sh
python pilots/free/acquire.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python pilots/free/experiment.py
python pilots/free/render_results.py
```

The archive downloader verifies every ZIP against Binance's published SHA-256 checksum. Nine missing days in monthly mark archives are repaired from separately verified official daily files; prices are never forward-filled across these gaps. Download size for the full price/funding/flow study is about 5 MB. Optional `--cache-dir` on the downloader reuses an existing cache, still verifying the hashes. All models use identical calendar periods and eligible rows.

Read `results/STAGE2_RESULTS.md` for the matched experiment and its predeclared gate. Forecast/equity/fill parquet artifacts are regenerated locally under `artifacts/`; compact metrics, manifests and source code are committed. The April–October 2026 extension is new to these local experiments, not a prospective live trial. No OI, order-book, hierarchy, memory or transfer conclusion follows from this study.

Funding cashflows use realized settlement rates at scheduled boundaries on the pre-rebalance quantity. Millisecond timestamp jitter is rounded only after validation. Hourly mark-open values approximate the settlement mark. Positions are sized against equity after trading costs; all trades, including the final close, pay costs. Equity includes flat periods and the starting value. Drawdown is hourly, not tick-level. No historical fee-tier, queue, market-impact or full liquidation-engine accuracy is claimed.

Data remain local and ignored. Published manifests record URLs, hashes, sizes, checksums and quality checks. No credentials, accounts, paid requests, or user-specific filesystem paths are required by the pilot.
