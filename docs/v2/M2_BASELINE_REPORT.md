# M2 miniature PopAgent validation and forecasting results

**G2 passes for the disclosed BTC engineering slice; no trading advantage is established.** Four distinct frozen experts across price/perpetual domains now feed conventional aggregation, a shared signed policy, deterministic risk, simulated OMS, reconciled accounting and mature expert feedback. 64 offline tests pass. [Integration protocol](M2_VERTICAL_PROTOCOL.md) · [12 trial summaries](../../artifacts/v2/m2-vertical-001-r3/summary.json) · [integration manifest](../../artifacts/v2/m2-vertical-001-r3/manifest.json) · [test evidence](../../artifacts/v2/m2-vertical-001-r3/tests.xml).

## Cached-market forecast study

[Protocol](M2_CACHED_PROTOCOL.md) · [final comparisons](../../artifacts/v2/m2-cached-001-r4/comparisons.json) · [manifest](../../artifacts/v2/m2-cached-001-r4/manifest.json). All nine BTC/ETH/SOL seed files match frozen hashes. No acquisition requests were used for this forecast study. Training ends before 2024; 2024 is the adaptation prefix; 2025–October 2026 are exploratory evaluation. Four models: price Ridge, calibrated momentum, price/perp Ridge, funding-bucket means. Equal/best-fixed/Hedge/fixed-share/rolling/discounted/contextual controls receive identical compatible forecasts and strictly matured outcomes.

Equal has higher MSE than zero in all six asset/year slices. Most descriptive paired seven-day-block intervals include zero; SOL 2025 is the clearest negative slice. Adding funding/basis does not establish robust incremental forecast value. All declared contrasts, complete compressed forecast/weight CSVs, model snapshots, coverage and provenance are published.

| Asset / origin year | Decisions | Equal MSE minus zero | Descriptive 95% interval |
|---|---:|---:|---|
| BTCUSDT / 2025 | 2190 | 1.22e-07 | [-1.55e-07, 4.03e-07] |
| BTCUSDT / 2026 | 1823 | 1.97e-07 | [-1.19e-07, 5.59e-07] |
| ETHUSDT / 2025 | 2190 | 6.28e-07 | [-1.69e-07, 1.41e-06] |
| ETHUSDT / 2026 | 1823 | 3.15e-07 | [-2.22e-07, 9.14e-07] |
| SOLUSDT / 2025 | 2190 | 1.3e-06 | [3.32e-08, 2.68e-06] |
| SOLUSDT / 2026 | 1823 | 3.36e-07 | [-6.9e-07, 1.67e-06] |

These periods were previously inspected. Publication times are modeled, not observed historical receipts. OI/L2 are absent; missing funding is not zero-filled. Cached price values retain the earlier floating-point representation, not exact original decimal strings. The final unseen window is separately [reserved and disabled](../../configs/v2/experiments/confirmation_reservation.json). No confirmation has run.

## Integrated financial engineering slice

One BTC week, January 1–7 2025: 168 hourly marked states, 42 decision clocks, 21 exact funding settlement rates/marks obtained by one newly authorized public request. The output includes four expert forecasts per clock, 164 mature expert-evidence records, effective weights factored into within-domain and global masses, targets, risk decisions, orders, fills, accounting and restart state. The factorization is algebraically equivalent to a flat learner; it is not the M4 structural hypothesis. One final four-hour outcome is unavailable at fixture end and is not imputed.

Twelve declared controls: no trade/equal/Hedge/fixed-share × base cost, higher slippage and two-hour latency. Every trial repeated identically. Base equal/Hedge/fixed-share all produce the same three fills and final equity 10023.650700202259275785 from initial 10000: +27.414 price/execution PnL −2.0110668 fees −1.752232997740724215 funding. Higher slippage reduces equity to 10021.640549002259275785. Two-hour latency causes orders to expire and leaves equity flat. Cash remains flat. Identical trades across gates do not establish an adaptation benefit.

This is one engineering week using next completed-hour trade-close proxies, 1% aggregate-bar volume participation and conservative metadata. It does not reconstruct executable books, queue priority, full historical margin tiers, liquidation or trading capacity. No CAGR/Sharpe is annualized from this short sample. Equity metrics remove external cash flows and include the initial high-water mark. All forecast metrics remain separate from cash-flow PnL.

## Corrections, reproducibility and decisions

The initial cached export was corrected at the final label boundary (one last origin per asset removed). The next audit found forecast production one millisecond before modeled feature publication: r3 moved the decision one millisecond after publication and updated label timing consistently. No model/features/hyperparameters were changed based on results. r4 adds self-contained protocol and source snapshots and reproduces all seven r3 forecast/weight/comparison files byte-for-byte. Earlier r2 artifacts remain published but are superseded for causal acceptance. Integration r3 similarly pins exact source/protocol snapshots; its substantive results match r2.

F20–F28, L20 and D20 now have scoped implementation/evaluation evidence. F22 completes split/purge/reservation planning, not future confirmation. G2 engineering passes with the stated fidelity; predictive/financial promotion is not granted. Next is the predeclared M4 structural comparison, plus early joint portfolio and systems work. External data/API/cloud spend $0.

Binance permission was explicitly granted later in the session. Public time/mark/book probes returned HTTP 200. The unchanged frozen forward runner verified its source/state, logged 4,560 observations without error, preserved three missed decisions and resumed its existing hourly schedule. No real orders, credentials, backdated predictions or changed calendar. [Resumption evidence](../../artifacts/v2/binance-access-20261130/resumption.json). The cancelled Hyperliquid health schedule remains deleted.
