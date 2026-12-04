# Financial Risk and Control — animated overview

**Yuhao Li · 58 seconds · 4 December 2026**

Synthetic narration (Kokoro Michael), not a recording of the author’s voice.

## 00:00:00 — Does better forecasting make a better decision?

Can a better risk forecast make a better portfolio decision? This project tests the entire chain.

## 00:00:07 — A shared predictor, residual experts and a router

A shared predictor estimates variance. Three residual experts correct its log forecast, while a learned router weights their contributions.

## 00:00:17 — One forecast set, two separate evaluations

Frozen forecasts for Bitcoin, Ether, and Solana enter two evaluations: a fixed-basket risk-sizing diagnostic, and a separate simulated trading account.

## 00:00:29 — The incremental routing benefit is inconclusive

Across three hundred sixty-four paired dates, the routing advantage over direct context was inconclusive. The pooled baseline had the lowest risk-target point loss.

## 00:00:40 — All twelve risky account replays lost money

All twelve risky account replays finished below their starting value, after the declared costs and funding.

## 00:00:48 — Evaluate the complete chain

The lesson: evaluate forecasts, decisions, and account outcomes separately. Better prediction alone does not establish financial value.

## Evidence and interpretation

- The model mixes bounded log-variance corrections; it is not an arithmetic average of variance forecasts. Gate weights in the animation are illustrative.
- The 364-date fixed-basket diagnostic and 365-day inverse-volatility account replay are separate evaluations of reused 2025 BTC/ETH/SOL evidence.
- The primary paired interval spans zero: neither superiority nor equivalence is established. Pooled HAR’s ranking is descriptive.
- All twelve risky replays lose money under the declared execution assumptions. This does not identify a cause or predict future returns.
- Forecast-scale caps did not bind in the sample. No claim of algorithmic novelty, profitable trading or deployment readiness is made.

[Read the paper](../../../docs/v2/paper_completion/paper.pdf) · [Evidence and build instructions](../../../docs/animated-overview/README.md)
