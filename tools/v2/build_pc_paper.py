"""Build owner-review PDFs using an existing local TeX installation."""

from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import subprocess


def main():
    root = Path(__file__).resolve().parents[2]
    folder = root / "docs/v2/paper_completion"
    latexmk = shutil.which("latexmk")
    if not latexmk:
        raise RuntimeError("Local latexmk is required; no service or installer invoked")
    env = dict(
        os.environ,
        LC_ALL="C",
        LANG="C",
        SOURCE_DATE_EPOCH=str(
            int(datetime(2026, 12, 2, tzinfo=timezone.utc).timestamp())
        ),
        FORCE_SOURCE_DATE="1",
    )
    subprocess.run(
        [
            latexmk,
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-outdir=build",
            "paper.tex",
            "supplement.tex",
        ],
        cwd=folder,
        env=env,
        check=True,
    )
    for name in ("paper", "supplement"):
        log = (folder / "build" / f"{name}.log").read_text()
        if "Overfull" in log or "undefined" in log:
            raise ValueError("Unresolved layout/reference warning: " + name)
        shutil.copy2(folder / "build" / f"{name}.pdf", folder / f"{name}.pdf")


if __name__ == "__main__":
    main()
