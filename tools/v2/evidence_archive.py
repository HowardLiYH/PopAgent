"""Create/verify complete local evidence bundles; never upload or execute a manifest."""

import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1_000_000), b""):
            value.update(block)
    return value.hexdigest()


def safe_name(name):
    p = PurePosixPath(name)
    if (
        p.is_absolute()
        or ".." in p.parts
        or not p.parts
        or str(p) != name
        or "\\" in name
    ):
        raise ValueError("unsafe archive member")
    return p


def create(root, paths, archive, manifest, run_id, source_commit, permission):
    if archive.exists() or manifest.exists():
        raise ValueError("exclusive archive and manifest required")
    rows = []
    archive.parent.mkdir(parents=True, exist_ok=True)
    with (
        archive.open("xb") as raw,
        gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as gz,
    ):
        with tarfile.open(fileobj=gz, mode="w|") as bundle:
            for name in sorted(paths):
                safe_name(name)
                path = root / name
                if (
                    path.is_symlink()
                    or any(p.is_symlink() for p in path.parents)
                    or not path.is_file()
                ):
                    raise ValueError("only ordinary evidence files may be archived")
                data = path.read_bytes()
                info = tarfile.TarInfo(name)
                info.size, info.mode, info.mtime = len(data), 0o644, 0
                bundle.addfile(info, io.BytesIO(data))
                rows.append({"path": name, "bytes": len(data), "sha256": sha(data)})
    if len({r["path"] for r in rows}) != len(rows):
        raise ValueError("duplicate evidence path")
    receipt = {
        "version": 1,
        "run_id": run_id,
        "source_commit": source_commit,
        "dataset_permission": permission,
        "archive_file": archive.name,
        "archive_sha256": file_sha(archive),
        "archive_bytes": archive.stat().st_size,
        "uncompressed_bytes": sum(r["bytes"] for r in rows),
        "files": rows,
        "publication": "local only; no upload authorization implied",
    }
    with manifest.open("x") as handle:
        handle.write(json.dumps(receipt, indent=2) + "\n")
    return receipt


def verify(archive, manifest, extract_to=None, max_bytes=1_000_000_000):
    receipt = json.loads(manifest.read_text())
    if (
        archive.stat().st_size != receipt["archive_bytes"]
        or file_sha(archive) != receipt["archive_sha256"]
    ):
        raise ValueError("archive hash/size mismatch")
    rows = receipt["files"]
    expected = {r["path"]: r for r in rows}
    if len(expected) != len(rows) or sum(r["bytes"] for r in rows) > max_bytes:
        raise ValueError("duplicate manifest path or extraction budget exceeded")
    for name, row in expected.items():
        safe_name(name)
        if not isinstance(row["bytes"], int) or row["bytes"] < 0:
            raise ValueError("invalid file size")
    # Validate everything before creating any extraction destination.
    with tarfile.open(archive, "r:gz") as bundle:
        seen = set()
        for member in bundle:
            safe_name(member.name)
            if (
                not member.isfile()
                or member.name in seen
                or member.name not in expected
            ):
                raise ValueError("unexpected/duplicate/non-file archive member")
            seen.add(member.name)
            row = expected[member.name]
            if member.size != row["bytes"]:
                raise ValueError("member size mismatch")
            data = bundle.extractfile(member).read()
            if sha(data) != row["sha256"]:
                raise ValueError("member hash mismatch")
        if seen != set(expected):
            raise ValueError("incomplete archive")
    if extract_to is not None:
        if extract_to.exists() or any(
            p.is_symlink() for p in (extract_to, *extract_to.parents)
        ):
            raise ValueError("new nonsymlink restore directory required")
        extract_to.mkdir(parents=True)
        with tarfile.open(archive, "r:gz") as bundle:
            for member in bundle:
                safe_name(member.name)
                row = expected.get(member.name)
                if not member.isfile() or row is None or member.size != row["bytes"]:
                    raise ValueError("archive changed during restore")
                data = bundle.extractfile(member).read()
                if sha(data) != row["sha256"]:
                    raise ValueError("archive changed during restore")
                path = extract_to / member.name
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as handle:
                    handle.write(data)
    return {
        "verified_files": len(rows),
        "verified_bytes": sum(r["bytes"] for r in rows),
        "restored": extract_to is not None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("create")
    build.add_argument("--root", type=Path, default=Path.cwd())
    build.add_argument("--paths", type=Path, required=True)
    build.add_argument("--archive", type=Path, required=True)
    build.add_argument("--manifest", type=Path, required=True)
    build.add_argument("--run-id", required=True)
    build.add_argument("--source-commit", required=True)
    build.add_argument("--permission", required=True)
    check = commands.add_parser("verify")
    check.add_argument("--archive", type=Path, required=True)
    check.add_argument("--manifest", type=Path, required=True)
    check.add_argument("--extract-to", type=Path)
    check.add_argument("--max-bytes", type=int, default=1_000_000_000)
    args = parser.parse_args()
    if args.command == "create":
        result = create(
            args.root,
            args.paths.read_text().splitlines(),
            args.archive,
            args.manifest,
            args.run_id,
            args.source_commit,
            args.permission,
        )
        print(json.dumps({k: v for k, v in result.items() if k != "files"}, indent=2))
    else:
        print(
            json.dumps(
                verify(args.archive, args.manifest, args.extract_to, args.max_bytes),
                indent=2,
            )
        )
