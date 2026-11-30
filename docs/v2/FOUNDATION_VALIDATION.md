# F02–F06 and F08 foundation validation

Run `foundation-20261130`, 2026-11-30. Isolated branch
`codex/v2-foundation-2026-11-30`, based on audited revision
`3e31f35d2722b3fac4456dbf13b390d904587fc4`. No pilot source/config changes.

* 28 V2 tests pass with runtime network denial, including exact decimals, malformed
  trades, deep immutability, time ordering, duplicate conflict, future mutation,
  mature-once outcomes, label purge, forecast compatibility, no signing/secret reads,
  disabled test mode and artifact tamper/overwrite rejection.
* 21 existing migration/isolation tests pass; no recorded network attempts.
* Ruff 0.14.6 lint and formatting pass. CI runs the same offline V2 suite on 3.11/3.12;
  remote CI execution is not asserted by local validation.
* The earlier unrelated legacy transfer-timing failure remains documented in AUDIT.

[JUnit](../../artifacts/v2/foundation-20261130/tests.xml) ·
[Migration evidence with tested source hashes](../../artifacts/v2/foundation-20261130/migration.json) ·
[Timing/mode ADR](ADR/001-contracts-timing-and-modes.md) ·
[Accounting/artifact ADR](ADR/002-accounting-and-artifacts.md) ·
[Protocol](EXPERIMENT_PROTOCOL.md).

F08 runtime separation is now tested against an actual V2 namespace: no legacy
workflow/backtester/exchange imports, and all order/signing capabilities denied.
F07 remains unmerged with integration decisions documented. G0 still awaits a
reproducible audited fixture/D00. These are software checks, not research results.
