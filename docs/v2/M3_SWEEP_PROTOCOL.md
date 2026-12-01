# M3 parameter sweep supplement v1

Frozen after initial control-run export and before this sweep. The initial eight
family results are already inspected; this is an explicitly separate generator
coverage supplement, not untouched algorithm confirmation. No learner settings change.

Full factorial drift-noise multiplier {0.5,1,2}, recurrence period {32,128} hours,
context noise SD {0.6,2}, 12 paired seeds 4100–4111: 144 cases, each 512 decisions.
Same delay/splits/metrics/baselines/uncertainty as M3 v1. No parameter setting is selected
as a final winner; report every setting. Purpose: satisfy L31 sensitivity coverage and
check that algorithm rankings depend on shift speed/context ambiguity. No promotion.
