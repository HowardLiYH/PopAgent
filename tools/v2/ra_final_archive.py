"""Complete deduplicated RA3 inputs, with bounded local archive and fresh restore."""

import gzip
import hashlib
import io
import json
import lzma
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tarfile

from tools.v2.evidence_archive import safe_name, verify


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def ra_inventory(root):
    files = set()
    for pattern in [
        ".evidence/ra*/**/*",
        ".evidence/archives/ra*",
        ".evidence/restores/ra*/**/*",
        "artifacts/v2/ra*/**/*",
    ]:
        files.update(p for p in root.glob(pattern) if p.is_file())
    return {str(p.relative_to(root)): p.stat().st_size for p in sorted(files)}


def pack(blobs):
    """Canonical regular members; content deduplication is explicit in the index."""
    rows = []
    for name, data in sorted(blobs.items()):
        safe_name(name)
        if not isinstance(data, bytes):
            raise ValueError("archive members must be verified bytes")
        rows.append(dict(path=name, bytes=len(data), sha256=sha(data)))
    output = io.BytesIO()
    with gzip.GzipFile(fileobj=output, mode="wb", mtime=0, filename="") as gz:
        with tarfile.open(fileobj=gz, mode="w|") as bundle:
            for row in rows:
                info = tarfile.TarInfo(row["path"])
                info.size, info.mode, info.mtime = row["bytes"], 0o644, 0
                bundle.addfile(info, io.BytesIO(blobs[row["path"]]))
    return output.getvalue(), rows


def checked(path, expected=None):
    path = Path(path)
    if (
        not path.is_file()
        or path.is_symlink()
        or any(p.is_symlink() for p in path.parents)
    ):
        raise ValueError("ordinary source file required")
    data = path.read_bytes()
    if expected and sha(data) != expected:
        raise ValueError("frozen source hash mismatch: " + str(path))
    return data


def pack_objects(blobs):
    """Lossless object container; restore verifies decoded bytes without disk expansion."""
    output = io.BytesIO()
    with lzma.LZMAFile(output, "w", preset=6) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|") as bundle:
            for name, data in sorted(blobs.items()):
                safe_name(name)
                info = tarfile.TarInfo(name)
                info.size, info.mode, info.mtime = len(data), 0o644, 0
                bundle.addfile(info, io.BytesIO(data))
    return output.getvalue()


def collect(root):
    blobs, mapping, raw_groups, hl_objects = {}, {}, [], {}

    def object_file(path, expected):
        data = checked(path, expected)
        name = ".evidence/ra-final-inputs-001/objects/" + sha(data)
        blobs[name] = data
        mapping[str(path)] = dict(path=name, sha256=sha(data), bytes=len(data))
        return name

    readiness = read(root / ".evidence/ra-readiness-001/results.json")
    for original, digest in readiness["input_hashes"].items():
        object_file(
            Path(original) if Path(original).is_absolute() else root / original, digest
        )
        # Keep the exact original key for portable readiness lookup.
        mapping[original] = mapping[
            str(Path(original) if Path(original).is_absolute() else root / original)
        ]
    manifest_keys = [
        p
        for p in readiness["input_hashes"]
        if p.endswith("/results/data_manifest.json")
    ]
    for original in manifest_keys:
        source_root = Path(original).parent.parent
        manifest = read(original)
        group = dict(manifest=original, root=str(source_root), files=[])
        for item in manifest["items"]:
            raw = source_root / "data/raw" / item["file"]
            name = object_file(raw, item["sha256"])
            group["files"].append(
                dict(
                    file=item["file"],
                    path=name,
                    sha256=item["sha256"],
                    bytes=len(blobs[name]),
                )
            )
        raw_groups.append(group)
    hl_manifest_key = next(
        p
        for p in readiness["input_hashes"]
        if p.endswith("/hyperliquid/results/history_manifest.json")
    )
    hl_manifest = read(hl_manifest_key)
    import pandas as pd

    cutoff = int(pd.Timestamp(hl_manifest["cutoff_exclusive"]).timestamp() * 1000)
    hl_root = Path(hl_manifest_key).parent.parent
    conn = sqlite3.connect(
        (hl_root / "state/observations.sqlite").as_uri() + "?mode=ro",
        uri=True,
        timeout=2,
    )
    conn.execute("PRAGMA query_only=ON")
    conn.execute("BEGIN")
    try:
        for coin, expected in hl_manifest["assets"].items():
            hl_objects[coin] = {}
            for kind, name, clock in [
                ("candle", "candles", "T"),
                ("funding", "funding", "time"),
            ]:
                values = [
                    json.loads(r[0])
                    for r in conn.execute(
                        "select payload from records where kind=? and coin=? order by time,key",
                        (kind, coin),
                    )
                ]
                values = [r for r in values if int(r[clock]) < cutoff]
                data = json.dumps(
                    values, sort_keys=True, separators=(",", ":"), allow_nan=False
                ).encode()
                if sha(data) != expected[name + "_sha256"]:
                    raise ValueError("frozen Hyperliquid history changed")
                key = ".evidence/ra-final-inputs-001/objects/" + sha(data)
                blobs[key] = data
                hl_objects[coin][name] = dict(
                    path=key, sha256=sha(data), rows=len(values)
                )
    finally:
        conn.rollback()
        conn.close()
    for ds in readiness["previous_seven_groups"]:
        if ds.get("version_manifest") and ds.get("manifest_sha256"):
            blobs[ds["version_manifest"]] = checked(
                root / ds["version_manifest"], ds["manifest_sha256"]
            )
    for original, digest in read(root / "configs/v2/ra_capacity_frozen_v2.json")[
        "inputs"
    ].items():
        blobs[original] = checked(root / original, digest)
    patterns = [
        "trading_agents/v2/**/*.py",
        "tools/v2/*.py",
        "tests/v2/*.py",
        "configs/v2/ra*.json",
        "artifacts/v2/ra[0123]*/**/*",
        ".evidence/ra-capacity-001*/*",
        ".evidence/ra-collector-001/*",
        ".evidence/ra-readiness-001/*",
        ".evidence/ra-final-preflight-001/*",
    ]
    for pattern in patterns:
        for p in root.glob(pattern):
            if p.is_file():
                blobs[str(p.relative_to(root))] = checked(p)
    for p in [
        "trading_agents/__init__.py",
        "configs/v2/requirements.txt",
        "README.md",
        "docs/v2/PROGRESS.md",
        "docs/v2/task_crosswalk.json",
        "docs/v2/FIXED_MODEL_RUNTIME_RESULTS.md",
        "docs/v2/FREE_CAPACITY_READINESS.md",
        "docs/v2/FREE_ROADMAP_CONTINUATION.md",
        "docs/v2/RA_REMAINING_TASKS.md",
        "docs/v2/RA_FINAL_CHECKPOINT.md",
    ]:
        blobs[p] = checked(root / p)
    dependencies = []
    for run in ["ra1-sources-001", "ra2-audit-001"]:
        receipt = read(root / f"artifacts/v2/{run}/archive.json")
        archive = root / ".evidence/archives" / receipt["archive_file"]
        if sha(checked(archive)) != receipt["archive_sha256"]:
            raise ValueError("prior completed package archive changed")
        dependencies.append(
            {
                k: receipt[k]
                for k in [
                    "archive_file",
                    "archive_sha256",
                    "archive_bytes",
                    "uncompressed_bytes",
                ]
            }
        )
    index = dict(
        original_files=mapping,
        raw_groups=raw_groups,
        hyperliquid_history=hl_objects,
        prior_complete_bundles=dependencies,
        note="Full new RA3 calculations are self-contained. Prior RA1/RA2 source studies are separate verified bundles; no duplicate archive copies or deleted evidence.",
    )
    objects = {
        k: v
        for k, v in blobs.items()
        if k.startswith(".evidence/ra-final-inputs-001/objects/")
    }
    container = ".evidence/ra-final-inputs-001/objects.tar.xz"
    index["object_container"] = container
    index["decoded_objects"] = {
        k: dict(sha256=sha(v), bytes=len(v)) for k, v in objects.items()
    }
    index["decoded_object_bytes"] = sum(len(v) for v in objects.values())
    # No input is removed: all original byte strings and reference mappings remain.
    blobs = {k: v for k, v in blobs.items() if k not in objects}
    blobs[container] = pack_objects(objects)
    blobs[".evidence/ra-final-inputs-001/index.json"] = encoded(index)
    return blobs, index


def main():
    root = Path(".").resolve()
    env = read(root / "configs/v2/ra_envelope.json")
    if (
        env["minimum_free_disk_bytes"] != 3_000_000_000
        or env["complete_new_evidence_bytes_max"] != 150_000_000
    ):
        raise ValueError("owner-approved resource envelope required")
    if shutil.disk_usage(root).free < env["minimum_free_disk_bytes"]:
        raise BufferError("free-disk reserve")
    blobs, index = collect(root)
    compressed, rows = pack(blobs)
    inventory = ra_inventory(root)
    previous = sum(inventory.values())
    # Include manifest/final receipts, restore rerun outputs and any small later docs.
    allowance = 2_000_000
    reserve = len(compressed) + sum(r["bytes"] for r in rows) + allowance
    report = dict(
        existing_ra_bytes=previous,
        compressed_bytes=len(compressed),
        restored_bytes=sum(r["bytes"] for r in rows),
        final_allowance_bytes=allowance,
        maximum_total_bytes=previous + reserve,
        files=len(rows),
        free_disk_before=shutil.disk_usage(root).free,
    )
    print(json.dumps(report), flush=True)
    if previous + reserve > env["complete_new_evidence_bytes_max"]:
        raise BufferError("complete150MB cap; no archive written")
    if shutil.disk_usage(root).free - reserve < env["minimum_free_disk_bytes"]:
        raise BufferError("archive/restore would breach3GB reserve")
    out = root / "artifacts/v2/ra4-final-001"
    out.mkdir(parents=True, exist_ok=False)
    archive = root / ".evidence/archives/ra4-final-001.tar.gz"
    with archive.open("xb") as f:
        f.write(compressed)
    receipt = dict(
        version=1,
        run_id="ra4-final-001",
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        dataset_permission="Local personal noncommercial research; public native prices/funding and aggregate engineering evidence. No wallet/account data; no cloud/public raw upload.",
        archive_file=archive.name,
        archive_sha256=sha(compressed),
        archive_bytes=len(compressed),
        uncompressed_bytes=sum(r["bytes"] for r in rows),
        files=rows,
        publication="local only; full prior bundles separately pinned",
    )
    manifest = out / "archive.json"
    manifest.write_bytes(encoded(receipt))
    report["prior_complete_bundles"] = index["prior_complete_bundles"]
    (out / "budget_preflight.json").write_bytes(encoded(report))
    restore = root / ".evidence/restores/ra4-final-001"
    result = verify(archive, manifest, extract_to=restore, max_bytes=50_000_000)
    (out / "restore.json").write_bytes(encoded(result))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
