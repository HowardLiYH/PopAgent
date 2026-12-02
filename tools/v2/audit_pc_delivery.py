"""Verify final paper claims, protected evidence and publication-sized outputs."""

import hashlib
import json
from pathlib import Path
import re
import subprocess

from trading_agents.v2.paper_control.resources import guard


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    root = Path(".")
    protected = json.loads(
        (root / "artifacts/v2/pc0-freeze-001/protected.json").read_text()
    )
    changed = [p for p, h in protected["files"].items() if sha(root / p) != h]
    if changed:
        raise ValueError("modified protected files: " + str(changed))
    summary = json.loads(
        (root / "artifacts/v2/pc-control-001/diagnostic_summary.json").read_text()
    )
    rows = json.loads(
        (root / "artifacts/v2/pc-control-001/operational.json").read_text()
    )
    restore = json.loads((root / "artifacts/v2/pc-final-001/restore.json").read_text())
    assert len(rows) == 13 and sum(r["states"] for r in rows) == 174060
    assert all(r["final_equity"] < 10000 for r in rows if r["model"] != "cash")
    assert next(r["final_equity"] for r in rows if r["model"] == "cash") == 10000
    assert all(
        r["days"] == 365 and float(r["max_external_error"]) < 1e-18 for r in rows
    )
    assert summary["primary"]["dates"] == 364 and restore["returncode"] == 0
    assert abs(summary["primary"]["difference"] - (-0.0006682232658074912)) < 1e-15
    assert summary["primary"]["cap_neither"] == 1
    archive = json.loads((root / "artifacts/v2/pc-final-001/archive.json").read_text())
    analysis = [
        p
        for p in archive["files"]
        if p.startswith("trading_agents/v2/paper_control/")
        or p == "tools/v2/run_pc_control.py"
    ]
    assert all(sha(root / p) == archive["files"][p]["sha256"] for p in analysis)
    folder = root / "docs/v2/paper_completion"
    refs = set(re.findall(r"@\w+\{([^,]+),", (folder / "references.bib").read_text()))
    citations = set()
    for group in re.findall(
        r"\\cite\w*\{([^}]+)\}", (folder / "paper.tex").read_text()
    ):
        citations.update(group.split(","))
    assert citations <= refs and len(refs) == 28
    figure = json.loads((folder / "figures/sources.json").read_text())
    assert all(sha(root / p) == h for p, h in figure["inputs"].items())
    assert all(sha(folder / "figures" / p) == h for p, h in figure["outputs"].items())
    pdfs = {}
    for name in ("paper", "supplement"):
        p = folder / (name + ".pdf")
        text = subprocess.check_output(["pdftotext", str(p), "-"], text=True)
        assert "??" not in text
        log = (folder / "build" / (name + ".log")).read_text()
        assert "Overfull" not in log and "undefined" not in log
        info = subprocess.check_output(["pdfinfo", str(p)], text=True)
        pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
        pdfs[name] = dict(sha256=sha(p), bytes=p.stat().st_size, pages=pages)
    deliverables = [
        p for p in folder.rglob("*") if p.is_file() and "build" not in p.parts
    ]
    assert max(p.stat().st_size for p in deliverables) <= 1_000_000
    assert sum(p.stat().st_size for p in deliverables) <= 5_000_000
    out = root / "artifacts/v2/pc-paper-001"
    out.mkdir(exist_ok=True)
    record = dict(
        protected_files_verified=len(protected["files"]),
        analysis_files_unchanged=len(analysis),
        references=len(refs),
        cited_references=len(citations),
        pdfs=pdfs,
        comparison_cells=13,
        states=174060,
        training_calls=0,
        market_requests=0,
        spending_usd=0,
        resources=guard(root, 500_000),
        ancillary_temporary_script_bytes=Path("/private/tmp/pc_literature.py")
        .stat()
        .st_size
        if Path("/private/tmp/pc_literature.py").exists()
        else 0,
        deliverables={
            str(p.relative_to(root)): dict(bytes=p.stat().st_size, sha256=sha(p))
            for p in sorted(deliverables)
        },
        publication="derived data/code/PDF only; raw archives and model weights remain local",
    )
    (out / "audit.json").write_text(json.dumps(record, indent=2) + "\n")
    print(
        json.dumps({k: v for k, v in record.items() if k != "deliverables"}, indent=2)
    )


if __name__ == "__main__":
    main()
