import hashlib
import json

import pytest
from tools.v2.ra_final_archive import checked, pack, pack_objects
from tools.v2.evidence_archive import verify
from tools.v2.reproduce_ra_final import require_equal, unpack_objects


def test_content_addressed_archive_preserves_references_and_restores(tmp_path):
    data = b"full original bytes; no sample removal"
    name = "objects/" + hashlib.sha256(data).hexdigest()
    blobs = {
        name: data,
        "index.json": json.dumps({"first": name, "second": name}).encode(),
    }
    payload, rows = pack(blobs)
    assert pack(blobs)[0] == payload
    archive, manifest = tmp_path / "evidence.tar.gz", tmp_path / "manifest.json"
    archive.write_bytes(payload)
    manifest.write_text(
        json.dumps(
            dict(
                archive_bytes=len(payload),
                archive_sha256=hashlib.sha256(payload).hexdigest(),
                files=rows,
            )
        )
    )
    dest = tmp_path / "restored"
    assert verify(archive, manifest, dest)["verified_files"] == 2
    index = json.loads((dest / "index.json").read_text())
    assert (
        (dest / index["first"]).read_bytes()
        == (dest / index["second"]).read_bytes()
        == data
    )
    archive.write_bytes(payload[:-1] + bytes([payload[-1] ^ 1]))
    with pytest.raises(ValueError, match="hash/size"):
        verify(archive, manifest)


def test_archive_rejects_unsafe_sources_and_changed_frozen_bytes(tmp_path):
    with pytest.raises(ValueError, match="unsafe"):
        pack({"../escape": b"x"})
    path = tmp_path / "input"
    path.write_bytes(b"new")
    with pytest.raises(ValueError, match="hash mismatch"):
        checked(path, hashlib.sha256(b"old").hexdigest())
    link = tmp_path / "link"
    link.symlink_to(path)
    with pytest.raises(ValueError, match="ordinary"):
        checked(link)
    with pytest.raises(ValueError, match="restored calculation mismatch"):
        require_equal({"future_rows": 1}, {"future_rows": 0}, "clock guard")


def test_compressed_objects_are_verified_losslessly_without_expanding_to_disk(tmp_path):
    raw = b"full immutable observation bytes"
    container = tmp_path / "objects.tar.xz"
    container.write_bytes(pack_objects({"objects/a": raw}))
    index = dict(
        object_container=container,
        decoded_objects={
            "objects/a": dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        },
    )
    assert unpack_objects(index) == {"objects/a": raw}
    assert list(tmp_path.iterdir()) == [container]
    index["decoded_objects"]["objects/a"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="decoded hash"):
        unpack_objects(index)
