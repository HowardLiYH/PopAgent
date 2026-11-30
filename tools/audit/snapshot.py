"""Record a local source/config/artifact inventory and resolved audit dependencies."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from importlib import metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    files = git("ls-files", "-z").split("\0")
    inventory = []
    for name in sorted(filter(None, files)):
        body = (ROOT / name).read_bytes()
        inventory.append({"path": name, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                          "git_blob": git("rev-parse", "HEAD:" + name)})
    locks = {}
    for directory in ("pilots/free/forward", "pilots/hyperliquid"):
        lock = json.loads((ROOT / directory / "source_lock.json").read_text())
        expected = lock.get("source_sha256", lock)
        locks[directory] = {name: hashlib.sha256((ROOT / directory / name).read_bytes()).hexdigest() == digest
                            for name, digest in expected.items()}
    report = {"observed_utc": datetime.now(timezone.utc).isoformat(), "branch": git("branch", "--show-current"),
              "commit": git("rev-parse", "HEAD"), "tree": git("rev-parse", "HEAD^{tree}"),
              "inventory_scope": "Tracked files at the reviewed commit; local ignored raw data is not copied or certified.",
              "files": inventory, "source_locks": locks}
    (args.output / "source_snapshot.json").write_text(json.dumps(report, indent=2) + "\n")

    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    pending = project["dependencies"] + ["pytest", "websocket-client", "pyarrow", "scipy", "scikit-learn"]
    resolved = {}; missing = []; incompatible = []
    while pending:
        req = Requirement(pending.pop())
        if req.marker and not req.marker.evaluate({"extra": ""}):
            continue
        key = canonicalize_name(req.name)
        try:
            dist = metadata.distribution(req.name)
        except metadata.PackageNotFoundError:
            missing.append(str(req)); continue
        if req.specifier and dist.version not in req.specifier:
            incompatible.append({"requirement": str(req), "installed": dist.version})
        if key in resolved:
            continue
        resolved[key] = dist.version
        pending.extend(dist.requires or [])
    environment = {"python": sys.version, "system": platform.system(), "machine": platform.machine(),
                   "declared_dependencies": project["dependencies"], "resolved": dict(sorted(resolved.items())),
                   "missing": missing, "incompatible": incompatible,
                   "scope": "Resolved audit/test dependency closure, not a wheel-hashed deployment lock. Audit venv inherits system packages; unrelated host distributions are excluded."}
    (args.output / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
    (args.output / "requirements-audit.txt").write_text("# Resolved audit closure; Python 3.11, macOS arm64. Not a cross-platform deployment lock.\n" +
        "\n".join(f"{name}=={version}" for name, version in sorted(resolved.items())) + "\n")
    print(json.dumps({"tracked_files": len(inventory), "source_locks_match": all(all(v.values()) for v in locks.values()),
                      "resolved_packages": len(resolved), "missing": missing, "incompatible": incompatible}, indent=2))


if __name__ == "__main__":
    main()
