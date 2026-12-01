# Longer utility runner validation — Stage 16

The frozen [54-trial protocol](M7_LONG_UTILITY_PROTOCOL.md) now has a validated runner. No primary longer-window outcomes were examined before this delivery. Roadmap L46/P75 and the scientific gates remain open.

- **101 offline tests pass**, including independent risk-cap arithmetic, checkpoint corruption detection, exact round-trip restoration and a paired-block interval with a known constant effect. Lint and formatting pass.
- [All 21 original engineering trials](../../artifacts/v2/m7-long-runner-validation-001/week_regression.json) reproduce their complete original record digests. The new monthly funding receipts produce identical week events. Default week behavior is preserved.
- [Nine matched-budget development policies](../../artifacts/v2/m7-long-runner-validation-001/matched_week.json) on January 1–7, 2025 each repeat identically and restore exactly. Every policy has 168 hourly states and 41 complete four-hour return bins. Active proposals satisfy the .005 predicted-risk ceiling; passive long is a natural-exposure reference. These development checks establish engineering behavior, not financial efficacy.
- Complete hourly input and nominal funding grids are required. Missing immutable forecast rows produce common logged abstentions. No label refit or future settlement feature is introduced.
- Public records retain every aggregate/weight, target batch, rejection, fill, equity observation, outcome and optimization diagnostic. Common forecasts are identified by hashes and the original immutable M2 files. Exact packed checkpoints stay local; published references retain file and original-checkpoint hashes. Restoration checks the original complete state before export.
- Annualized metrics require at least 30 days. Four-hour comparisons explicitly omit the final incomplete bin while total return includes all marked equity. Bootstrap intervals are pointwise, and common risk ceilings do not equalize realized risk.

Reproduction (from the implementation branch, using the existing seed cache):

```sh
python tools/v2/check.py
python -m ruff check trading_agents/v2 tests/v2 tools/v2
python -m ruff format --check trading_agents/v2 tests/v2 tools/v2
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/v2/run_long_utility.py /path/to/pilots/free/forward/data/seed artifacts/v2/m7-long-utility-001
```

The output directory must be new. The primary run repeats and restores all 54 trials under an offline network guard, with no orders, credentials or external data spend. Failed/incomplete runs must remain identifiable. This validation was performed by the implementing agent with numerical references; independent human replication remains outstanding.
