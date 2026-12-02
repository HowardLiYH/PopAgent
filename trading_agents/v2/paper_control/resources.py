"""Independent PC envelope, counting retained archives, copies and failed attempts."""

from pathlib import Path
import shutil


def guard(root, additional=0):
    root = Path(root)
    paths = set()
    for pattern in (
        ".evidence/pc*",
        "artifacts/v2/pc*",
        "docs/v2/paper_completion",
        "trading_agents/v2/paper_control",
        "tools/v2/*pc*.py",
        "tests/v2/test_pc*",
        "configs/v2/pc*",
    ):
        for p in root.glob(pattern):
            paths.update(
                x for x in p.rglob("*") if x.is_file()
            ) if p.is_dir() else paths.add(p)
    for p in (
        "README.md",
        "AGENTS.md",
        "docs/v2/PROGRESS.md",
        "docs/v2/GATES.md",
        "docs/v2/EVIDENCE.md",
        "docs/v2/task_crosswalk.json",
    ):
        paths.add(root / p)
    used = sum(p.stat().st_size for p in paths if p.is_file())
    free = shutil.disk_usage(root).free
    if used + additional > 150_000_000 or free - additional < 6_000_000_000:
        raise BufferError("PC150MB evidence cap /6GB reserve")
    return dict(
        stored_bytes=used,
        free_disk_bytes=free,
        reserve_bytes=6_000_000_000,
        cap_bytes=150_000_000,
        market_requests=0,
        spending_usd=0,
    )
