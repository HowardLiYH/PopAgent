# M3 synthetic controls report

Run `v2-synthetic-controls-001`: 96 paired cases (8 families × 12 seeds), plus `v2-synthetic-sweep-001`: 144 factorial sensitivity cases. **G3 engineering/control gate passes; no market or hierarchical-mechanism promotion.**

[Frozen main protocol](M3_SYNTHETIC_PROTOCOL.md) · [Sweep supplement](M3_SWEEP_PROTOCOL.md) · [All trials](../../artifacts/v2/m3-synthetic-001-r2/trials.json) · [Paired intervals](../../artifacts/v2/m3-synthetic-001-r2/comparisons.json) · [Sweep trials](../../artifacts/v2/m3-sweep-001/trials.json) · [Full representative trace](../../artifacts/v2/m3-synthetic-001-r2/abrupt-seed-3100-trace.json) · [53-test JUnit](../../artifacts/v2/m3-synthetic-001-r2/tests.xml).

| Family | Lowest mean MSE | MSE | Equal MSE |
|---|---|---:|---:|
| stationary | fixed_share | 0.00002225 | 0.00008556 |
| abrupt | fixed_share | 0.00003559 | 0.00008485 |
| gradual | fixed_share | 0.00003885 | 0.00008654 |
| frequent | contextual | 0.00004785 | 0.00008613 |
| no_context | fixed_share | 0.00003761 | 0.00008624 |
| ambiguous | fixed_share | 0.00003559 | 0.00008485 |
| rare_novel | contextual | 0.00004318 | 0.00008552 |
| missing | fixed_share | 0.00005997 | 0.00010136 |

These rankings describe the predeclared simulated tasks; they do not select a universally preferred gate. Frequent recurrence makes fixed-share worse than equal in this setup, while contextual routing benefits from useful noisy context. The no-context family still permits noncontextual online adaptation and therefore does not require every adaptive method to equal the equal-weight baseline. Its random draw order also differs from the abrupt family; between-family differences are not a pure context ablation. Algorithms within every case share exactly the same stream.

The generator has stationary, abrupt/gradual, rare/novel, redundant, missing and noisy/irrelevant-context controls. The supplement varies drift magnitude, recurrence frequency and context ambiguity with separately frozen seeds. Latent regime is evaluator-only. An independent brute-force reference verifies the two-switch dynamic-programming oracle; it is an unattainable single-expert comparator, not a lower bound on convex combinations. Recovery failures are censored and retained in every trial.

Validation: 53 V2 tests, normalized masks, missing-all fallback, no future-label update, mature-once feedback, deterministic seeds, future mutation, finite extreme-loss updates, and an independent fixed-share calculation. Four train-only expert implementations and optional-failure/late-output masking are also prepared for M2; that market stage has not yet run.

The first 96-case execution failed at export because a recovery delay was a NumPy integer. A serialization-only correction was made, tested, and the identical frozen configurations rerun as r2. No hyperparameters were selected using that failed export. The separate sweep was declared after inspecting the first control results and is labeled a coverage supplement, not confirmation. All reported intervals are descriptive seed-block bootstrap intervals; no multiple-comparison promotion test is claimed. Full streams can be regenerated from seeds/config/source hashes; a representative full weight/prediction trace is published. External spend $0.
