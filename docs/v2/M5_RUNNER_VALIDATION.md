# M5 runner validation — Stage 12, before primary outcomes

All **94 offline tests** pass, including seven added study tests on development
seeds 31–35. Primary seeds 6100–6111 and 7100–7111 have not been evaluated.
The frozen protocol and runners are published before that evaluation.

- Routing: fixed-share, rolling, discounted, contextual and explicit memory;
  fixed, training-pruned, random, round-robin, archive and memory/archive pools.
  Four-hour feedback, zero-weight shadow forecasts, observed-feedback counts,
  three-active/one-shadow ceiling and exact deterministic replay are checked.
- Parameters: a 96-row common initial fit, 95 common refit opportunities using
  exactly 32 distinct eligible rows, protected-buffer exclusion and delayed labels.
  Augmented least squares independently checks Ridge. Perturbing future labels or
  the evaluation-only A probe cannot change earlier forecasts or fitting. The
  checkpoint bank has capacity for nine coefficients versus three for controls.
- Transfer: compatible coefficients only; two fixed attempts; complete 32-label
  future selection windows; 28 protected past rows; strict maturity; immutable
  recipient checkpoint and exact rollback. Malformed/mismatched/incomplete
  evidence is rejected. Changing subsequent evaluation outcomes cannot alter the
  preceding acceptance decision. Protected scoring is retrospective evaluation
  of a frozen proposal, not a backdated forecast.

Run `tools/v2/run_continual.py {routing,parameters,transfer} NEW_OUTPUT_DIRECTORY`
with the pinned V2 environment. Each study is network-denied, preserves all trial
metrics and compact forecast/outcome/activation records, hashes its sources and
protocol, and repeats the first seed in every family excluding CPU timings.
Routing forecast contracts can be regenerated from the six-column stream, fixed
registry and canonical clock; compact arrays retain all computed observations.
The archive stores frozen generator identities, not newly learned coefficients.
No production inference-latency or market-profit claim is made.

The checklist keeps L51/L52 open until their required baseline comparisons run;
Stage 11's completed checkboxes covered implementation only and were too broad
for the full canonical tasks. L53/L54 are implemented but likewise await complete
predeclared results. This correction does not change a scientific gate decision.

Cost: $0. No new services, network calls, credentials or pilot changes.
