"""Canonical identities and content-addressed, exclusive artifact publication."""

import hashlib
import json
from decimal import Decimal
from pathlib import Path
from pydantic import BaseModel


def canonical(value):
    def encode(item):
        if isinstance(item, BaseModel):
            return item.model_dump(mode="json")
        if isinstance(item, Decimal):
            if not item.is_finite():
                raise ValueError("nonfinite decimal")
            return str(item)
        raise TypeError(type(item).__name__)

    return json.dumps(
        value, default=encode, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def publish(directory, name, value):
    """Create once; refuse path traversal, symlink roots and overwrites."""
    root = Path(directory)
    if Path(name).name != name or name in (".", "..") or not name:
        raise ValueError("artifact name must be a basename")
    if any(part.is_symlink() for part in (root, *root.parents)):
        raise ValueError("symlink artifact directory")
    root.mkdir(parents=True, exist_ok=True)
    content = canonical(value) + "\n"
    with (root / name).open("x", encoding="utf-8") as handle:
        handle.write(content)
    return file_digest(root / name)
