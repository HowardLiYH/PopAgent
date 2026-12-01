# Existing-expert quality diagnostic

**Decision: diagnostic complete; no new financial weighting experiment is justified by these results.**
This does not establish that all possible ensembles or different information sources must fail. No model is selected, retrained or promoted.

Run `expert-quality-001` uses only the already-inspected, published `m2-cached-001-r4` forecasts/model metadata. Definitions were committed in `f6d0a95`; the replay-guard API fix `0e6c0a2` occurred before data processing (the first invocation exited before reading inputs). The four-hour mark-return target, stored forecasts and outcomes are unchanged. [Frozen definitions](EXPERT_DIAGNOSTIC_PROTOCOL.md) and [machine-readable manifest](../../artifacts/v2/expert-quality-001/manifest.json) specify exact hashes and arithmetic.

## Coverage and uncertainty

Each asset has 2,190 origins in 2025 and 1,823 in January–October 2026: 4,013 common dates and 12,039 asset/date observations. The assets share market shocks, so those observations are not 12,039 independent samples. All rows match across assets with no calendar gaps inside either period. Seven-day blocks give 53 and 44 nonoverlapping calendar bins, not asserted independent clusters.

The 2,000 circular-block bootstrap draws use the same sampled dates across assets and retain contexts inside each draw. All intervals below are pointwise descriptive 95% percentile intervals on reused outcomes; no simultaneous coverage, power, causal effect or confirmatory significance is claimed. These draws use a new predeclared diagnostic seed and common date draws; they do not replace the original M2 intervals. In particular the original SOL-2025 equal interval was above zero; this diagnostic interval slightly crosses it. That near-boundary Monte Carlo difference cannot justify either promotion or a new tuning run.

## Mean forecast quality

Errors use prediction minus realized return. Bias is in basis points of return (1 bp = 0.0001). MSE and MAE are relative percentage changes from the zero-return forecast; negative favors the expert. Raw MSE, MAE, bias and all intervals are in the linked per-asset outputs.

| Asset/year | Expert | Bias bp [95% CI] | MSE vs zero % [95% CI] | MAE vs zero % [95% CI] |
|---|---|---|---|---|
| BTC 2025 | price_ridge | +1.515 [-1.872, +4.992] | +0.165 [-0.156, +0.468] | -0.074 [-0.248, +0.095] |
| BTC 2025 | momentum_linear | +2.985 [-0.374, +6.379] | -0.031 [-0.281, +0.232] | -0.051 [-0.234, +0.133] |
| BTC 2025 | perp_ridge | +3.300 [-0.108, +6.727] | +0.267 [-0.193, +0.684] | +0.044 [-0.200, +0.279] |
| BTC 2025 | funding_buckets | +4.321 [+0.975, +7.585] | +0.367 [-0.096, +0.870] | +0.325 [-0.018, +0.672] |
| BTC 2026 | price_ridge | +1.794 [-2.398, +6.149] | +0.128 [-0.263, +0.548] | -0.072 [-0.260, +0.127] |
| BTC 2026 | momentum_linear | +3.431 [-0.767, +7.692] | +0.227 [-0.112, +0.588] | +0.121 [-0.081, +0.331] |
| BTC 2026 | perp_ridge | +3.906 [-0.344, +8.231] | +0.308 [-0.275, +0.874] | +0.059 [-0.226, +0.369] |
| BTC 2026 | funding_buckets | +5.748 [+1.539, +9.900] | +0.685 [+0.115, +1.280] | +0.647 [+0.236, +1.061] |
| ETH 2025 | price_ridge | +4.188 [-2.527, +10.535] | +0.582 [+0.100, +1.006] | +0.114 [-0.150, +0.362] |
| ETH 2025 | momentum_linear | +4.317 [-2.324, +10.407] | +0.025 [-0.225, +0.267] | -0.032 [-0.228, +0.160] |
| ETH 2025 | perp_ridge | +3.463 [-3.263, +9.783] | +0.510 [+0.043, +0.921] | +0.041 [-0.208, +0.280] |
| ETH 2025 | funding_buckets | +3.193 [-3.361, +9.169] | +0.057 [-0.183, +0.263] | +0.039 [-0.114, +0.191] |
| ETH 2026 | price_ridge | +4.226 [-1.440, +10.298] | +0.323 [-0.186, +0.802] | -0.005 [-0.268, +0.278] |
| ETH 2026 | momentum_linear | +5.859 [+0.337, +11.703] | +0.311 [-0.092, +0.725] | +0.096 [-0.168, +0.353] |
| ETH 2026 | perp_ridge | +3.420 [-2.250, +9.491] | +0.262 [-0.192, +0.708] | -0.019 [-0.266, +0.247] |
| ETH 2026 | funding_buckets | +4.344 [-1.099, +9.984] | +0.196 [-0.107, +0.499] | +0.107 [-0.087, +0.298] |
| SOL 2025 | price_ridge | +3.323 [-4.373, +10.477] | +0.791 [+0.105, +1.529] | +0.432 [-0.007, +0.853] |
| SOL 2025 | momentum_linear | +9.848 [+2.646, +16.618] | +0.279 [-0.144, +0.712] | +0.225 [-0.070, +0.514] |
| SOL 2025 | perp_ridge | +3.585 [-4.087, +10.772] | +0.970 [+0.243, +1.700] | +0.514 [+0.038, +0.975] |
| SOL 2025 | funding_buckets | +6.192 [-0.932, +12.929] | +0.243 [-0.041, +0.521] | +0.157 [-0.034, +0.346] |
| SOL 2026 | price_ridge | -2.430 [-9.217, +4.530] | +0.611 [-0.310, +1.588] | +0.602 [-0.007, +1.271] |
| SOL 2026 | momentum_linear | +10.157 [+3.707, +16.412] | +0.683 [-0.048, +1.415] | +0.589 [+0.149, +1.051] |
| SOL 2026 | perp_ridge | -2.650 [-9.436, +4.308] | +0.648 [-0.395, +1.729] | +0.640 [-0.009, +1.374] |
| SOL 2026 | funding_buckets | +6.797 [+0.412, +13.042] | +0.370 [-0.086, +0.854] | +0.300 [+0.015, +0.624] |

None of the 24 individual expert/asset/year MSE intervals lies wholly below zero. BTC momentum in 2025 has a small favorable point estimate with an interval crossing zero; the other 23 point estimates are worse. This supports weak measured mean-return information for this model set and target, not a mathematical impossibility theorem.

| Asset/year | Equal MSE vs zero % [95% CI] | Forecast covariance effective rank | Price/perp forecast correlation | Minimum pairwise residual correlation |
|---|---|---:|---:|---:|
| BTC 2025 | +0.137 [-0.185, +0.435] | 2.218 | 0.8635 | 0.9990 |
| BTC 2026 | +0.260 [-0.156, +0.664] | 2.214 | 0.8051 | 0.9989 |
| ETH 2025 | +0.259 [-0.065, +0.548] | 1.121 | 0.9659 | 0.9993 |
| ETH 2026 | +0.230 [-0.163, +0.600] | 1.178 | 0.9449 | 0.9993 |
| SOL 2025 | +0.409 [-0.015, +0.816] | 1.072 | 0.9843 | 0.9970 |
| SOL 2026 | +0.204 [-0.433, +0.911] | 1.077 | 0.9773 | 0.9961 |

The two Ridge forecasts are strongly correlated. The four forecasts are not identical: momentum/funding correlations differ and sometimes have opposite signs. Residual correlations above 0.996 arise partly because every residual subtracts the same large, difficult-to-predict return; they do not prove duplicated features. Effective rank = tr(C)²/tr(C²), for the covariance C of the four forecasts, summarizes concentration of forecast variation and is sensitive to scale.

## Causal context and winner frequencies

Contexts use only preceding mature four-hour outcomes, as specified before calculation: trailing 24-hour compounded momentum and six-return volatility versus a preceding seven-day volatility median. They are causal proxies under the original modeled publication delay, not reconstructions of the original router inputs. Funding inputs cannot be recovered from stored predictions/model metadata, so funding-conditional attribution is unavailable.

| Asset/year/context | Rows | Equal MSE vs zero % [95% CI] | Expert win shares: price / momentum / perp / funding (zero excluded) |
|---|---:|---|---|
| BTC 2025 vol_high | 1049 | +0.146 [-0.430, +0.646] | 31.3% / 20.9% / 22.1% / 25.7% |
| BTC 2025 vol_low | 1093 | +0.108 [-0.340, +0.562] | 41.6% / 25.1% / 14.1% / 19.2% |
| BTC 2025 momentum_positive | 1121 | +0.435 [-0.036, +0.857] | 41.3% / 21.0% / 19.4% / 18.4% |
| BTC 2025 momentum_nonpositive | 1063 | -0.101 [-0.554, +0.359] | 31.4% / 25.6% / 16.7% / 26.3% |
| BTC 2026 vol_high | 877 | +0.069 [-0.529, +0.673] | 33.5% / 19.8% / 19.5% / 27.1% |
| BTC 2026 vol_low | 946 | +0.481 [-0.060, +1.015] | 42.7% / 23.0% / 11.2% / 23.0% |
| BTC 2026 momentum_positive | 928 | +0.230 [-0.191, +0.743] | 40.7% / 21.8% / 15.9% / 21.6% |
| BTC 2026 momentum_nonpositive | 895 | +0.283 [-0.421, +0.894] | 35.8% / 21.2% / 14.4% / 28.6% |
| ETH 2025 vol_high | 1091 | +0.264 [-0.229, +0.726] | 22.6% / 29.2% / 22.4% / 25.8% |
| ETH 2025 vol_low | 1051 | +0.211 [-0.155, +0.586] | 19.0% / 31.7% / 28.3% / 21.0% |
| ETH 2025 momentum_positive | 1108 | +0.633 [+0.089, +1.147] | 21.0% / 28.7% / 28.1% / 22.2% |
| ETH 2025 momentum_nonpositive | 1076 | -0.073 [-0.560, +0.336] | 20.8% / 31.9% / 22.3% / 25.0% |
| ETH 2026 vol_high | 888 | +0.253 [-0.385, +0.880] | 20.4% / 28.2% / 28.3% / 23.2% |
| ETH 2026 vol_low | 935 | +0.206 [-0.292, +0.702] | 14.3% / 37.6% / 35.0% / 13.0% |
| ETH 2026 momentum_positive | 922 | -0.005 [-0.436, +0.465] | 17.8% / 30.2% / 33.6% / 18.4% |
| ETH 2026 momentum_nonpositive | 901 | +0.428 [-0.222, +0.996] | 16.8% / 36.0% / 29.7% / 17.5% |
| SOL 2025 vol_high | 1027 | +0.581 [-0.128, +1.315] | 19.9% / 29.6% / 25.2% / 25.3% |
| SOL 2025 vol_low | 1115 | +0.108 [-0.415, +0.642] | 21.5% / 37.7% / 26.7% / 14.1% |
| SOL 2025 momentum_positive | 1069 | +0.590 [-0.051, +1.303] | 22.3% / 33.4% / 27.3% / 17.0% |
| SOL 2025 momentum_nonpositive | 1115 | +0.229 [-0.412, +0.921] | 19.4% / 34.3% / 24.9% / 21.4% |
| SOL 2026 vol_high | 899 | +0.203 [-0.916, +1.274] | 19.8% / 35.3% / 27.9% / 17.0% |
| SOL 2026 vol_low | 924 | +0.205 [-0.299, +0.765] | 20.1% / 42.4% / 28.4% / 9.1% |
| SOL 2026 momentum_positive | 916 | -0.297 [-0.953, +0.266] | 20.2% / 38.9% / 29.0% / 11.9% |
| SOL 2026 momentum_nonpositive | 907 | +0.644 [-0.429, +1.760] | 19.7% / 38.9% / 27.2% / 14.1% |

Conditional samples contain 877–1,121 rows per asset/year/context, with at least ten supported calendar bins; none triggers the prespecified <100-row/<10-bin warning. All 2,000 draws have support. The initial 48 dates have no volatility classification, and six lack momentum classification; these are omitted only from the corresponding context, not all-window scoring. All 96 individual expert/context MSE intervals fail to lie wholly below zero. Win frequencies vary by context but do not establish a stable deployable competence rule. A winner count weights a tiny win and a large win equally; forecast loss measures magnitude. Complete conditional pairwise intervals and both four- and five-contestant winner intervals remain in JSON.

## Fixed arithmetic, redundancy and hindsight

| Asset/year | Leave-one-out relative MSE vs equal: omit price / momentum / perp / funding (%) | Hindsight fixed vs zero % | Hindsight per-origin vs zero % |
|---|---|---:|---:|
| BTC 2025 | +0.014 / +0.069 / -0.029 / -0.030 | -0.031 | -3.284 |
| BTC 2026 | +0.079 / +0.026 / +0.000 / -0.071 | +0.128 | -3.880 |
| ETH 2025 | -0.092 / +0.092 / -0.069 / +0.084 | +0.025 | -2.293 |
| ETH 2026 | -0.014 / -0.005 / +0.009 / +0.030 | +0.196 | -2.683 |
| SOL 2025 | -0.064 / +0.124 / -0.111 / +0.123 | +0.243 | -5.149 |
| SOL 2026 | +0.012 / +0.056 / +0.031 / +0.068 | +0.370 | -7.345 |

All 24 leave-one-out means remain worse than zero. Their full intervals, including comparisons with equal, are published; no subset is adopted. In SOL-2026 equal has lower average MSE than every individual expert, demonstrating a real arithmetic diversification benefit on this examined sample while still failing to beat zero. “No aggregation can ever help” would therefore overstate the evidence.

Both hindsight columns are **unattainable diagnostics**, selected using the evaluated outcomes. The per-origin oracle chooses the best of four after seeing each return; its 2.29–7.35% apparent MSE improvement is not prospective routing skill. The fixed oracle chooses the lowest full asset/year loss and is then held fixed inside diagnostic bootstrap draws; its interval does not correct for that selection. These diagnostics justify neither a new live ensemble nor a claim of learnable conditional headroom.

Pooled raw-MSE equal effects are +0.316 [-0.016, +0.624]% in 2025 and +0.224 [-0.228, +0.697]% in 2026. Raw pooling gives high-variance assets more influence and is descriptive, not a risk-balanced portfolio result.

## What this does and does not explain

- **Supported:** weak measured mean-return skill; overlapping Ridge signals; outcome-dominated correlated errors; limited and inconsistent benefit from changing fixed arithmetic.
- **Unresolved:** whether the original context was misspecified, whether other features contain useful information, whether a different target is predictable, and whether a genuinely different expert population helps. This analysis cannot identify those causes.
- **Execution boundary:** the target is four-hour mark-close return with modeled historical availability. It is not executable trade return, liquidation probability or funding cash flow. Zero forecast is not the no-trade P&L control. Existing M7 cost/selection sensitivity remains relevant but cannot explain these forecast errors by itself. No new orders, portfolio simulation or financial efficacy inference was made.

## Bounded future hypotheses; none executed

Prioritize the separate liquidation **risk** feasibility question. Require actual snapshot availability and compatible mark/event labels before testing risk prediction; a delayed archive cannot support an earlier decision time. Package B−1 governs this.

One possible later feature-value study would ask whether verified causal order-flow imbalance improves a predeclared future volatility/tail-risk target over price-only volatility controls. Existing artifacts contain no eligible flow/OI panel that settles this. OI/basis or minute-book value must first pass coverage/timing checks. Freeze one feature family, same target/calendar/model capacity/search budget, proper probabilistic loss (and calibration for risk), a meaningful loss margin, date-cluster variance/power from design-only data and an independently reserved test. Start with cached/free eligible data and CPU models, no API/GPU cost. No date or count is reserved here and the disabled January–March 2027 V2 reservation is not consumed. Do not launch feature mining or a trading study from this suggestion.

F0 may separately consider genuine pre-inference routing with engineered complementary specialists as a compute question. This diagnostic does not supply real-data evidence for that architecture.

## Reproduction, cost and validation

Run from the repository root in the pinned V2 environment, with a **new** output directory:
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/v2/diagnose_experts.py --output .evidence/expert-quality-reproduction
```
Four statistical result files are deterministic; manifest CPU/wall/RSS fields vary. Inputs are checked against their original manifest before loading. No raw forecast rows are duplicated.

Observed run: 2.105 seconds wall, 1.671 seconds CPU, peak process RSS 213,614,592 bytes on macOS; output 481,213 bytes before validation receipt. Zero new data/network/paid requests and $0 incremental external service spend; local compute/storage are not free resources. No claim about unrelated account billing.

Checks: future-label invariance and calendar-gap masking, fixed arithmetic/oracle identities, tie handling, joint-date dependence preservation, hash verification and an independent calculation path for reported all-window point statistics. Full offline test/lint results and frozen-file preservation are recorded in [validation](../../artifacts/v2/expert-quality-001/validation.json). This is same-agent verification, not independent scientific replication.

Input manifest SHA-256: `863c1dae502222b423fd9b23c87bae53a487543c7c7087182f4c26369c900e8c`. Diagnostic protocol: `d2dde8fbb75c1ca06bb650c3a505ba178ae1dc56655c109f1c1a468da8670212`. Executed source: `e70e0a1e4933c5e2283d66613dee2be911f908c9b5b88e67c07396cb015f2ad7`. Per-file output hashes and all ten input hashes are in the manifest.

[BTC diagnostics](../../artifacts/v2/expert-quality-001/BTCUSDT.json) · [ETH diagnostics](../../artifacts/v2/expert-quality-001/ETHUSDT.json) · [SOL diagnostics](../../artifacts/v2/expert-quality-001/SOLUSDT.json) · [pooled diagnostics](../../artifacts/v2/expert-quality-001/pooled.json). Package E stops here; C and B−1 remain separate bounded tasks.
