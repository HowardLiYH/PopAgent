# Memory profiling and equivalent candidate validation — Stage 18

The supplied review recommended investigating memory's resource failure without changing the original gate. A small development profile and one isolated implementation now exist. Fresh resource/robustness outcomes have not been evaluated. The original M5 result and all pilot defaults are unchanged.

## What the profile shows

[Full cProfile evidence](../../artifacts/v2/m5-memory-profile-001/profile.json) covers original memory, fixed-share and discounted on three seed-6000 streams. Instrumentation changes timings, so this is a function-cost diagnosis rather than a resource acceptance test. In the abrupt/memory example:

| Function | Calls | Self time (ms) | Cumulative time (ms) |
|---|---:|---:|---:|
| `trading_agents/v2/competence.py:observe` | 512 | 18.080 | 60.297 |
| `~:<method 'validate_python' of 'pydantic_core._pydantic_core.SchemaValidator' objects>` | 3584 | 14.678 | 17.345 |
| `main.py:__eq__` | 15360 | 11.649 | 14.682 |
| `encoder.py:iterencode` | 3104 | 9.947 | 10.002 |
| `~:<method 'reduce' of 'numpy.ufunc' objects>` | 11776 | 8.725 | 8.725 |
| `trading_agents/v2/learning.py:update` | 512 | 7.408 | 20.922 |
| `trading_agents/v2/learning.py:normalize` | 1536 | 6.487 | 18.096 |
| `numeric.py:isclose` | 512 | 4.533 | 10.326 |
| `trading_agents/v2/competence.py:validate` | 1024 | 4.026 | 9.951 |
| `fromnumeric.py:_wrapreduction_any_all` | 4608 | 3.687 | 9.495 |
| `trading_agents/v2/learning.py:predict` | 512 | 3.372 | 41.474 |
| `trading_agents/v2/competence.py:estimate` | 512 | 3.354 | 4.961 |

Self time excludes callees; cumulative time includes them. Do not sum cumulative columns. Validation, numerical operations, evidence construction and hashing all contribute. The profile does not fully isolate the scalar bookkeeping and checks within `observe`; evidence hashing alone cannot explain all excess cost. No cost category is removed from the fresh benchmark to make the candidate pass.

## One implementation candidate

`FastMemoryAggregator` lives in a separate module. It removes an unused fixed-share prediction normalization, uses scalar loss-consistency checks for the six observed values, and avoids expensive equality work when immutable instrument objects are identical. Registry, version, timing, maturity, loss consistency and evidence checks remain. Numerical updates and all original classes remain unchanged. No learning hyperparameter changes or new routing rule are introduced.

**123 offline tests pass.** Equivalence tests cover all eight development families, memory enabled/disabled, missing forecasts, activation masks and delayed feedback; invalid evidence must be rejected without modifying memory. [Sixteen additional development cases](../../artifacts/v2/m5-memory-resource-validation-001/checks.json) cover clean, noisy, irrelevant and remapped contexts. Original and fast predictions, weights and final evidence/snapshot hashes agree exactly. This establishes development equivalence, not a guaranteed speedup or general correctness proof.

## Fresh evaluation, frozen before outcomes

[Resource/robustness protocol](M5_MEMORY_RESOURCE_PROTOCOL.md): eight families × 12 fresh seeds × four context conditions = 384 cases, four methods, five full repeats each. Original M5 accuracy thresholds remain; resource confidence bounds and explicit context-robustness requirements are added. Timings include initialization, learning/validation/evidence work, final feedback and trace/evidence hashing; common generation and disk I/O are identified separately.

The runner is validated with a known ratio interval, paired-family checks, protected-context failure, causal transformations and exact repeat/equivalence checks. It runs after the historical replay, using only synthetic inputs and $0 external data/API cost. No candidate tuning follows fresh results. Even success would only justify a separately frozen real-data experiment, not deployment or a retroactive change to M5.
