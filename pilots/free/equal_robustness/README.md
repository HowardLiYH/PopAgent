# Equal-forecast robustness follow-up

The equal forecast average was chosen after observing the BTC pilot. This follow-up tests the same rule across BTC/ETH/SOL and additional periods, without tuning the rule to the new outcomes. See `protocol.json`, committed before the new runs.

**Result: the broader replication fails.** From January 2022 to October 31, 2026 00:00 UTC, the unchanged model returns +15.93% on BTC, -31.19% on ETH and -38.47% on SOL after six-basis-point per-side costs and funding. The original BTC window reproduces, but the ETH/SOL advantage is not established and BTC is sensitive to costs and input delay. Read the [final report and figures](results/FINAL_ROBUSTNESS.md) and [complete primary results](results/STAGE2_PRIMARY.md). No data purchases are justified by this evidence.

Stages, each pushed separately:

1. Freeze the protocol and validate date alignment / joint statistical checks.
2. Acquire verified free ETH/SOL archives; publish the primary matched cross-asset and period results.
3. Publish the predeclared cost, delay, training-history and concentration checks, final report and figures.

The primary four contrasts concern ETH and SOL, using common date-block resampling and multiplicity-adjusted intervals. Earlier BTC results motivate this test and are not counted as new confirmation. An equal mean of forecasts is followed by the original trading policy; it is not an equal-weight portfolio of the assets.

All data, full forecasts, and ledger artifacts stay local. Compact results, input/source hashes, reports and code are committed. No paid data or cloud compute is used. Run with the parent pilot's requirements and Python 3.11+.

From the repository root, in the environment described in `pilots/free/requirements.txt`:

```sh
python pilots/free/equal_robustness/download.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python pilots/free/equal_robustness/run.py --stage primary
python pilots/free/equal_robustness/report.py --stage primary
python pilots/free/equal_robustness/validate.py --stage primary
# Primary results were reviewed and pushed before the sensitivity run.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python pilots/free/equal_robustness/run.py --stage sensitivity
python pilots/free/equal_robustness/report.py --stage sensitivity
python pilots/free/equal_robustness/validate.py --stage sensitivity
python pilots/free/equal_robustness/render.py
```

The downloader reuses verified original BTC files when present and fetches missing files from the public archive. It requires no keys, account or paid API. This snapshot contains 711 monthly archives plus 25 official daily repairs, about 13.8 MB compressed in total. Official archives may later change: compare `results/data_manifest.json` hashes when reproducing the frozen study.

The original `pilots/free/results/financial_metrics.csv` supplies the BTC trigger reference. Original saved forecasts are compared if those local artifacts also exist; their absence does not skip the mandatory ledger-metric reproduction. The original scripts/protocol/results are unchanged.

Fifteen tests run through the validator. To run them alone:

```sh
python -m unittest discover -s pilots/free -p 'test_*.py'
python -m unittest discover -s pilots/free/equal_robustness -p 'test_*.py'
```

The exact SOL funding-schedule transition and failed supplementary REST check are described in [DATA_NOTE.md](DATA_NOTE.md). Recorded funding payments are preserved. The one-observation interpretation sensitivity does not change the decision.

Staged publication: [protocol and alignment tests](https://github.com/HowardLiYH/PopAgent/commit/dc4e578b9143a5d1c47ee63684e021e0961b6f2f), [data validation and SOL exception](https://github.com/HowardLiYH/PopAgent/commit/8d4dcd7afffca31d93b63a98388d1ec43103522e), [primary results](https://github.com/HowardLiYH/PopAgent/commit/3e1d9cec6c65de0e9f15ae1288294d9586c8c233), then sensitivities/final report in the same [draft PR #4](https://github.com/HowardLiYH/PopAgent/pull/4). No merge or live-trading change is part of this work.
