# Free research pilot

This isolated pilot replaces the audited approximate backtest with a signed-quantity ledger and causal comparisons. It does not change the legacy trading engine or submit orders.

**Equal-forecast follow-up:** [BTC/ETH/SOL and period robustness results](equal_robustness/results/FINAL_ROBUSTNESS.md) reproduce the original BTC window but fail broader transfer: full-period equal returns are +15.93%, -31.19%, and -38.47% respectively. [Reproduction and staged commits](equal_robustness/README.md) use free data and unchanged model settings.

**Frozen forward paper test:** [implementation and operating instructions](forward/README.md) define a 180-day fixed-calendar test, append-only predictions and simulated trades, and hourly local runs. [Setup evidence](forward/results/SETUP_REPORT.md) records initialized flat accounts and 28 passing tests. Live collection is currently blocked by the official endpoint's HTTP 451 response; zero forward predictions or fills are claimed.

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

For the free liquidation-data audit, run `python pilots/free/liquidation_feasibility.py`. It downloads about 202 MB of the public Hugging Face subset at a pinned revision, verifies provider LFS SHA-256 hashes, and publishes aggregate quality checks and prototype maps. It never requests the billed S3 archive. See `results/STAGE3_LIQUIDATION.md` for coverage, missing thresholds, cutoff limitations and the decision. Public source license: [Hydromancer Reservoir, CC BY 4.0](https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir). Derived map tables credit this provider; wallet-level records remain local.

The final recommendation remains **no spending or full-system escalation**. The primary flow experiment did not pass its gate; the free liquidation subset supports engineering prototypes but does not satisfy the daily-series and historical-cutoff requirements. These are research findings, not instructions to deploy a strategy.

Funding cashflows use realized settlement rates at scheduled boundaries on the pre-rebalance quantity. Millisecond timestamp jitter is rounded only after validation. Hourly mark-open values approximate the settlement mark. Positions are sized against equity after trading costs; all trades, including the final close, pay costs. Equity includes flat periods and the starting value. Drawdown is hourly, not tick-level. No historical fee-tier, queue, market-impact or full liquidation-engine accuracy is claimed.

Data remain local and ignored. Published manifests record URLs, hashes, sizes, checksums and quality checks. No credentials, accounts, paid requests, or user-specific filesystem paths are required by the pilot.
