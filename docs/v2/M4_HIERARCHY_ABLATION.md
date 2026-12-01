# M4 structural comparison — frozen candidate not supported

The declared slow-domain, shrunk-local hierarchy **does not earn promotion**.
Its macro synthetic MSE is 24.74% worse than fixed-share and 13.23% worse than
flat contextual. The paired 95% seed-cluster intervals are +20.87% to +29.14%
and +12.55% to +13.94%, respectively. Stationary protection also fails: +101.24%
versus fixed-share and +32.29% versus contextual. Measured gate CPU is 4.42×
contextual, above the frozen 2× ceiling. Classification: **not supported for this
candidate**, not a claim that all hierarchical methods must fail.

The [learning specification](LEARNING_SPEC.md) was published in Stage 5; the
[execution details](M4_RUN_PROTOCOL.md), runner and independent tests were published
before outcomes in [Stage 6](https://github.com/HowardLiYH/PopAgent/commit/52bf362f0b427465d9e93b03f80a943b07eec3cf).
No settings, seeds or thresholds changed after evaluation. Implementation and
artifacts are on [draft PR #7](https://github.com/HowardLiYH/PopAgent/pull/7), Stage 7.
Reviewer: Codex self-review; independent human review remains outstanding.

## Synthetic evidence

96 paired cases: eight generator families × seeds 5100–5111, each 512 hourly
decisions, four-hour delayed full-information feedback and test origins 128–511.
Nine methods share expert forecasts, causal contexts, masks and outcomes.
The primary contrast resamples 12 seed clusters, keeping all eight families
together within each cluster. These results describe this frozen benchmark.

| Method | Macro MSE change versus fixed-share | Paired 95% interval |
|---|---:|---:|
| Equal | +69.39% | +62.92% to +76.12% |
| Flat contextual | +10.17% | +7.12% to +13.61% |
| Slow flat contextual | +41.50% | +36.74% to +46.99% |
| Declared hierarchy | +24.74% | +20.87% to +29.14% |
| No local shrinkage | +24.76% | +20.73% to +28.86% |
| Fast domain update | −0.41% | −2.85% to +2.16% |
| Both restrictions removed | −0.39% | −2.98% to +2.44% |
| Permuted domain groups | +2.88% | +0.10% to +5.77% |

The ablations suggest the slow update clock contributes to this candidate's loss;
that is an interpretation of the declared controls, not a new causal or universal
theorem. The faster variants do not demonstrate the required improvement over
fixed-share. No variant is silently selected for promotion. Hierarchy has 15 stored
competence/context parameters versus 18 contextual coefficients; this is approximate
capacity comparison, with actual computation measured rather than assumed equal.

All case-level losses, recurrence windows, censored recovery, regime-conditional
utilization, two-switch comparator regrets, parameter counts, CPU times, seeds and
trace hashes are in [the trials](../../artifacts/v2/m4-structural-001/synthetic-trials.json).
One complete [trace](../../artifacts/v2/m4-structural-001/abrupt-5100-trace.json)
was rerun exactly. The two-level and effective-flat predictions agree to 1e-12;
factorization alone adds no expressive power.

## Previously inspected market periods

The exact four M2 r4 expert forecasts are reused, without refitting. All gates
cold-start on January 1, 2025 and receive identical training-scaled causal context.
There are 4,013 matched origins per asset: 2,190 in 2025 and 1,823 in 2026 through
October. Labels are scored once, strictly after availability. Three assets are
evaluated separately, not treated as independent evidence or as a joint portfolio.

All 12 hierarchy contrasts against fixed-share and contextual across the six
asset-years have descriptive seven-day block intervals crossing zero. Relative
mean differences are tiny (approximately −0.0023% to +0.0176%). This does not
establish a meaningful hierarchy improvement. The full-feature `perp_ridge`, the
individual experts, equal and zero controls are included in
[all market comparisons](../../artifacts/v2/m4-structural-001/market-comparisons.json).
These already inspected periods remain exploratory, with estimated historical
availability; the reserved unseen window is still disabled.

## Financial secondary and its limit

The same January 1–7, 2025 BTC engineering week was run for cash, equal,
fixed-share, contextual and hierarchy under three shared fee/slippage/latency
conditions. Each of the 15 trials reproduced exactly. All four active methods
made the same three base-case fills: final equity 10,023.650700202259275785 from
10,000, with fees 2.0110668 and funding −1.752232997740724215. Higher slippage
reduced equity to 10,021.640549002259275785; two-hour latency expired orders with
no fills. Cash remained flat. No-trade/equal/fixed-share complete logs are
byte-identical to the prior M2 controls.

Thus this sample shows **no incremental financial gain from hierarchy**. It verifies
integration, not a sufficiently powered risk-matched utility result. Annualized
CAGR is withheld. L46 remains partial until a longer eligible utility protocol is
frozen and evaluated; no altered model settings or inspected period is passed off
as confirmation. [Full financial results](../../artifacts/v2/m4-financial-001/summary.json).

## Acceptance, reproducibility and next action

69 offline tests pass, including an independent four-gradient calculation,
timing, missing-domain masks and effective-weight equivalence. Formatting/lint pass;
the Stage 5 GitHub offline workflow also passed. Both new runs contain code snapshots,
config/protocol hashes and file manifests. All 18 compressed logs were decompressed
and fully parsed: every CSV cell is a timestamp or finite number, weights normalize,
typed simulation records validate and ledger/OMS checkpoints restore.
[Publication audit](../../artifacts/v2/m4-validation-001/publication-audit.json).

Commands (use the pinned V2 environment, from the repository):

```sh
python tools/v2/run_hierarchy.py PATH_TO_SEED NEW_M4_OUTPUT
python tools/v2/run_vertical.py PATH_TO_SEED artifacts/v2/binance-funding-sample-20261130/btc-2025-01-funding.json NEW_FINANCIAL_OUTPUT --structural
python tools/v2/check.py
```

External API/data spend and requests for these runs: $0 and zero. Local CPU/storage
are measured resources, not zero-cost infrastructure. Fixed-share is the strongest
required simple synthetic baseline here; contextual remains a comparison. Neither
is promoted as market alpha. Continue M5 controls and joint portfolio/systems work;
any revised hierarchy needs a new predeclared hypothesis and fresh evaluation.
