# Reproduce the completed XP-R offline evidence

Use a repository checkout with the final XP7 implementation, Python 3.11/3.12 and
`configs/v2/requirements.txt`. No API credentials, network fetch or schedule is needed
once the local bundles are available. Commands below are examples for a **fresh**
destination and new run IDs; never overwrite archived runs. Existing output directories
cause a refusal. They do not authorize new acquisition, future evaluation or logging.

The bundles live under `.evidence/` in the original research checkout. They are ignored
local files, not part of a GitHub clone or a remote backup. A different machine needs
these files transferred with their manifests and applicable attribution/permissions.

## Fresh input installation and native portfolio rerun

Run the helper from the original checkout, after creating a separate pinned checkout.
`67040688252fea030d93f0d526a1a6732bafea83` is the exact source checkout used in the
recorded fresh-input replay. The final helper adds all canonical risk inputs too.

```sh
git worktree add --detach /tmp/popagent-xpr-reproduction 67040688252fea030d93f0d526a1a6732bafea83
PYTHONPATH=. python tools/v2/restore_xpr_inputs.py \
  --bundle .evidence/xpr-replay-complete-001.tar.gz \
  --manifest artifacts/v2/xpr-replay-001-r2/archive.json \
  --checkout /tmp/popagent-xpr-reproduction \
  --staging /tmp/popagent-xpr-input-staging
cd /tmp/popagent-xpr-reproduction
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/run_xpr_replay.py \
  --output .evidence/xpr-reproduction-new \
  --artifact artifacts/v2/xpr-reproduction-new
```

The helper validates the complete bundle and its nested XV bundle in **separate new
directories**, then checks pinned code/config hashes. It installs only hash-verified
native/funding/archived-model inputs into the checkout. Identical existing inputs are
accepted; conflicting files are never overwritten. This replaces the earlier shorthand
suggesting two exclusive archive extractions could use the same directory.

The replay runner executes all 39 frozen combinations. Expect matching results and
ledger chains; elapsed time and source-checkout metadata can differ. The accepted run
took about three minutes locally. Reproduction from fresh raw inputs was independently
exercised for the complete cross/P2/R2/base case, and all 39 saved command streams were
re-executed; these are distinct checks. Model fits are reused, not retrained.

With the complete input installation, the fixed risk comparison can also be rerun:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/run_xpr_risk.py \
  --output .evidence/xpr-risk-reproduction-new \
  --artifact artifacts/v2/xpr-risk-reproduction-new
```

## Saved command replay and other complete bundles

To re-execute all accepted account commands without recomputing forecasts, use the
already verified complete-bundle staging directory from above:

```sh
PYTHONPATH=. python tools/v2/restore_xpr_replay.py \
  /tmp/popagent-xpr-input-staging/.evidence/xpr-replay-001-r2 \
  --receipt /tmp/popagent-xpr-commands-new.json
```

This checks orders, risk admissions, exact quantities, fees, effective funding,
cashbook reconciliation and state hashes. The superseded `xpr-replay-001` requires its
old implementation; current guards intentionally reproduce only accepted r2.

| Local archive | Published manifest directory | Contents |
|---|---|---|
| `.evidence/xpr-risk-bundle-001.tar.gz` | `artifacts/v2/xpr-risk-001-r2/archive.json` | Full risk rows/forecasts/exclusions, accepted and superseded |
| `.evidence/xpr-engineering-001.tar.gz` | `artifacts/v2/xpr-engineering-001/archive.json` | All synthetic cases and reference states |
| `.evidence/xpr-funding-001.tar.gz` | `artifacts/v2/xpr-funding-001-r2/archive.json` | Funding batch, coverage and event audit; reused dependencies also in complete replay bundle |
| `.evidence/xpr-replay-complete-001.tar.gz` | `artifacts/v2/xpr-replay-001-r2/archive.json` | Complete replay dependencies, source/config and both historical runs |
| `.evidence/xpr-weekend-001.tar.gz` | `artifacts/v2/xpr-weekend-001/archive.json` | Both weekend executions, full rows/exclusions and all statistics |
| `.evidence/xpr-logger-001.tar.gz` | `artifacts/v2/xpr-logger-001-r2/archive.json` | Synthetic journal, exact repeat and source fixtures |
| `.evidence/xpr-planning-001.tar.gz` | `artifacts/v2/xpr-planning-001-r2/archive.json` | Development loss input, code, tests and both planning outputs |
| `.evidence/xpr-final-001.tar.gz` | `artifacts/v2/xpr-final-001/archive.json` | Final reports/tests and fresh-source reproduction rows; depends on the input bundles above |

Each can be checked/extracted independently, with a **different new directory**:

```sh
python tools/v2/evidence_archive.py verify \
  --archive .evidence/xpr-weekend-001.tar.gz \
  --manifest artifacts/v2/xpr-weekend-001/archive.json \
  --extract-to /tmp/popagent-xpr-weekend-restore
```

Planning uses the archived `.evidence/xv-model-001/losses_cross.parquet` and exact
script/instrument metadata in its bundle. Run in a fresh scratch checkout containing
that verified input but no existing `artifacts/v2/xpr-planning-001-r2/` directory;
the script intentionally creates its output exclusively. Do not delete the original
result to rerun it. No reserved data is involved.

For software acceptance, run `python tools/v2/check.py`. For logger demonstration,
only `tools/v2/xpr_forward_log.py --synthetic-demo --output NEW_DIRECTORY` is within
this completed scope. Actual receipt-time logging remains disabled and requires a
separate decision; do not install any automation or use reserved outcomes.
