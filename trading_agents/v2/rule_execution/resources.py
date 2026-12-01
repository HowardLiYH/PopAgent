"""ER-only accounting; previous evidence and original durability guards are untouched."""

from pathlib import Path
import shutil


def inventory(root):
    root = Path(root)
    patterns = [
        ".evidence/er*",
        ".evidence/archives/er*",
        ".evidence/restores/er*",
        "artifacts/v2/er*",
        "configs/v2/er*",
        "docs/v2/ER*",
        "trading_agents/v2/rule_execution",
        "tests/v2/test_er*",
        "tools/v2/*_er*.py",
    ]
    paths = set()
    for pattern in patterns:
        for p in root.glob(pattern):
            if p.is_dir():
                paths.update(x for x in p.rglob("*") if x.is_file())
            elif p.is_file():
                paths.add(p)
    for name in [
        "README.md",
        "AGENTS.md",
        "docs/v2/PROGRESS.md",
        "docs/v2/GATES.md",
        "docs/v2/EVIDENCE.md",
        "docs/v2/task_crosswalk.json",
    ]:
        p = root / name
        if p.exists():
            paths.add(p)
    return {str(p.relative_to(root)): p.stat().st_size for p in sorted(paths)}


def check_budget(stored, additional, free, envelope):
    required = additional + envelope["closing_allowance_bytes"]
    if stored + required > envelope["maximum_new_stored_bytes"]:
        raise BufferError(
            "ER total stored evidence including reserved copies exceeds cap"
        )
    if free - required < envelope["minimum_free_disk_bytes"]:
        raise BufferError("ER free-disk reserve after planned copies")


def guard(root, envelope, additional=0):
    files = inventory(root)
    free = shutil.disk_usage(root).free
    check_budget(sum(files.values()), additional, free, envelope)
    return dict(stored_bytes=sum(files.values()), free_disk_bytes=free, files=files)
