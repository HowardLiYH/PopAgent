# Experiment identities and configuration reservations

**F09 / November 30, 2026.** [Registry](../../configs/v2/experiments/run_registry.json) separates the five required experiment purposes plus the two existing Hyperliquid substudies. It is a metadata/configuration reservation, **not an executable strategy config or a completed preregistration**. All entries have execution/network/order permission disabled in this registry. No runner reads it yet; it cannot itself stop or start an existing process.

A configuration's `experiment_id` identifies its scientific/engineering purpose; its `journal_namespace` keeps outcomes separate. A future run must add a unique run ID within that namespace plus code/config/protocol/dataset hashes. Never append a new candidate's outcomes to an older journal. For `reference_only` entries, `artifact_namespace` is a logical registry key, not a new output directory; `source_artifact_root` points to unchanged existing files.

| Identity | Purpose / state | Before execution or reuse |
|---|---|---|
| `v2-engineering-btc-001` | engineering_replay; **RESERVED_NOT_RUNNABLE** | F02–F06 contracts/mode guards; D00/F10 immutable fixture; F12–F18 / G1. |
| `v2-development-experts-001` | exploratory_development; **RESERVED_NOT_RUNNABLE** | Separate exploratory config under F06; Compatible expert targets and manifests; No reuse as confirmatory evidence. |
| `v2-confirmatory-btc-001` | confirmatory_historical; **RESERVED_NOT_RUNNABLE** | Untouched holdout defined before inspection; Frozen comparisons, thresholds and trial budget; Applicable hard gates and registered protocol. |
| `v2-shadow-hyperliquid-001` | prospective_shadow; **RESERVED_NOT_RUNNABLE** | P90 protocol frozen before first prediction; Eligible real arrival-time data; Applicable G0–G8 decisions; Separate journal and start/stopping calendar. |
| `equal-forward-2026-11-30` | existing_frozen_forward; **PAUSED_AWAITING_USER_PERMISSION** | Existing protocol [pilots/free/forward/protocol.json](../../pilots/free/forward/protocol.json), SHA-256 `24e57a10f949461f0338dde5ceefb4e4e6960f95271b1fa2925a1937475a6d1d`; keep original `equal-forward-2026-11-30`. |
| `hyperliquid-feasibility-2026-11-30/diagnostic-v1` | existing_exploratory_diagnostic; **HISTORICAL_DIAGNOSTIC_ONLY** | Existing protocol [pilots/hyperliquid/protocol.json](../../pilots/hyperliquid/protocol.json), SHA-256 `f9afe328a9b827a75c557daf9dfb08465277eaa65ba13743c114381b483b1fdf`; keep original `hyperliquid-feasibility-2026-11-30`. |
| `hyperliquid-feasibility-2026-11-30/full-candidate-v1` | existing_gated_full_candidate; **GATED_NOT_ACTIVATED** | Existing protocol [pilots/hyperliquid/protocol.json](../../pilots/hyperliquid/protocol.json), SHA-256 `f9afe328a9b827a75c557daf9dfb08465277eaa65ba13743c114381b483b1fdf`; keep original `hyperliquid-feasibility-2026-11-30`. |

**Current operational update (Stage 17):** The table above preserves original reservation states. The user subsequently authorized Binance access and resumption; the original hourly automation is configured ACTIVE. The latest published checkpoint is [December 1, 02:03 UTC](../../artifacts/v2/operations-20261201-0203/checkpoint.json), with five missed windows retained and automatic execution after resumption not yet verified. Reference-only reservation metadata does not control runtime permission. Original source locks and calendar are unchanged.

## Rules for the next packages

1. F06/F05 must supply executable schemas, common target/units, clock/availability/maturity policies and manifests. These reservations do not fix a validation threshold or claim an untouched test window exists.
2. Engineering runs can verify arithmetic and timing, but their output cannot be relabeled confirmatory evidence. Exploratory model selection must never consume the confirmatory/shadow evaluation stream.
3. The frozen Binance identity remains `equal-forward-2026-11-30`; its original pause has been superseded by explicit user authorization. Its source protocol hash and original dates are references, not a restart calendar. Explicit user permission is required before any Binance network access or resume; any calendar revision needs a separately documented protocol decision.
4. Existing HL diagnostic and full-candidate aliases point to different subsections of the same unchanged feasibility protocol. The diagnostic keeps 3,000 rows/two forecasts; the full candidate keeps 5,000 usable matched rows/three forecasts and its existing inactive status. They are not a prospective V2 shadow protocol.
5. `v2-shadow-hyperliquid-001` has no start date, trained model, executed forecast, fill or accepted protocol yet. P90 must freeze its own rules before its first evaluated prediction. Orders remain disabled in shadow.
6. Local study/config changes require new version/hash/run identity as appropriate. Preserve past outputs; do not mutate frozen evidence or silently pool study families.

The [migration tests](../../tests/migration/test_m0_boundary.py) validate uniqueness, disabled state and frozen reference hashes/settings. Scientific protocol acceptance and runtime enforcement remain F02–F06/P90 work.
