"""Package/reproduce the PC source-input study locally, with no market calls."""

import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import time
from trading_agents.v2.paper_control.resources import guard


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", action="store_true")
    parser.add_argument("--restore", action="store_true")
    args = parser.parse_args()
    root = Path(".").resolve()
    archive = root / ".evidence/pc-source-001.tar.gz"
    public = root / "artifacts/v2/pc-final-001"
    restored = root / ".evidence/pc-restored-001"
    if args.pack:
        if archive.exists():
            raise FileExistsError("preserve existing archive")
        pinned = json.loads(
            (root / "artifacts/v2/pc0-freeze-001/inputs.json").read_text()
        )
        names = set(pinned)
        for pattern in [
            "trading_agents/v2/**/*.py",
            "artifacts/v2/pc0-freeze-001/*",
            "artifacts/v2/pc-control-001/*",
            ".evidence/pc-control-001/*",
            "tools/v2/*pc*.py",
        ]:
            names.update(
                str(p.relative_to(root)) for p in root.glob(pattern) if p.is_file()
            )
        names.update(
            [
                "trading_agents/__init__.py",
                "configs/v2/requirements.txt",
                "docs/v2/paper_completion/PROTOCOL.md",
            ]
        )
        blobs = {name: (root / name).read_bytes() for name in sorted(names)}
        total = sum(map(len, blobs.values()))
        guard(root, total * 2 + 5_000_000)
        output = io.BytesIO()
        with gzip.GzipFile(fileobj=output, mode="wb", mtime=0, filename="") as gz:
            with tarfile.open(fileobj=gz, mode="w|") as tar:
                for name, data in blobs.items():
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    info.mode = 0o600
                    info.mtime = 0
                    tar.addfile(info, io.BytesIO(data))
        body = output.getvalue()
        archive.write_bytes(body)
        archive.chmod(0o600)
        public.mkdir(parents=True, exist_ok=True)
        manifest = dict(
            archive_file=str(archive.relative_to(root)),
            archive_bytes=len(body),
            archive_sha256=sha(archive),
            uncompressed_bytes=total,
            source_commit=subprocess.check_output(
                ["git", "rev-parse", "HEAD"], text=True
            ).strip(),
            source_status="PC analysis frozen a8abe05; archive/export/plot utilities are additive reproduction/reporting only",
            publication="local archive only; no raw inputs or checkpoint weights uploaded",
            files={
                name: dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
                for name, data in blobs.items()
            },
        )
        (public / "archive.json").write_text(json.dumps(manifest, indent=2) + "\n")
        print(
            json.dumps({k: v for k, v in manifest.items() if k != "files"}), flush=True
        )
    if args.restore:
        manifest = json.loads((public / "archive.json").read_text())
        if sha(archive) != manifest["archive_sha256"]:
            raise ValueError("archive hash")
        if restored.exists():
            raise FileExistsError("preserve restore attempts")
        guard(root, manifest["uncompressed_bytes"] + 5_000_000)
        restored.mkdir(mode=0o700)
        with tarfile.open(archive, "r:gz") as tar:
            members = tar.getmembers()
            if set(m.name for m in members) != set(manifest["files"]):
                raise ValueError("member mismatch")
            for member in members:
                name = Path(member.name)
                if name.is_absolute() or ".." in name.parts or not member.isfile():
                    raise ValueError("unsafe member")
                data = tar.extractfile(member).read()
                record = manifest["files"][member.name]
                if (
                    len(data) != record["bytes"]
                    or hashlib.sha256(data).hexdigest() != record["sha256"]
                ):
                    raise ValueError("member hash")
                dest = restored / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
        start = time.monotonic()
        # The restored runner installs the existing socket/subprocess denial guard.
        import sys

        result = subprocess.run(
            [sys.executable, "tools/v2/run_pc_control.py", "--reproduce"],
            cwd=restored,
            capture_output=True,
            text=True,
            timeout=2700,
        )
        (public / "restore.log").write_text(result.stdout + result.stderr)
        receipt = dict(
            returncode=result.returncode,
            seconds=time.monotonic() - start,
            archive_sha256=manifest["archive_sha256"],
            verified_members=len(members),
            resources=guard(root),
            external_independent_replication=False,
            separate_failure_domain_backup=False,
        )
        (public / "restore.json").write_text(json.dumps(receipt, indent=2) + "\n")
        print(json.dumps(receipt), flush=True)
        if result.returncode:
            raise RuntimeError("restore failed; complete log preserved")


if __name__ == "__main__":
    main()
