# M3 synthetic benchmark — frozen protocol v1

Frozen 2026-11-30 before benchmark outcomes. ID `v2-synthetic-controls-001`.
This is mechanism testing, never market evidence. The generator uses shared scalar
returns and the same Forecast/Outcome contracts as replay. No portfolio PnL metric.

Fixed design: 6 experts (two redundant specialists per domain), 512 hourly decisions,
four-hour delayed labels. Seeds 3100–3111 are 12 paired test replicates. Training
indices 0–95 and validation 96–127 are distinct prefixes; scored test 128–511. The
best fixed expert is chosen only from labels matured strictly before test start.
No tuning is planned: eta=0.8, fixed-share alpha=0.02, decay=0.97, rolling window=32,
update loss scale=0.0004 and clipping=1. Contextual gate step=0.05, L2=0.001,
gradient norm cap=4. Equal and zero-return baselines stay included.

Eight families: stationary; abrupt A/B/A; gradual A/B/A; frequent recurrence;
no useful context; ambiguous context; rare/novel regime; missing experts. All include
shared observation noise and correlated/redundant expert noise. Regimes affect
competence; observable context is noisy and never receives the latent regime index.
Stationary and context-destroyed controls prevent a constructed universal hierarchy win.

Comparisons: zero, equal, training-best fixed, Hedge, fixed-share, rolling, discounted
and a flat contextual softmax gate with the same observed context. A hindsight
switching comparator with at most two switches is an unattainable diagnostic, using
dynamic programming on the fixed realized bounded expert-loss stream. It is not a
causal model or a lower bound on convex-mixture loss; mixtures may outperform it.

Primary endpoint: mean untruncated squared return error on the test interval.
Secondary: cumulative clipped/scaled expert loss, recurrent-window MSE, number of
missing/fallback decisions, CPU and recovery. Recovery: first eight-decision moving
MSE no more than 1.25 times the best eligible expert's corresponding moving MSE after
a latent switch; search up to 64 decisions, otherwise right-censor at 64. Oracle and
regime labels appear only in evaluation. All algorithms receive only labels older
than their availability cutoff; labels are scored once regardless of trade decisions.

Uncertainty: paired per-seed MSE differences vs equal, 2,000 bootstrap resamples of
12 independent seed blocks, percentile 95% intervals. Descriptive per-family multiple
comparisons are not a promotion test. Record all eight families/seeds, not selected wins.
G3 requires normalization, causal feedback/future-mutation, missingness, seed repeatability,
finite extreme-loss updates, independently checked switching oracle, and the designed
specialist-competence and no-context controls. No algorithm win is required.

No hyperparameter search, extra trial or promotion threshold will be added after test
inspection. M4 structural hypotheses need their own frozen equations and ablations.
