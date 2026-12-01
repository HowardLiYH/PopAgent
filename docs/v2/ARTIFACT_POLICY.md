# Forward-only research evidence policy

Applies to new research packages after reference main
`0e3cd3442ccf834b3b59e5d73fdf72df2676f189`. Units are decimal:
**1 MB = 1,000,000 bytes**, file limit 1 MB, full new run limit 5 MB.
[Machine-readable policy](../../configs/v2/artifact_policy.json).

Keep protocols, small configs, summaries, all comparisons, manifests, checksums and
reproduction tools in Git. New generated research evidence must live under
`artifacts/v2/<run_id>/`. Existing files at the reference commit are grandfathered
only while their path, object identity and size remain unchanged. No migration,
deletion or history rewrite is required. Frozen operational pilot exports retain
their existing checkpoint rules; this policy does not change their runner or journals.

CI compares added/modified artifact paths against the actual PR merge base (pushes
use their prior head). For every affected run it counts **all non-grandfathered
files in the resulting tree**, including those added in earlier commits. Splitting
a large run over many small commits cannot bypass the aggregate limit. Renaming a
large old artifact does not inherit its exception. New paths outside the run namespace
fail. Unknown/nonordinary objects fail. Empty/initial push bases use the frozen
reference, not an unreviewed all-files exemption.

Exceptions require an explicit user approval reference and exact reviewed path,
Git blob and size. Whole-run exceptions pin the complete path/blob/size inventory
and total maximum. They are reviewable policy changes, not a credential/security
boundary: CI cannot attest that approval prose is authentic. Do not self-authorize
an exception merely to make a check pass. No exception is configured initially.

## Larger complete evidence

Preserve every trial, loss and critical record. Create a deterministic compressed
archive in ignored `.evidence/`, with a small public manifest containing run ID,
source commit, permission/provenance statement, every member's size/SHA-256, total
size and archive SHA-256. No lossy subsampling to remove adverse outcomes.
`tools/v2/evidence_archive.py` never uploads or executes manifest commands. Its verifier
checks the full compressed hash, all member hashes/lengths, complete membership and
an explicit extraction cap before restoring to a new directory; absolute/traversal,
duplicate, symbolic-link and incomplete archives are rejected.

```sh
python tools/v2/evidence_archive.py create --root . --paths paths.txt \
  --archive .evidence/RUN.tar.gz --manifest artifacts/v2/RUN/archive.json \
  --run-id RUN --source-commit EXACT_SHA --permission 'verified dataset/license scope'
python tools/v2/evidence_archive.py verify --archive .evidence/RUN.tar.gz \
  --manifest artifacts/v2/RUN/archive.json --extract-to .evidence/RUN-restored
```

The path list must include the complete evidence promised by the experiment protocol.
Inspect contents and redistribution terms before publishing any bundle. GitHub Releases
are a possible destination only after separate user approval for large assets. No raw
wallet-level records, credentials, unnecessary identifiers or nonredistributable data.
Local-only files have no independent backup guarantee; preserve originals, record their
location and keep a separately verified backup before any deletion. This package does
not create cloud storage or modify retention. A manifest alone does not make an
unavailable local dataset independently replicable.

## Measured baseline and restore evidence

[Storage receipt](../../artifacts/v2/package-a-20261201/storage.json) separates Git-tracked
reference bytes, working-tree bytes (including local/untracked evidence), the small
worktree `.git` pointer, shared object store and an actual clean local-transport clone
with its own object store. These are apparent regular-file byte sizes, not allocated
blocks, transfer costs or a remote clone speed benchmark. The reference tracks
354,490,455 bytes, including 349,975,478 research-artifact bytes; long utility contributes
212,295,440 bytes. Local data and complete checkpoints are additional storage.

Package A demonstrates full archive/restore and exact reconstruction of the published
memory resource report, without rerunning its efficacy study. The manifest and receipt
are linked from the [review package](REPRODUCIBILITY_PACKAGE.md). The bundle contains
only already-published synthetic records and their audit; it is kept locally, not
uploaded again. Future datasets need their own eligibility/permission and backup decision.
