import json
import pytest
from tools.v2.evidence_archive import create
from tools.v2.restore_mr import restore_source


def test_mr_complete_verification_before_selective_source_restore(tmp_path):
    root = tmp_path / "original"
    (root / "configs").mkdir(parents=True)
    (root / "configs/a.json").write_text("{}")
    (root / "private.txt").write_text("complete local evidence")
    archive, manifest = tmp_path / "all.tar.gz", tmp_path / "manifest.json"
    create(
        root,
        ["configs/a.json", "private.txt"],
        archive,
        manifest,
        "test",
        "test",
        "synthetic",
    )
    destination = tmp_path / "restored"
    result = restore_source(archive, manifest, destination)
    assert result["verified_files"] == 2 and result["persisted_source_files"] == 1
    assert (destination / "configs/a.json").read_text() == "{}"
    assert not (destination / "private.txt").exists()
    bad = json.loads(manifest.read_text())
    bad["files"][1]["sha256"] = "0" * 64
    manifest.write_text(json.dumps(bad))
    with pytest.raises(ValueError, match="hash mismatch"):
        restore_source(archive, manifest, tmp_path / "bad")
    assert not (tmp_path / "bad").exists()
