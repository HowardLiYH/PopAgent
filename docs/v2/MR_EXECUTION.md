# MR: working shared-specialist MoE research

The owner's explicit implementation request supersedes F1 deferral and ER's stop
for this new bounded candidate. Build and measure the mechanism before deciding
whether to retain it. MR1–MR3 are the primary track; unavailable options, liquidation
and order-book data are not prerequisites. All prior evidence stays immutable.

- [x] MR0: pin source inputs, controls, optimizer, seeds and resource envelope.
- [ ] MR1: trainable shared predictor, independent heads, learned router, dense and
  genuine top-1 inference, mature feedback, serialization and typed integration.
- [ ] MR2: six known-truth synthetic families, eight fixed seeds; actual results.
- [ ] MR3: frozen exploratory monthly historical comparison, all controls and masks.
- [ ] MR4: bounded quote sample and specific external decisions, subordinate to MoE.
- [ ] MR5: integrated offline demonstration, restored evidence and final decision.

## Frozen question and controls

Predict next-day native trade-price variance using the unchanged XV panel, one-hour
feature lag, modeled five-minute availability and strict label maturity. Primary
scope: the existing 13-contract January–October 2026 development panel, on rows
shared by B0–B5 and all MR-S seeds. This does not require every contract to exist
on every date: average eligible paired asset losses within each date, then dates.
Legacy BTC/ETH/SOL January 2022–March 2026 is a separate descriptive scope.

One shared XV V3 fit is always called. Three independent linear residual heads and
a learned linear softmax router predict a bounded correction to log mean variance.
Heads and router have separate parameters and Adam states. The shared fit is frozen
during correction training. Monthly chronological OOF shared predictions supply
the residual training base; each fold's fit sees only labels mature before that
fold. Historical final shared predictions reuse matching archived V3 forecasts.
No model receives another model's test losses, future labels or in-sample pseudo-OOF.

| ID | Control |
|---|---|
| B0 | Archived XV EWMA, unchanged |
| B1 | Archived XV local HAR, unchanged |
| B2 | Archived XV V3 pooled intercept, unchanged |
| B3 | Archived XV V4 static partial pooling, unchanged |
| B4 | Same shared base + one three-hidden-unit tanh correction using HAR and all context inputs |
| B5 | Same shared base + three separately trained heads with fixed uniform weights |
| MR-S | Same shared base + three heads with learned soft routing |

HAR has three inputs. Context has nine: two log RV ratios, log verified age (capped
at 3,650 days), unknown-age indicator and five fixed class indicators. All numeric
scaling is fit on the same mature OOF training rows. Corrections are bounded to ±3
in log variance; final forecasts remain in [1e-12,10]. B4 has 43 correction parameters,
MR-S 42, and B5 12 (no router). Shared V3 parameters are common and separately counted.
B5 controls additional heads without routing, not equal total parameter count.
Uniform averaging of linear heads has redundant capacity; bounded head nonlinearities
can still differ. B4 is the capacity/context control. No parameter/seed sweep.

Fixed full-batch Adam: 300 iterations, learning rate .02, betas .9/.999, epsilon
1e-8, global gradient norm cap 10, ridge .001/2 times summed squared parameters.
Independent small seeded initial coefficients break symmetry. Retain every iteration's
loss, gradient norm and clipping, initial seed, final parameters/optimizer state,
fit/prediction masks and unavailable rows. No early stopping or best-iterate selection.
Seeds 3701/3702/3703 are equally averaged as variance predictions; individual results
remain visible. All learned models have identical mature rows, fit opportunities,
iterations and seed count. Dense training charges every head; sparse inference
is an additional engineering/synthetic measurement, not a sparse-training claim.

## Synthetic design frozen before runs

48 cases: six families × seeds 7300–7307, two synthetic assets, 512 daily origins.
First 128 origins are warm-up; refit every 64 origins, with labels available two
days later and strictly before fitting. Shared OOF folds also span 64 days. Families:
separable regimes, redundant heads, stationary smooth nonlinearity, rare specialist,
gradual/abrupt recurrence, misleading/missing/remapped context. Regime truth is
evaluator-only; routing uses noisy observable features. The exact generator code
must be committed before runs. Report all cases and oracle as diagnostic only.
Positive-control learning check: at least six of eight separable-regime cases must
improve evaluation QLIKE over the shared base; otherwise stop this exact candidate
before market fitting and report the failure without a search. Negative-control
harm remains a reported result, not a reason to alter the experiment.

## Historical comparison and decision

Primary: date-equal absolute QLIKE MR-S minus B4, jointly resampling dates across
assets with the existing calendar-block implementation: 14 days, 2,000 draws,
seed 20261202. Report 7/28-day sensitivity, B2/B5 contrasts, all seven models,
natural/common availability, per-seed results, age/class/asset slices and launch
support. Include zero targets in absolute QLIKE; normalized nonnegative Q uses
only the identical positive-target rows and a positive comparator mean.

Exploratory continuation requires ≥3% normalized-Q reduction against B4, a negative
upper 14-day interval for the primary absolute contrast, favorable point contrasts
against B2/B5, and no adverse protection slice. Protection slices: every asset/class,
age 60–120 and legacy crypto with ≥30 observed dates and ≥4 observed 14-day blocks;
harm means an absolute-loss interval entirely above zero AND >5% normalized-Q harm
against B4. Insufficient slice support prevents a blanket protection claim. Precision
or protection insufficiency is inconclusive. This is discovery, not confirmation.
No defaults, portfolio efficacy or reserved outcomes are activated by a good table.

## Literature mapped to implemented controls

- [DeepSeekMoE](https://aclanthology.org/2024.acl-long.70/): isolate always-on shared
  learning from routed specialists; test actual calls rather than post-hoc masks.
- [Ye and Borde, 2026](https://arxiv.org/html/2608.12251v1): close prior residual-gate
  architecture; motivates B4 direct context, B5 fixed weights and soft/hard comparison.
  Their five-day equity-volatility target differs from our next-day native variance.
- [Li et al., ICLR 2025](https://arxiv.org/abs/2406.16437): motivates separate expert
  and gate states and delayed feedback; structured linear-task results are not
  market guarantees or a reason to add experts.
- [Corsi HAR](https://doi.org/10.1093/jjfinec/nbp001) and
  [Risk Everywhere](https://doi.org/10.1093/rfs/hhy041): retain local HAR and simple
  pooled intercept controls. The latter authors are Bollerslev, Hood, Huss and Pedersen.
- [MPP](https://www.jmlr.org/papers/v3/bousquet02b.html): a different full-information
  tracking comparator, not proof of trainable MoE. Reserved primary seeds stay closed.
- [Joulani et al.](https://proceedings.mlr.press/v28/joulani13.html): release feedback
  only at maturity; inactive sparse heads have unobserved counterfactual losses.

## Envelope and integration

CPU only; existing NumPy dependencies; $0; 45 minutes per compute phase; 150 MB
total new retained evidence including failed attempts, archives and fresh restores;
6 GB free reserve. Plan ≤80 MB complete model evidence/copies, ≤50 MB quote branch,
20 MB closing/headroom. Stream compact traces, preserve attempts; stop an affected
branch if a cap fails. No model outcomes are used to reduce retained evidence.

Use the existing risk ForecastPacket, capability Registry, portfolio, risk, OMS,
ledger and mature-outcome loop. Enable MR only in an explicit offline fixture;
cash/default price-risk configuration is unchanged. Funding/positioning, microstructure,
liquidation, options and cross-market interfaces are extensible, with separate typed
targets and explicit missing-domain status. No fabricated features or variance-as-direction.
Schedules, prospective logger and live/test transports remain disabled. Collector
settings and Jan–Mar 2027 / MPP 9400–9411 reservations stay untouched.

Push and merge each checked stage after exact-head CI under standing authority;
do not pause between routine stages. Keep canonical 78/126 unchanged unless full
original acceptance passes; track implementation, findings and promotion separately.
