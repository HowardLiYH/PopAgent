# BTC/ETH/SOL execution-fidelity upgrade — EF0–EF3

The owner authorized a free execution-fidelity upgrade of the frozen2025 benchmark, fixed models, checklist updates, stage-by-stage push/merge, and disabled schedules/live trading. Starting main6054b50;271 V2 tests;74/126 master tasks. This new scope supersedes the SF stop only for EF0–EF3. No untouched scientific sample is opened.

- [x] EF0: inventory and hash-lock original2025 inputs, all13 benchmark rows, scope and exact free acquisition manifest.
- [x] EF1: acquire/audit permitted native crypto hourly mark history; retain checksums, clocks, gaps and failed requests.
- [x] EF2: implement additive mark-valued accounting/admission with separate trade execution and actual funding references; independent synthetic tests and causal guards.
- [x] EF3: execute all frozen comparisons, isolate fixed-fill valuation from adaptive sizing, report results/trades/equity/limits, reproduce from archive, update canonical acceptance and merge.

## Frozen research comparison

[Protocol](../../configs/v2/ef_benchmark_frozen.json) pins the existing verified-funding crypto2025 family: cash plus P1 long/P2 trailing60-day direction × R0 EWMA/R1 HAR/R2 age-switch × base/double cost,13 rows. All existing daily weight tapes, omission masks, models, forecasting targets, directions and old results remain fixed. No refit, new feature, threshold search or selection of the previously best return. The old R2/R1 equality for mature crypto is retained, not used to omit inconvenient rows.

Two views answer different questions. First, revalue the actual old fill quantities at observed marks to isolate valuation effects. Second, feed unchanged daily weights to an additive mark-valued account with the existing independent admission/OMS rules: changing account equity/valuation can change quantity, risk rejection and later funding. Report those changes rather than implying an identical trading path. Trade-return variance forecasts keep their original target; improved mark inputs do not recalibrate them.

Native trade opens remain fill proxies at the next hour, with5bp fee/1bp slippage and doubled10bp/2bp controls. Tick1e-8, quantity step1e-6, minimum notional1USDT,10,000USDT initial cash, existing gross/concentration/full-notional margin and2% gap reserve remain explicitly supplied research assumptions, not recovered2025 venue rules. All positions remain marked at the final boundary; no fictitious terminal sale. Exact historical fees/filters, liquidity/queue priority, maintenance tiers, liquidation and capacity remain unvalidated.

## Source and resource envelope

[Exact manifest](../../configs/v2/ef_mark_manifest.json):39 monthly1h mark-price ZIPs plus39 checksums, BTC/ETH/SOL December2024–December2025. December2024 only supplies initial pre-decision valuations; outcomes are2025. The first six requests form a retained schema/access probe and count in the same78-request total. No speculative symbols, fallback source, redirects or retries. Abort affected acquisition on denial, missing objects, uncertain rights, checksum/schema/gap failure or caps; continue independent permitted engineering.

[Vision terms](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md), version1 datedAugust26,2026, permit noncommercial historical personal research and require attribution/share-alike for derived outputs. This acquisition is Binance-native crypto mark-bar history under that source scope; it does not include restricted TradFi vendor series. The [official API schema](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data) distinguishes mark-price bars from the mark attached to each funding charge. Archive bars are not exact settlement-event references. The public catalog page is documentation visibility, not a coverage guarantee; actual objects must pass the manifest audit.

[Envelope](../../configs/v2/ef_envelope.json):$0;78 market requests;12MB received payload;45minutes per phase;400MB complete new evidence including archive/restore copies;6GB free reserve. These are new bounded limits, not reuse of closed SF/XP quotas. Small reports stay within1MB/file and5MB/run Git policy; complete records remain local. No deletion, external backup purchase, account/credentials, provider messages, collector changes, logger activation, schedules, orders or reserved outcomes.

All relevant hourly marks must be complete and positive. Historical availability is explicitly modeled at boundary+5minutes; actual2026 archive receipts are separately retained. Trade prices cannot silently fill missing marks. Use original verified Regular funding events and held quantity strictly before effective time; never replace their actual reference with a candle mark. A continuous hourly grid does not establish intrahour liquidation fidelity.

## Acceptance and delivery

Require unchanged baseline hashes and exact daily weight tapes, strict decision/fill timing, zero-return cash control, all13 rows retained, fee/slippage/funding separation, independent cashbook error<=1e-18 and exact saved-command restore. Test missing/stale/invalid or misidentified marks, changed future values, mixed trade/mark/funding semantics, restart and cost accounting. This is an execution/valuation sensitivity on inspected development data: no new statistical superiority or profitability promotion.

[Baseline inventory](../../artifacts/v2/ef0-scope-001/baseline.json) and [protected files](../../artifacts/v2/ef0-scope-001/protected.json) preserve1,687 pre-EF files except current-status documents. D05/P70/P86 may gain scoped evidence; no canonical checkbox changes until the full original acceptance is actually met. Schedules and live/test trading remain disabled throughout.

EF1 [source audit](EXECUTION_FIDELITY_DATA.md):78requests/780,188bytes/$0,28,512 marks and all required boundaries complete;275 tests. Acquisition closed.

EF2 [engineering acceptance](EXECUTION_FIDELITY_ENGINEERING.md):283 offline tests pass, including eight new accounting/replay cases. Frozen benchmark execution follows in EF3.

EF3 [results and checkpoint](EXECUTION_FIDELITY_RESULTS.md): all 13 cases completed and reproduced exactly from a fresh 579-file archive restore; 178,698 states reconciled. [Reproduction](EXECUTION_FIDELITY_REPRODUCE.md). No refits or canonical promotion; acquisition and execution scope closed.
