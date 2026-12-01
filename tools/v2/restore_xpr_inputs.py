"""Install hash-verified replay inputs into an existing pinned checkout, never overwrite."""

import argparse
from pathlib import Path
import json
import shutil

from tools.v2.evidence_archive import verify, file_sha


def install_file(source, target, expected):
    if file_sha(source) != expected:
        raise ValueError("source hash differs")
    if target.is_symlink() or any(p.is_symlink() for p in target.parents):
        raise ValueError("unsafe target")
    if target.exists():
        if not target.is_file() or file_sha(target) != expected:
            raise ValueError("existing destination differs; no overwrite")
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as inp, target.open("xb") as out:
        shutil.copyfileobj(inp, out)
    if file_sha(target) != expected:
        raise ValueError("copied input differs")
    return True


def restore_inputs(bundle, manifest, checkout, staging):
    verify(bundle, manifest, staging)
    # Separate fresh directories are mandatory for both archive extractions.
    nested = staging / "native-xv-extraction"
    xvmanifest = staging / "artifacts/v2/xv-model-001/archive.json"
    verify(staging / ".evidence/xv-model-001.tar.gz", xvmanifest, nested)
    for row in json.loads(xvmanifest.read_text())["files"]:
        if not row["path"].startswith(".evidence/"):
            target = checkout / row["path"]
            if not target.is_file() or file_sha(target) != row["sha256"]:
                raise ValueError("checkout differs from canonical XV metadata/config")
    for row in json.loads(manifest.read_text())["files"]:
        name = row["path"]
        if name.startswith("trading_agents/v2/cross_asset/xpr/") or name in (
            "tools/v2/run_xpr_replay.py",
            "configs/v2/xpr_frozen.json",
            "configs/v2/xpr_replay_sources.json",
            "artifacts/v2/xv-data-001/sources.json",
            "artifacts/v2/xv-data-001/instruments.json",
        ):
            if (
                not (checkout / name).is_file()
                or file_sha(checkout / name) != row["sha256"]
            ):
                raise ValueError(
                    "checkout does not match replay implementation/config: " + name
                )
    copied = existing = 0
    for base, receipt in [
        (staging, json.loads(manifest.read_text())),
        (nested, json.loads(xvmanifest.read_text())),
    ]:
        for row in receipt["files"]:
            name = row["path"]
            eligible = (
                name.startswith(
                    (
                        ".evidence/xv/raw/",
                        ".evidence/xv-model-001/",
                        ".evidence/xpr-funding-001/",
                        ".evidence/xc-20261201/market/",
                    )
                )
                or name == ".evidence/xv/requests.json"
            )
            if eligible:
                changed = install_file(base / name, checkout / name, row["sha256"])
                copied += changed
                existing += not changed
    return {
        "copied": copied,
        "already_identical": existing,
        "staging": str(staging),
        "checkout": str(checkout),
        "overwrites": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--checkout", type=Path, required=True)
    parser.add_argument("--staging", type=Path, required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            restore_inputs(
                args.bundle.resolve(),
                args.manifest.resolve(),
                args.checkout.resolve(),
                args.staging.resolve(),
            ),
            indent=2,
        )
    )
