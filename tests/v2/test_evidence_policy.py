"""Artifact budget boundaries, incremental bypasses and safe archive restoration."""

from copy import deepcopy
import hashlib
import io
import json
import tarfile
import pytest
from tools.v2.artifact_policy import evaluate
from tools.v2.evidence_archive import create, verify

POLICY = {"per_file_bytes": 1_000_000, "per_run_bytes": 5_000_000}


def test_grandfather_is_exact_path_and_blob_not_an_unlimited_exception():
    path = "artifacts/v2/old/full.gz"
    old = {path: {"git_blob": "original", "bytes": 9_000_000}}
    assert evaluate(old, old, [path], POLICY)["passed"]
    changed = {path: {"git_blob": "replacement", "bytes": 9_000_000}}
    assert not evaluate(changed, old, [path], POLICY)["passed"]
    renamed = {"artifacts/v2/new/full.gz": old[path]}
    assert not evaluate(renamed, old, list(renamed), POLICY)["passed"]


def test_complete_new_run_counted_across_incremental_commits():
    paths = {
        f"artifacts/v2/new/{i}.gz": {"git_blob": str(i), "bytes": 1_000_000}
        for i in range(6)
    }
    assert not evaluate(paths, {}, ["artifacts/v2/new/5.gz"], POLICY)["passed"]
    del paths["artifacts/v2/new/5.gz"]
    assert evaluate(paths, {}, ["artifacts/v2/new/4.gz"], POLICY)["passed"]


def test_large_file_exception_requires_exact_reviewed_object_and_run_budget():
    path = "artifacts/v2/new/full.gz"
    current = {path: {"git_blob": "approved", "bytes": 6_000_000}}
    policy = {
        **POLICY,
        "approved_exceptions": {
            path: {
                **current[path],
                "user_approval_reference": "explicit user approval receipt",
            }
        },
    }
    assert not evaluate(current, {}, [path], policy)["passed"]
    policy["approved_run_exceptions"] = {
        "artifacts/v2/new": {
            "files": current,
            "max_bytes": 6_000_000,
            "user_approval_reference": "explicit run approval receipt",
        }
    }
    assert evaluate(current, {}, [path], policy)["passed"]
    modified = deepcopy(current)
    modified[path]["git_blob"] = "unreviewed"
    assert not evaluate(modified, {}, [path], policy)["passed"]


def test_new_artifacts_cannot_escape_run_budget_group():
    with pytest.raises(ValueError, match="run_id"):
        evaluate(
            {"artifacts/unscoped.gz": {"git_blob": "x", "bytes": 1}},
            {},
            ["artifacts/unscoped.gz"],
            POLICY,
        )


def test_archive_roundtrip_preserves_every_file_and_refuses_overwrite(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "a.json").write_text('{"loss":1.25}\n')
    (source / "b.bin").write_bytes(bytes(range(256)))
    archive, manifest = tmp_path / "evidence.tar.gz", tmp_path / "manifest.json"
    create(
        source,
        ["a.json", "b.bin"],
        archive,
        manifest,
        "fixture",
        "source",
        "synthetic fixture",
    )
    restored = tmp_path / "restored"
    result = verify(archive, manifest, restored)
    assert result["verified_files"] == 2
    for p in source.iterdir():
        assert p.read_bytes() == (restored / p.name).read_bytes()
    with pytest.raises(ValueError, match="directory"):
        verify(archive, manifest, restored)
    with pytest.raises(ValueError, match="budget"):
        verify(archive, manifest, max_bytes=10)
    archive.write_bytes(archive.read_bytes() + b"corrupt")
    with pytest.raises(ValueError, match="hash/size"):
        verify(archive, manifest)


@pytest.mark.parametrize(
    "attack", ("../escape", "/absolute", "link", "duplicate", "missing")
)
def test_archive_rejects_unsafe_or_incomplete_members_before_writing(tmp_path, attack):
    archive, manifest = tmp_path / "bad.tar.gz", tmp_path / "bad.json"
    with tarfile.open(archive, "w:gz") as bundle:
        name = attack if attack in ("../escape", "/absolute") else "safe"
        info = tarfile.TarInfo(name)
        info.size = 1
        if attack == "link":
            info.type = tarfile.SYMTYPE
            info.linkname = "../escape"
        bundle.addfile(info, io.BytesIO(b"x"))
        if attack == "duplicate":
            bundle.addfile(info, io.BytesIO(b"x"))
    rows = [{"path": name, "bytes": 1, "sha256": hashlib.sha256(b"x").hexdigest()}]
    if attack == "missing":
        rows.append({**rows[0], "path": "absent"})
    manifest.write_text(
        json.dumps(
            {
                "archive_bytes": archive.stat().st_size,
                "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                "files": rows,
            }
        )
    )
    destination = tmp_path / "restore"
    with pytest.raises(ValueError):
        verify(archive, manifest, destination)
    assert not destination.exists()
