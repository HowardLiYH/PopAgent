<p align="center">
  <img src="assets/financial-risk-control/mark.svg" width="64" alt="Financial Risk and Control logo">
</p>

<h1 align="center">Financial Risk and Control</h1>

<p align="center">
  <strong>From Modular Risk Forecasts to Constrained Portfolio Decisions</strong><br>
  An empirical study of mixture-of-experts in perpetual futures markets
</p>

<p align="center">
  <a href="#watch-the-58-second-overview"><strong>Watch the video</strong></a> &nbsp;·&nbsp;
  <a href="docs/v2/paper_completion/paper.pdf"><strong>Paper</strong></a> &nbsp;·&nbsp;
  <a href="docs/v2/paper_completion/supplement.pdf"><strong>Supplement</strong></a> &nbsp;·&nbsp;
  <a href="docs/v2/paper_completion/INTERVIEW_RESEARCH_BRIEF.md"><strong>Research brief</strong></a> &nbsp;·&nbsp;
  <a href="docs/v2/paper_completion/BUILD_AND_REPRODUCE.md"><strong>Reproduction guide</strong></a>
</p>

<p align="center">
  <a href="#what-we-found">Findings</a> · <a href="#the-architecture">Architecture</a> ·
  <a href="#inspect-the-saved-results">Inspect results</a> · <a href="#read-the-research">Reading guide</a> ·
  <a href="#implementation-status">Implementation status</a>
</p>

> **Research complete · Technical report / author-review draft.** The implementation and frozen empirical comparison are complete. Learned routing has not demonstrated incremental financial value over strong conventional controls. **Financial Risk and Control** is the current repository identity; **PopAgent** names the preserved historical system.

## Watch the 58-second overview

**From risk forecasts to portfolio decisions—in under a minute.** Animated diagrams introduce the shared predictor, residual experts and router, then distinguish the fixed-basket diagnostic from the simulated account replay. Narration and burned-in English captions are included.

[Watch the captioned animation](assets/financial-risk-control/video/financial-risk-control-animation-captioned.mp4)

[Read the paper](docs/v2/paper_completion/paper.pdf) · [Transcript](assets/financial-risk-control/video/animation-transcript.md) · [Download MP4](assets/financial-risk-control/video/financial-risk-control-animation-captioned.mp4) · [Video sources and evidence](docs/animated-overview/README.md)

<sub>Presented for Yuhao Li · Synthetic narration · Results from the completed study; no new experiments.</sub>

## The question

**When do better risk forecasts lead to better portfolio decisions?**

Sharing information across assets, learning specialist forecasts and making useful decisions are separate questions. We study their connection through realized-variance prediction, portfolio covariance, constrained risk sizing and simulated execution in perpetual futures markets.

The contribution is a working, reproducible empirical study: trainable shared and specialist models, strong conventional comparisons, and an explicit path from forecasts to account outcomes. The evidence includes negative and inconclusive findings.

## The architecture

![Forecast-to-decision architecture: fixed archived predictors feed a common causal covariance estimator, then a fixed-basket diagnostic and a separate operational account replay.](docs/v2/paper_completion/figures/architecture.png)

The CPU model has an **always-on shared HAR predictor**, three independently trainable residual experts and a **learned context-dependent router**. Each expert retains its own parameters and optimizer state. Dense soft routing and genuine top-1 inference are implemented; mature-outcome feedback is available for future learning policies. Periodic retraining does not establish continual retention.

```mermaid
flowchart LR
  X[Available price features] --> S[Always-on shared HAR]
  X --> E[Three independent residual experts]
  C[Observable context] --> G[Learned router]
  G --> R[Dense mixture or top-1 activation]
  E --> R
  S --> V[Positive variance forecast]
  R --> V
  V --> P[Portfolio covariance and risk sizing]
  P --> A[Independent admission and simulated execution]
```

The final experiment restores six fixed forecast families: EWMA, local HAR, pooled HAR, direct context, uniform experts and learned soft routing. Direct context is the primary near-capacity control: **43 versus 42 correction parameters**. Price, funding, microstructure, liquidation, options and cross-market interfaces are extensible; the final model comparison uses price features.

[Model implementation](trading_agents/v2/moe_research/model.py) · [Lifecycle and feedback](trading_agents/v2/moe_research/lifecycle.py) · [Architecture experiments](docs/v2/MR_FINAL_CHECKPOINT.md)

## Forecast accuracy and decision quality are different

The controlled diagnostic fixes an equal BTC/ETH/SOL basket and changes only its risk scale. The operational replay uses the existing inverse-volatility allocator, which also changes relative asset holdings. These are separate evaluations.

For predicted basket variance $h$, daily risk target $\tau=0.10/\sqrt{365}$ and gross cap $0.75$, the diagnostic uses

$$
s(h)=\min\left(0.75,\frac{\tau}{\sqrt{h}}\right).
$$

It scores realized risk-target deviation against a bounded hindsight reference. That reference is available only to evaluation. This is a risk-sizing diagnostic; it does not predict positive returns or implement dynamic optimal control.

```mermaid
flowchart LR
  F[Same six frozen forecast tapes] --> C[Same causal correlation]
  C --> D[Fixed equal basket and bounded scale]
  D --> L[364 paired dates: risk-target loss]
  C --> P[Existing inverse-volatility policy]
  P --> R[Dated rules and independent risk checks]
  R --> A[365-day account: later fills, marks and funding]
```

[Mathematical derivation and limits](docs/v2/paper_completion/paper.pdf) · [Frozen protocol](docs/v2/paper_completion/PROTOCOL.md) · [Diagnostic implementation](trading_agents/v2/paper_control/diagnostic.py)

## What we found

### Better marginal forecasts did not give the best basket decisions

On the matched 2025 sample, learned soft routing has the lowest marginal forecast point loss, while **pooled HAR has the lowest basket forecast and risk-target losses**. These are descriptive rankings, not separately established superiority claims.

![Matched marginal and basket QLIKE losses for six fixed models on 364 joint dates and 1,092 asset-date observations in 2025; lower is better.](docs/v2/paper_completion/figures/forecast_losses.png)

### The router's incremental decision value remains inconclusive

Across **364 paired BTC/ETH/SOL dates**, learned routing minus direct context has mean excess risk-target loss **−0.000668**, with a paired 95% interval **[−0.003251, +0.001852]**. The interval spans zero; it does not establish superiority or equivalence. Seven- and 28-day block sensitivities reach the same inconclusive interpretation.

![Paired risk-target loss uncertainty and allocation-scale differences for learned routing versus direct context.](docs/v2/paper_completion/figures/control_diagnostic.png)

No model forecast-scale cap binds in this sample. Caps can make different forecasts produce identical actions in the mathematical fixtures, but that mechanism does not explain the observed result here.

### All twelve risky account paths lost money

The continuous 2025 replay starts with **10,000 USDT**. At base costs, learned routing ends at **9,803.37**, direct context at **9,820.33**, and pooled HAR at **9,884.34 USDT**. Cash stays at 10,000. All six models lose money under both declared cost settings.

![Actual annualized daily account volatility, exposure and costs for the six fixed models under both cost settings.](docs/v2/paper_completion/figures/execution_risk_cost.png)

Native marks, later trade fills and ordinary funding references are accounted for separately. Unknown historical depth, incomplete dated rules, assumed hourly-open liquidity and missing intrahour liquidation modeling limit execution fidelity. These inspected historical outcomes do not establish alpha or deployment readiness.

[All models, costs and uncertainty](docs/v2/paper_completion/PC_CONTROL_RESULTS.md) · [Machine-readable comparison](artifacts/v2/pc-control-001/operational.json) · [Figure sources and hashes](docs/v2/paper_completion/figures/sources.json)

### Earlier studies remain part of the evidence

| Study | Supported finding | Evidence |
|---|---|---|
| Cross-asset sharing | Pooled HAR improved exploratory forecast loss on a small young-contract sample; added specialist slopes were inconclusive. | [XV results](docs/v2/XV_VOLATILITY_RESULTS.md) |
| Trainable MoE | 48 synthetic cases demonstrate useful separable-regime learning, top-1 accuracy loss and recurrence harm. | [Synthetic results](docs/v2/MR_SYNTHETIC_RESULTS.md) |
| Historical routing | 549 historical fits did not establish the router's increment over direct context; pooled and uniform controls remained strong. | [Historical results](docs/v2/MR_MARKET_RESULTS.md) |
| Final forecast-to-control study | The decision-loss increment is inconclusive; all 12 risky account paths lose money. | [Final results](docs/v2/paper_completion/PC_CONTROL_RESULTS.md) |

These studies have different samples and targets. Reused development outcomes and a small number of market regimes do not provide independent confirmation.

## Inspect the saved results

The [diagnostic summary](artifacts/v2/pc-control-001/diagnostic_summary.json), [all account cases](artifacts/v2/pc-control-001/operational.json) and [daily results](artifacts/v2/pc-control-001/) are public. From a clone, this standard-library command reads the saved comparison without downloading market data or fitting models:

```sh
python3 - <<'PYCODE'
import json
from pathlib import Path

folder = Path("artifacts/v2/pc-control-001")
summary = json.loads((folder / "diagnostic_summary.json").read_text())
cases = json.loads((folder / "operational.json").read_text())
primary = summary["primary"]
print("Paired dates:", primary["dates"])
print("MR-S minus B4:", primary["difference"])
print("95% interval:", primary["intervals"]["14"]["interval"])
print("Final equity (USDT):")
for row in cases:
    print(row["model"], "cost multiplier", row["cost_multiplier"], row["final_equity"])
PYCODE
```

This inspects saved outputs; it is not an independent experimental replication. Public tables also support rebuilding the figures and paper. Complete inputs, learned weights and detailed journals stay in the permitted local archive.

The completed source restoration reproduced **all 13 compressed journals byte-for-byte** without fitting. All **174,060 account states** reconcile independently. The offline suite contains **348 passing tests**. See the [reproduction guide](docs/v2/paper_completion/BUILD_AND_REPRODUCE.md) for dependencies, commands and the distinction between public inspection and full local replay.

## Read the research

| Start with | What it contains |
|---|---|
| [Paper](docs/v2/paper_completion/paper.pdf) | 13-page author-review technical report: question, mathematics, comparisons and limitations |
| [Supplement](docs/v2/paper_completion/supplement.pdf) | Earlier negative findings, timing, execution and reproduction details |
| [Research brief](docs/v2/paper_completion/INTERVIEW_RESEARCH_BRIEF.md) | Problem, method, evidence and limits |
| [Editable manuscript and build guide](docs/v2/paper_completion/BUILD_AND_REPRODUCE.md) | LaTeX sources, figures, local toolchain and archive requirements |
| [Claim-to-evidence matrix](docs/v2/paper_completion/CLAIM_EVIDENCE.md) | Established mechanisms, actual adaptations and unsupported claims |
| [Related work and reading depth](docs/v2/paper_completion/PRIOR_ART_MATRIX.md) | 28 primary references with access and interpretation limits |
| [Slides and technical Q&A](docs/v2/paper_completion/INTERVIEW_SLIDES_AND_QA.md) | Four-slide outline, speaker notes and ten technical answers |
| [Final research checkpoint](docs/v2/paper_completion/PAPER_COMPLETION_CHECKPOINT.md) | Scope, source identities, resource accounting and stopping decision |

Shared and routed experts, HAR forecasting and volatility targeting build on established work. The report claims a reproducible financial assessment rather than algorithmic priority. [Literature review](docs/v2/paper_completion/LITERATURE_REVIEW.md) · [Verified bibliography](docs/v2/paper_completion/references.bib)

## Implementation status

**The bounded research package is complete for author review.** The broader engineering register remains **78/126**, with **48** external, optional or scientific requirements open.

- [x] Working CPU shared-expert, specialist and learned-router architecture.
- [x] Controlled synthetic and historical baseline comparisons.
- [x] PC0–PC1: literature review, frozen protocol and common-source verification.
- [x] PC2: fixed-model diagnostic, all account cases and source reproduction.
- [x] PC3–PC4: paper, supplement, figures, interview materials and final audit.
- [ ] Remaining canonical engineering, data and scientific gates: see the complete register.

[Full implementation checklist](docs/v2/PROGRESS.md) · [All 48 remaining dependencies](docs/v2/MR_REMAINING_TASKS.md) · [Machine-readable task register](docs/v2/task_crosswalk.json)

The focused options study remains blocked before acquisition; the focused funding-information study was not started. Historical next-step notes do not restart either study. **Schedules, loggers and live/test trading remain disabled.** No new experiment follows automatically from this presentation update.

## Repository map

```text
trading_agents/v2/moe_research/     Trainable shared experts, specialists and router
trading_agents/v2/paper_control/    Frozen forecast-to-control experiment
trading_agents/v2/cross_asset/xpr/  Multi-asset covariance and portfolio allocation
trading_agents/v2/rule_execution/   Rule-aware simulated execution and accounting
docs/v2/paper_completion/           Paper, supplement, figures and final evidence guide
artifacts/v2/                      Public derived results and provenance receipts
tests/v2/ · tools/v2/              Offline verification and research utilities
configs/v2/                       Frozen settings, protocols and resource limits
```

<details>
<summary><strong>Historical PopAgent and preserved evidence</strong></summary>

PopAgent began as a broader multi-agent trading system. Its historical code, hypotheses, plans and milestone records remain available under their original names. The current research contribution is the bounded forecast-to-decision study above.

The completed scientific snapshot is [`cd7c622`](https://github.com/HowardLiYH/financial-risk-control/tree/cd7c622f9bda166b4e2541a0a272856b13a28d57). The [previous README](https://github.com/HowardLiYH/financial-risk-control/blob/cd7c622f9bda166b4e2541a0a272856b13a28d57/README.md) preserves the full milestone history and earlier diagrams. Historical whole-tree checks should run in their pinned checkout. No models, experimental outputs, paper PDFs or source locks were changed for the rename.

[Master roadmap](docs/v2/MASTER_ROADMAP.md) · [Evidence register](docs/v2/EVIDENCE.md) · [Gate decisions](docs/v2/GATES.md) · [Presentation provenance](docs/v2/REPOSITORY_PRESENTATION.md)

</details>

## Related research and citation

[Learning Allocation](https://github.com/HowardLiYH/learning-allocation) studies modular learning, resource allocation and retention. Financial Risk and Control studies empirical financial risk decisions. Their domains, experiments and claims remain distinct.

When referring to this work, identify the report title, version and scientific snapshot used. It is a technical-report draft with authorship and affiliations pending owner review; no peer review, venue acceptance or DOI is claimed. Data-source permissions remain separate from repository visibility. The small identity mark is an original schematic; the result figures retain their source receipts.
