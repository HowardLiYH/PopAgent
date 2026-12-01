# Compact independent-review package

Independent replication remains open. This document supplies a bounded review path;
the existing author/auditor and automated CI are not an independent scientific reviewer.

## Source, dependencies and preservation

Baseline main: `0e3cd3442ccf834b3b59e5d73fdf72df2676f189`.
The Package A commit/PR is recorded in [package progress](WORK_PACKAGE_20261201.md).
Use Python 3.11/3.12 and [pinned V2 dependencies](../../configs/v2/requirements.txt).
The baseline [CI run](https://github.com/HowardLiYH/PopAgent/actions/runs/46565940222)
passed. [Preservation receipt](../../artifacts/v2/package-a-20261201/preservation.json)
records the 964 protected existing files, source-lock/confirmation/master hashes and
initial test findings. Current master: SHA-256
`8da4a5b4c54f46aed2e4c34ddda8925ac511064e755dc649ae985b2f73bed0e2`.

```sh
python -m pip install -r configs/v2/requirements.txt
python tools/v2/check.py
python tools/audit/offline_tests.py migration --output /tmp/popagent-review-migration.json
```

Expected Package A V2 count: 139 passing tests, including 10 artifact/archive tests.
Migration: 24 passing after correcting the dynamic-checkpoint assertion; new negative
checks reject old-journal changes, inconsistent status counts and fabricated CSV rows.
No frozen pilot source or report is revised. For independent pilot checks, use the
existing pilot requirements in a separate environment; run the same audit command
with `free`, `robustness`, `forward`, `hyperliquid` and separate output names.
Expected counts: 9, 6, 13, 16 respectively (44 total), with zero attempted network calls.
The local pre-change receipts are [here](../../artifacts/v2/package-a-20261201/baseline_tests.json).

The legacy suite remains **40 pass / one known failure**:
`TestTransferTiming.test_should_transfer_respects_frequency`. Its iteration-field
mismatch is not a V2 learning failure and has not been disabled or represented as a pass.
Do not load exchange credentials or run collectors for any offline check.

## Representative accounting and learning evidence

| Review question | Files / command | Expected scope/result |
|---|---|---|
| Independent long/short, fee/funding accounting | [ledger golden tests](../../tests/v2/test_ledger_execution.py); `python tools/v2/check.py -k hand_calculation` | Explicit signed cash-flow calculations, not output-only snapshots |
| Single shared collateral and exact funding | [joint golden tests](../../tests/v2/test_joint.py); `python tools/v2/check.py -k joint_hand_accounting` | One collateral balance; no multiplication across assets |
| Frozen hierarchy finding | [M4 trials](../../artifacts/v2/m4-structural-001/synthetic-trials.json), [report](M4_HIERARCHY_ABLATION.md), source/protocol in that run manifest | +24.74% MSE vs FS; no promotion; no need to rerun all 96 cases |
| Memory/archive/transfer evidence | [M5 report and manifests](M5_CONTINUAL_LEARNING_REPORT.md), [complete log audit](../../artifacts/v2/m5-validation-001/log_audit.json) | All 192 cases and adverse comparisons retained; no promotion |
| Memory resource follow-up | [manifest](../../artifacts/v2/m5-memory-resource-002/manifest.json), [analysis](../../artifacts/v2/m5-memory-resource-002/analysis.json), [audit](../../artifacts/v2/m5-memory-resource-audit-002/audit.json) | Exact semantics; two continuation failures; original timings not replaced |
| Joint engineering and longer account evidence | [week manifest](../../artifacts/v2/m7-joint-week-001-r2/manifest.json), [long manifest](../../artifacts/v2/m7-long-utility-001/manifest.json), [independent arithmetic audit](../../artifacts/v2/long-utility-audit-001/audit.json) | 21/54 repeats/restores exact; 433,512 long hourly states reconcile; hierarchy 0/8 |

Manifest hashes identify exact files and source snapshots. Forecast-loss and financial
return targets are separate; no confidence interval is invented for an engineering
assertion. A reviewer can inspect the independent cash-flow function `audit_trial`
against public record/events. The **full** long-study audit additionally verifies
local complete checkpoints (~728 MB), which are not in Git. A clean clone cannot
run that full command without obtaining/regenerating those exact checkpoints.
Original historical model reconstruction also requires the pinned local seed files.
These limits must not be described as independent replication already completed.

## Archive and report reconstruction proof

[Archive manifest](../../artifacts/v2/package-a-20261201/archive.json) lists all 391
members: the complete already-published 384-case memory run plus its audit.
The local `.evidence/package-a-memory-proof.tar.gz` is 55,724,618 bytes, SHA-256
`d33410a9ad282233b00837d7e5a4e5ce935c8685705e67305c560dc3f5ad8ca2`.
It is not uploaded or independently backed up by this task. The public originals
remain in Git, so reviewers can rebuild this synthetic demonstration bundle.

```sh
python tools/v2/evidence_archive.py verify \
  --archive .evidence/package-a-memory-proof.tar.gz \
  --manifest artifacts/v2/package-a-20261201/archive.json \
  --extract-to .evidence/reviewer-restore
python tools/v2/report_memory_resource.py \
  .evidence/reviewer-restore/artifacts/v2/m5-memory-resource-002 \
  .evidence/reviewer-restore/artifacts/v2/m5-memory-resource-audit-002/audit.json \
  .evidence/reviewer-report .evidence/reviewer-report.md
```

Use new output paths. Expected report SHA-256:
`c2bdcf8e789906f406d5286c5eaf1380bcfd5ff07a9a82f63bba72eeefb82539`.
Expected diagnostic file equals the published
[CPU diagnostics](../../artifacts/v2/m5-memory-resource-report-002/cpu_diagnostics.json).
[Restore receipt](../../artifacts/v2/package-a-20261201/restore.json) records exact
reconstruction of all 57,907,384 uncompressed bytes and the report, with no efficacy rerun.

This validates packaging/reconstruction, not novel science or external replication.
Future local-only bundles require explicit data availability and permission statements;
a public manifest alone does not supply inaccessible evidence. See [artifact policy](ARTIFACT_POLICY.md).
