"""Independent MR envelope, including failed attempts and archive/restore copies."""

from pathlib import Path
import json
import shutil


def inventory(root):
    root = Path(root)
    paths = set()
    for pattern in [
        ".evidence/mr*",
        ".evidence/archives/mr*",
        ".evidence/restores/mr*",
        "artifacts/v2/mr*",
        "configs/v2/mr*",
        "docs/v2/MR*",
        "trading_agents/v2/moe_research",
        "tests/v2/test_mr*",
        "tests/v2/__pycache__/test_mr*",
        "tools/v2/*_mr*.py",
    ]:
        for p in root.glob(pattern):
            paths.update(
                x for x in p.rglob("*") if x.is_file()
            ) if p.is_dir() else paths.add(p)
    for p in [
        "README.md",
        "AGENTS.md",
        "docs/v2/PROGRESS.md",
        "docs/v2/GATES.md",
        "docs/v2/EVIDENCE.md",
        "docs/v2/task_crosswalk.json",
    ]:
        paths.add(root / p)
    return {
        str(p.relative_to(root)): p.stat().st_size for p in sorted(paths) if p.is_file()
    }


def guard(root, additional=0):
    root = Path(root)
    envelope = json.loads((root / "configs/v2/mr_envelope.json").read_text())
    files = inventory(root)
    used, free = sum(files.values()), shutil.disk_usage(root).free
    reserve = additional + envelope["closing_allowance_bytes"]
    if (
        used + reserve > envelope["maximum_new_stored_bytes"]
        or free - reserve < envelope["minimum_free_disk_bytes"]
    ):
        raise BufferError("MR evidence cap or free-space reserve")
    return dict(stored_bytes=used, free_disk_bytes=free, files=files)
