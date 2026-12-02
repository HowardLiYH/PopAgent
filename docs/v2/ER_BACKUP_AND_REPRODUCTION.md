# ER archive dependencies and independent backup decision

The [dependency manifest](../../artifacts/v2/er3-backup-001/dependencies.json) verifies
15 existing archives totaling 492,432,111 bytes: RA1, RA2, RA4, EF3, the XV model and
analysis bundles, XP engineering/funding/risk/planning/replay/weekend/logger/final
bundles, and the C6 offline release. Exact local paths, sizes, archive hashes and
public manifest hashes are recorded. A GitHub clone does not contain these ignored
complete bundles. Do not delete them to make room for subsequent experiments.

The new ER archive and its small reproducer companion are additional dependencies;
keep their public manifests with them. The existing EF3 bundle contains the raw
mark/trade inputs and original weight lineage needed to audit the normalization
used by ER. ER copies the small pinned normalized inputs into its own archive and
replays from them; it does not claim a new independent re-download of raw sources.
The original EF source reconstruction remains separately reproducible from EF3.

The main ER archive uses content-addressed compressed sections. Each of the 26
cases retains its own identity, section references, full canonical checksum and
original compressed checksum, including duplicate controls and negative results.
Complete action/state/decision/fill/funding/attempt/adapter/daily/statistics fields
can be decoded losslessly. Reconstruction verifies every section and full case.
The archive contains source code, frozen settings and the normalized market/weight
inputs. Large raw market files and complete journals remain local.

The first archived reproducer compared Python Decimal objects with decoded JSON
strings in addition to hashing their canonical bytes. The additive v2 reproducer
corrects that representation-only comparison; it does not alter any journal,
accounting, source, model or execution setting. Preserve the original archive and
the companion containing the corrected tool, its regression test and this explanation.

Reproduction procedure (after checking current resource capacity):

1. Verify the main archive against its public manifest with
   `tools/v2/evidence_archive.py verify`, extracting to a new exclusive directory.
   Retain compressed sections; do not expand every case into a disk copy.
2. Verify/extract the small companion separately. Run its `reproduce_er_v2.py` from
   the main restored root with `PYTHONPATH=.` and single-thread BLAS, passing the
   main archive/manifest, original resource-accounting root and a new receipt path.
3. The tool hashes restored objects and inputs, regenerates every B/C case using
   the frozen source loop, performs independent cashbook and restart checks, and
   compares full canonical and original compressed checksums in RAM. It writes
   only its closing receipt; no additional full case copies are needed.
4. Preserve all manifests, receipts and companion revisions together. Hash success
   proves local integrity and repeatability, not historical execution certification.

## Owner action still needed for S02

Choose an independent storage destination and authorize a copy of these exact
bundles plus ER and their manifests, subject to source permissions. An existing
external drive or approved institutional storage may avoid new expenditure, but
its availability, access restrictions and retention are not assumed. Before any
copy, check capacity and specify the destination; afterward verify each archive
hash at the destination and perform a restore there. Keep credentials and raw
licensed data out of the public repository. No external copy, purchase or new
retention policy was enacted in ER. S02 therefore remains partial.
