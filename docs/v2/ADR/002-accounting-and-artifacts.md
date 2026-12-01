# ADR 002 — Accounting and reproducibility decisions

Accepted 2026-11-30; accounting implementation follows in M1. Linear perpetuals use
signed base quantity and settlement-currency cash collateral. At each event:

`equity = initial_collateral + external_flows + realized_pnl + unrealized_pnl - fees + funding_pnl`.

Trade principal is not exchanged for a perpetual position. Weighted entry basis changes
on additions; closes realize `closed_quantity * sign(old_quantity) * (fill-entry)`;
reversals close the old side then open the residual at fill price. Funding is
`-signed_quantity * verified_settlement_reference * rate`; positive funding charges
longs and credits shorts. Leverage changes margin reserve, never fixed-quantity PnL.
No invented historical oracle, venue liquidation engine, collateral haircuts, rebates
or cross-currency conversion. Unsupported features must be disclosed.

Manifests pin source commit AND source-content hash (to identify uncommitted tested
files), config hash, dependency versions, seed, data/artifact sizes and SHA-256 hashes,
ordering and availability assumptions. Canonical JSON is sorted, compact UTF-8 with
finite numbers; Decimal text preserves input scale. IDs are stable for identical
canonical content, not economically equivalent differently formatted decimals.
Artifacts are exclusive-create; a run directory is never silently overwritten.
Paths must be normalized and relative. Verify bytes and lengths before replay.
Future journal checkpoints need explicit crash-recovery tests before durable-state claims.

The live experiment reservations remain disabled: executable engineering configs
have separate IDs and do not activate pilot or confirmatory reservations. A small
fixture validates software only. Prior inspected data cannot become an untouched
test set by assigning a new identifier.
