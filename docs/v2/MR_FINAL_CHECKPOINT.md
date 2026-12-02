# MR final checkpoint: working architecture and measured results

MR0–MR5 are complete within the adopted scope. MR1–MR3 delivered functioning CPU
training and actual synthetic/historical experiments, without optional data as a
prerequisite. This is a research prototype, not the final 100-expert deployment.

## Delivered implementation

- Always-on pooled HAR shared expert trained on mature observations; three separate
  bounded residual specialists and learned context-dependent softmax router.
- Dense soft inference and real pre-compute top-1 activation; separate parameters,
  Adam moments, step counts and serializable states. Dense training is charged in full.
- Strict OOF residual fitting and mature-outcome feedback, including abstention,
  missing-context fallback, selected-head accounting and future-learning records.
- Typed interfaces for all six domains; the current fitted heads use price features.
  Different risk/return/funding/execution targets are not averaged together.
- Opt-in integration with existing multi-asset portfolio, independent risk, simulated
  OMS and accounting. Two real simulated fills and two mature outcomes from trained
  forecasts; synthetic direction is fixed solely for the engineering demonstration.

[Engine and tests](MR_ENGINEERING.md) · [Source](../../trading_agents/v2/moe_research/)
· [Architecture diagrams](../../README.md#working-moe-architecture).

## Actual experimental decision

[All 48 synthetic cases](MR_SYNTHETIC_RESULTS.md) and 2,592 completed fits show that
soft routing can learn the separable positive control (8/8 seeds), while redundant,
stationary and recurring cases expose weaknesses. The direct-context baseline is
competitive. Top-1 performs worse than soft routing in all six family averages;
its fewer calls are not a demonstrated end-to-end or sparse-training advantage.

[Historical experiment](MR_MARKET_RESULTS.md): 549 fits, three fixed seeds, monthly
causal OOF training, 13-contract development panel and legacy BTC/ETH/SOL.

| Model | Cross-asset normalized QLIKE | Legacy crypto QLIKE |
|---|---:|---:|
| EWMA | 0.548630 | 0.466204 |
| Local HAR | 0.541227 | 0.393954 |
| Shared pooled HAR | 0.489247 | 0.395364 |
| Static partial pooling | 0.489134 | 0.394695 |
| Direct-context B4 | 0.490684 | 0.388208 |
| Uniform specialists B5 | 0.487147 | 0.390769 |
| Learned soft router MR-S | 0.490408 | 0.389698 |

Lower is better. The primary common sample has 2,445 rows / 304 dates / 13 assets;
legacy has 4,560 rows / 1,520 dates / 3 assets. MR-S's primary 0.0563% improvement
against B4 has absolute-loss difference −0.00027643 and 14-day block interval
[−0.00444858, +0.00381832]. It misses the 3% screen and does not beat B2/B5.
All fixed seeds, natural/common masks, conditional head losses and protection
slices are published. No seed, expert, threshold or window was selected afterwards.

**Decision: inconclusive incremental router value; no promotion and no tuning of
this exact candidate.** Retain the working research architecture and conventional
controls. This does not establish that all MoE or future information specialists
are ineffective. Future domain information must earn its contribution separately.

## Complete restoration and integrated demonstration

The complete local archive contains 3,709 ordinary files / 59,455,390 uncompressed
bytes, including every model, trace, prediction, mask, input and failed attempt,
plus cached XV inputs and source. Its compressed size is **47,460,666 bytes**;
SHA-256 `1bc533428c022e7cb09e2190a230d65a76de5e659765bf6ee1a213bd87a9534b`.
[Every-member manifest](../../artifacts/v2/mr-final-001/archive.json).

All members were hash/length/membership verified and restored in memory; fresh
source/configuration was separately persisted. This avoids an unnecessary third
full evidence copy. It is not a claim that every large member was extracted to disk.
The corrected reproducer is a separate verified source companion; the first archive
and failed restore are preserved. Its only correction parses serialized cashbook
`"0"` as Decimal instead of comparing it with integer zero.

[Final reproduction receipt](../../artifacts/v2/mr-final-001/reproduction_v2.json):
50 datasets, all **3,141 completed fits**, **399,483 dense model-origin predictions**
with maximum absolute difference **0**, and **110,592 sparse model-origin predictions**
plus selected-call counts. All 48 generated synthetic inputs regenerate exactly.
Nine fixed first fits (three models × synthetic/cross/legacy) retrain to identical
parameters and optimizer states; other fits are checkpoint-reproduced, not retrained.
Seven completed states from the failed first synthetic attempt are also verified.
The restored demo reproduces accounting and feedback: one decision, two fills,
two mature outcomes, zero cashbook error and unchanged default registry.
Reproduction wall time: **25.890 seconds**. No live/test transport is invoked.

To reproduce from the existing fresh local restore (use a new output filename):

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
python .evidence/restores/mr-final-002/tools/v2/restore_mr.py reproduce \
  --archive .evidence/archives/mr-final-001.tar.gz \
  --manifest artifacts/v2/mr-final-001/archive.json \
  --output .evidence/mr-reproduction-new.json
```

To rebuild a fresh source tree, `restore_mr.py source` verifies the main manifest
before copying code/config; then verify and overlay only `tools/v2/restore_mr.py`
from the [reproducer companion](../../artifacts/v2/mr-final-001/reproducer_archive.json).
Use `configs/v2/requirements.txt`; no network or new model selection is needed.
Full synthetic/historical training entry points are `run_mr_synthetic.py` and
`run_mr_market.py`; each requires a new run directory and the declared resource
budget. Complete local bundles are not uploaded; manifests alone are not an
independent backup or an independently downloadable complete dataset.

## Validation, resources and boundaries

**337 offline tests** pass. MR checks cover analytic gradients, independent state,
strict maturity/future mutation, extreme/tied/missing routing, genuine selected
calls, feedback, deterministic state restoration, causal portfolio integration,
date-equal scoring, zero-target handling, quote byte bounds and complete-member
verification. Existing tests retain their original acceptance meaning.

Synthetic run: 239.182 wall seconds, 217.546 CPU seconds, 132,202,496 peak RSS bytes.
Historical run: 158.279 wall seconds, 144.592 CPU seconds, 197,738,496 peak RSS bytes.
All modeled trials remain retained, including losing cases and failed harness runs.
The first verification's elapsed time was not captured and is not invented.
[Final resource/file ledger](../../artifacts/v2/mr-final-001/resources.json) includes
archives, both fresh restores, public receipts, source and the closing companion.
No budget deletion. $0; zero market requests for model experiments.

Stages on GitHub: [MR0 #66](https://github.com/HowardLiYH/PopAgent/pull/66),
[MR1 #67](https://github.com/HowardLiYH/PopAgent/pull/67),
[MR2 #68](https://github.com/HowardLiYH/PopAgent/pull/68),
[MR3 #69](https://github.com/HowardLiYH/PopAgent/pull/69),
[MR4 #70](https://github.com/HowardLiYH/PopAgent/pull/70).
Exact-head CI examples: [MR2](https://github.com/HowardLiYH/PopAgent/actions/runs/46808410250),
[MR3](https://github.com/HowardLiYH/PopAgent/actions/runs/46809319788),
[MR4](https://github.com/HowardLiYH/PopAgent/actions/runs/46809724985).
MR5 is merged only after its exact-head push/PR CI succeeds.

## Optional sources and next decisions

[Quote receipt and source decision](MR_SOURCE_SAMPLE.md): the single authorized
attempt failed local certificate verification before HTTP/payload. Zero received
bytes; no retries/bypass. Data schema, historical spreads and execution capacity
are not validated for this object. Repair trust configuration before any separately
authorized retry; this is not a provider-coverage failure.

The owner confirms WRDS/OptionMetrics entitlement and research export/model-sharing
permission. Next useful research action is a separately bounded SPY/QQQ/NVDA sample
export validating dated contract/OI/Greek/availability fields, followed by a frozen
pooled-all-feature control before testing an options router. No login/query occurs
in MR. BTC/ETH options and liquidation/cross-market provenance gaps remain; no
provider message, requester-pays or alternative sample request was made.

[Backup inventory](../../artifacts/v2/mr-final-001/backup.json) gives the exact prior
ER dependency bundles plus MR and their hashes. An independent destination remains
unselected; no new external copy or deletion. Prospective logging, new confirmation,
reserved outcomes and operational activation require a separate explicit decision.

Canonical **78/126** remains unchanged: [all 48 exact remaining dependencies](MR_REMAINING_TASKS.md).
P81/P83/P85 gain implementation/research evidence, not broad domain or promotion
acceptance; P82 calibrated tails remains separate. Preserve old M4/M5/V4/O1/flow/MPP
outcomes and reservations. Stop this package here with schedules and live trading disabled.
