# Build and reproduce

Use Python3.11 with the repository's pinned V2 requirements and an existing local TeX installation (`latexmk`, `pdflatex`, BibTeX). No online LaTeX service, market API or account query is needed. From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/check.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. MPLCONFIGDIR=.evidence/pc-plot-cache python tools/v2/plot_pc_results.py
PYTHONDONTWRITEBYTECODE=1 python tools/v2/build_pc_paper.py
```

The build writes `docs/v2/paper_completion/paper.pdf` and `supplement.pdf`; editable `.tex`, verified `references.bib`, generated figures and tables are alongside them. Public tables suffice for figures and the manuscript. `figures/sources.json` records input/output hashes. PDF byte identity across different TeX/font versions is not claimed. The archived plotting utility predates a small final schematic-margin correction; final figures use the current plotting source and receipt, with unchanged numerical inputs.

Complete numerical replay additionally needs the **permitted local** `.evidence/pc-source-001.tar.gz`, SHA256 `c3d5ef115929b5237c4ce807c4d4d1a59f3c149d129f84e64f09c9eb574680f4`. It is not included in GitHub and must not be uploaded automatically. Its public [manifest](../../../artifacts/v2/pc-final-001/archive.json) lists312members. The complete original archive, extraction and all results already remain local. On a fresh clone/workspace containing that archive, with no existing `.evidence/pc-restored-001/`:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python tools/v2/archive_pc.py --restore
```

The tool refuses to overwrite attempts, verifies every member before extraction, and runs the extracted source with network/process denial during numerical work. The restored runner regenerates accepted forecasts, the exact diagnostic CSV and all13compressed journals. It does not refit. The published [restore log](../../../artifacts/v2/pc-final-001/restore.log) reports every cell and the [receipt](../../../artifacts/v2/pc-final-001/restore.json) records success in166.16seconds. The original analysis source was frozen at`a8abe059fba0e455e20b1122f32e34f8bdc223ba`; the archive source snapshot is`9107617e68f3e31f6272d33755f11605f1cf265d`.

`--run` is the original one-time study entry point and refuses existing output directories. Do not delete accepted evidence or rerun/tune the research merely to obtain a favorable result. B0 restores an archived causal EWMA state; HAR and MR restore parameter/scaler/optimizer states. Original checkpoint predictions agree within1.04e-17, and the final source-driven replay is byte-identical under the recorded environment. Local recovery is neither an external replication nor a separately verified backup.

For PDF QA, use `pdftoppm -scale-to 1100 -png` on each final PDF, inspect every page, and check the build logs for overfull boxes and unresolved references. The completed QA receipt lives in `artifacts/v2/pc-paper-001/`. Full build/render caches remain local and count toward the150MB package cap. Existing live/test transport, schedules, loggers and collectors must not be enabled or changed by reproduction.
