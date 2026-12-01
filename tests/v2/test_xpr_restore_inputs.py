import hashlib
import pytest

from tools.v2.restore_xpr_inputs import install_file


def test_verified_input_install_is_exclusive_and_idempotent(tmp_path):
    source = tmp_path / "source"
    source.write_bytes(b"pinned native fixture")
    expected = hashlib.sha256(source.read_bytes()).hexdigest()
    target = tmp_path / "new" / "input"
    assert install_file(source, target, expected)
    assert not install_file(source, target, expected)
    target.write_bytes(b"different source version")
    with pytest.raises(ValueError, match="no overwrite"):
        install_file(source, target, expected)
    with pytest.raises(ValueError, match="source hash"):
        install_file(source, tmp_path / "bad", "0" * 64)
