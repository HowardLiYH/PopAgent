# M2 cached-market forecasting checkpoint

Run `v2-cached-marks-exploratory-001`, artifact r2. [Frozen protocol](M2_CACHED_PROTOCOL.md), [comparisons](../../artifacts/v2/m2-cached-001-r2/comparisons.json), [manifest](../../artifacts/v2/m2-cached-001-r2/manifest.json), [56-test JUnit](../../artifacts/v2/m2-cached-001-r2/tests.xml).

Four distinct, training-frozen experts across price and perpetual-context domains now emit compatible four-hour simple mark-return forecasts. Equal, training-best fixed, Hedge, fixed-share, rolling, discounted and contextual gates receive identical inputs and strictly matured outcomes. All nine seed files match their earlier frozen SHA-256 hashes. Data acquisition requests for this study: **zero**.

**No robust equal-weight forecasting advantage is established.** Equal has higher mean MSE than zero in all six asset/year slices. Most descriptive paired seven-day block intervals include zero. SOL 2025 is the clearest negative result; this is exploratory, with multiple comparisons and previously inspected historical periods.

| Asset / origin year | Decisions | Equal MSE minus zero | Descriptive 95% interval |
|---|---:|---:|---|
| BTCUSDT / 2025 | 2190 | 1.22e-07 | [-1.55e-07, 4.03e-07] |
| BTCUSDT / 2026 | 1823 | 1.97e-07 | [-1.19e-07, 5.59e-07] |
| ETHUSDT / 2025 | 2190 | 6.28e-07 | [-1.69e-07, 1.41e-06] |
| ETHUSDT / 2026 | 1823 | 3.15e-07 | [-2.22e-07, 9.14e-07] |
| SOLUSDT / 2025 | 2190 | 1.3e-06 | [3.32e-08, 2.68e-06] |
| SOLUSDT / 2026 | 1823 | 3.36e-07 | [-6.9e-07, 1.67e-06] |

A0/A1 uses the same Ridge class and matched feature-eligible rows. Adding funding/basis does not establish a robust gain either; all declared model/baseline contrasts are included in the comparisons file. Forecast/weight logs are losslessly compressed CSV (`*-forecasts.csv.gz`, `*-weights.csv.gz`); model snapshots, coverage and provenance are per asset.

Training ends before 2024; 2024 is the declared validation/adaptation prefix. Base coefficients/scaling remain frozen, while every gate updates only on older matured outcomes. The test is 2025 through October 2026, independently scored per asset. Funding availability is conservatively modeled one hour after settlement, expires after 12 hours, and is not zero-filled. Historical bar publication is modeled at close plus five minutes. Actual historical receipt times are unknown. Cached prices are float representations from the earlier seed, not exact original exchange decimal strings. Missing OI/L2 are explicitly excluded.

The first export exposed a final-boundary issue: the last origin in 2026 had a label available after the declared test end. r2 purges that one decision per asset and drains all remaining mature feedback by the terminal clock. No model, feature or hyperparameter changed in response to results. The initial local export is superseded and not another scientific experiment.

F20/F21/F23 and D20 forecasting scope pass. F22 untouched final confirmation, F25 full equity metrics, F26 execution sensitivity and F27 full four-expert-to-ledger integration remain open. **G2 is partial, not passed**: these are forecast comparisons, not a complete integrated financial benchmark. G1 validates the separate simulator, not the numerical investment value of these predictors. Future unseen evaluation remains distinct from these already inspected dates.

Later in the same session, the user explicitly authorized Binance access after enabling their VPN. Three bounded public futures probes returned HTTP 200 with current server/mark/book timestamps. [Probe receipt](../../artifacts/v2/binance-access-20261130/probe.json). This later probe is not a data source for the cached experiment, and does not transform historical forecasts into prospective predictions.
