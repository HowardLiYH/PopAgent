"""Archive every MR attempt and the cached inputs/source needed to reproduce it."""

import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.v2.evidence_archive import create  # noqa: E402
from trading_agents.v2.moe_research.resources import guard, inventory  # noqa: E402
from trading_agents.v2.provenance import file_digest  # noqa: E402


def main():
    guard(ROOT, additional=60_000_000)
    protected = json.loads(
        (ROOT / "artifacts/v2/mr0-freeze-001/protected.json").read_text()
    )
    for path, sha in protected["files"].items():
        if path not in protected["exceptions"] and file_digest(ROOT / path) != sha:
            raise ValueError("protected file changed: " + path)
    paths = set(inventory(ROOT))
    paths = {
        p
        for p in paths
        if not p.startswith(
            (
                ".evidence/archives/",
                ".evidence/restores/",
                "artifacts/v2/mr-final-001/",
                ".evidence/mr-final-001/",
            )
        )
    }
    for pattern in [
        "trading_agents/v2/**/*.py",
        "tools/v2/*.py",
        "configs/v2/*.json",
        "tests/v2/test_mr*.py",
    ]:
        paths.update(str(p.relative_to(ROOT)) for p in ROOT.glob(pattern))
    paths.add("trading_agents/__init__.py")
    inputs = json.loads((ROOT / "artifacts/v2/mr0-freeze-001/inputs.json").read_text())
    paths.update(inputs)
    shared = json.loads(
        (ROOT / ".evidence/mr-market-001/shared_sources.json").read_text()
    )
    paths.update(shared)
    for path, record in inputs.items():
        assert file_digest(ROOT / path) == record["sha256"]
    for path, sha in shared.items():
        assert file_digest(ROOT / path) == sha
    artifact = ROOT / "artifacts/v2/mr-final-001"
    artifact.mkdir(exist_ok=True)
    result = create(
        ROOT,
        paths,
        ROOT / ".evidence/archives/mr-final-001.tar.gz",
        artifact / "archive.json",
        "mr-final-001",
        subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT)
        .decode()
        .strip(),
        "Local complete MR synthetic and approved cached public XV development evidence; no raw vendor quote payload received; no upload of this archive authorized or performed.",
    )
    guard(ROOT, additional=3_000_000)
    print(json.dumps({k: v for k, v in result.items() if k != "files"}))


if __name__ == "__main__":
    main()
