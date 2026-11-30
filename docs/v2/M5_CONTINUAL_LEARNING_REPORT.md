# M5 continual learning — frozen synthetic results

**No M5 component is promoted.** The three preregistered studies completed for $0
with no network access: 96 routing cases, 48 parameter-adaptation cases and 48
transfer cases. Memory and gated transfer show useful synthetic error reductions,
but they fail other frozen requirements. These results do not establish market
predictability, profitability or prevention of forgetting in a real trading model.

Protocol: [M5 v1](M5_CONTINUAL_PROTOCOL.md), published before primary outcomes;
runner: [Stage 12](https://github.com/HowardLiYH/PopAgent/commit/1efa044a61eefa3ada7c73085d28e070bb01fd46).
Component/test validation: [94 pre-run tests](M5_RUNNER_VALIDATION.md), now 95
with a post-run regression check for JSON-order-independent bootstrap analysis. Gate reviewer:
Codex, Stage 13 / draft PR #7. Settings and primary seeds were not tuned after
evaluation. G5 records a completed synthetic comparison with **no promotion**;
real-market recurrence confirmation remains unavailable.

## Primary comparisons

Entries below are relative MSE differences; negative means lower error. Intervals
are the preregistered 2,000 paired seed-cluster bootstrap intervals. Families remain
together within each seed. They are not a simultaneous familywise confidence claim.

| Component | Required comparison | Relative MSE, 95% interval | Decision under all criteria |
|---|---|---|---|
| Competence memory | Fixed-share, recurrent origins | −2.65% [−2.99%, −2.32%] | Error/stationary criteria pass; CPU fails |
| Competence memory | Discounted, recurrent origins | −26.64% [−28.31%, −24.82%] | CPU 2.52× control |
| Archive | Random / round-robin, recurrent origins | −32.88% / −46.65% | Full-registry comparison fails |
| Archive | Full-registry fixed-share, all-family MSE | +12.98% [+10.85%, +15.38%] | Not supported under required ≤1% degradation bound |
| Memory + archive | Archive, recurrent origins | −18.31% [−20.18%, −16.41%] | Other protected/noninferiority criteria inconclusive |
| Memory + archive | Full-registry fixed-share, all-family MSE | −0.51% [−3.25%, +2.64%] | Upper bound exceeds +1% |
| Parameter checkpoint bank | Rolling refits, post-return-A | +24.10% [+12.04%, +40.14%] | Not supported |
| Parameter checkpoint bank | Replay refits, post-return-A | +2.04% [−5.85%, +11.75%] | No established improvement |
| Gated transfer | No transfer, subsequent recurrence window | −18.35% [−26.22%, −2.90%] | CPU and stationary coverage fail |
| Gated transfer | Unconditional partial pooling, same window | −21.51% [−37.51%, −10.56%] | No promotion |

Memory CPU was 2.013× fixed-share and 2.516× discounted, above the frozen 2×
ceiling. The near-boundary first ratio is a local implementation measurement, not
a universal algorithmic lower bound. Optimizing this code would require a new
versioned resource evaluation; it does not retroactively pass this run.

Archive controls share a three-active/one-shadow ceiling, versus six observations
for full registry when all are available. The synthetic generator precomputes the
expert values: these are observation budgets, not measured production inference
savings. Memory/archive's stationary upper degradation bound versus memory was
+1.44%, also exceeding its +1% rule. All activation masks, transitions, missingness,
feedback counts and costs are retained. Dormant uncomputed experts receive no
observed loss, and shadow forecasts have zero weight in the current prediction.

## Parameter retention and context misspecification

Every adaptive method had 95 refits using 32 distinct mature rows per fit. The bank
has nine-coefficient capacity, including fallback, versus three for rolling/replay.
In ABA with informative context, its post-return error was 3.05e−5 versus 4.68e−5
for rolling. With irrelevant context, bank error rose to 8.57e−5 while rolling stayed
at 4.68e−5. The declared joint endpoint therefore worsened.

The independent A probe makes forgetting visible because parameters actually
change. In ABA, rolling's mean A-probe MSE rose from 5.15e−7 before B to 4.45e−4
after B; bank's rose from 5.20e−7 to 3.50e−5. In the no-context family, the bank's
after-B probe loss was 4.58e−4. Retaining the initial frozen model protects A but
cannot adapt to B; all-family prequential losses are also reported. The probe was
never used to train, route or accept transfer.

## Transfer and negative findings

There were 96 fixed-budget attempts: 79 eligible, 19 accepted and 60 rejected with
exact rollback; 17 lacked the minimum donor/recipient data. All 17 insufficient
cases were stationary. Only seven stationary seeds had eligible evaluation, so
stationary completeness failed. Accepted proposals were selected on 32 subsequent
mature labels plus 28 protected past rows, then evaluated on a separate later
32-origin segment. None of the 19 accepted proposals degraded its recipient in
that later segment; this small synthetic sample does not guarantee safety.

Gated transfer consumed 6.65× the measured no-transfer CPU and 6.71× partial pooling.
Checks and validation are part of that component cost. No transfer is enabled in
the portfolio, and no combination involving transfer is promoted.

## Reproduction, audit and limitations

- [Routing manifest](../../artifacts/v2/m5-routing-001/manifest.json),
  [trials](../../artifacts/v2/m5-routing-001/trials.json),
  [comparisons](../../artifacts/v2/m5-routing-001/comparisons.json).
- [Parameter manifest](../../artifacts/v2/m5-parameters-001/manifest.json),
  [trials](../../artifacts/v2/m5-parameters-001/trials.json).
- [Transfer manifest](../../artifacts/v2/m5-transfer-001/manifest.json),
  [trials](../../artifacts/v2/m5-transfer-001/trials.json).
- [Full compressed-log audit](../../artifacts/v2/m5-validation-001/log_audit.json):
  every case decoded, finite values checked, masks and prediction MSE recomputed;
  every compact memory evidence hash reconstructed; typed parameter forecasts and
  outcomes validated; refit rows and all transfer acceptance/rollback rules checked.
- The first seed in every family was repeated: all non-timing records matched
  exactly (16 case repeats across the three studies).
- [Gate-classification review](../../artifacts/v2/m5-validation-001/gate_review.json):
  the original classifier called archive inconclusive because it omitted clear
  failure of the full-registry bound from that label. It is corrected to not
  supported. All numeric comparisons and all no-promotion decisions are unchanged;
  original outputs are preserved. Canonical JSON sorts dictionary keys; the analysis
  now fixes method iteration order explicitly so reanalysis preserves the original
  bootstrap draws. Every published comparison was reproduced exactly from the saved
  trial records.

The generators are controlled mechanism tests, not learned representations of
market regimes. Twelve seed clusters per family are modest; source missingness,
fixed stream definitions and local CPU limit generalization. BTC/ETH/SOL exploratory
history already examined is not an untouched confirmation set. No defensible
predeclared real recurrence sample is currently available for this M5 claim.
Keep L56 open for that evidence and L57 explicitly deferred. Literature mapping
remains [prior-art-aware](NOVELTY_CHECKPOINT.md), not a claim that these components
are novel. Retain the simpler validated controls for integration.
