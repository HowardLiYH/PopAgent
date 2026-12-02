"""Lossless content-addressed case sections; identical controls remain separate cases."""

import hashlib
import json
import lzma
from pathlib import Path

from ..provenance import canonical


def add_case(objects, cases, name, bundle, compressed_sha256=None):
    refs = {}
    for key, value in sorted(bundle.items()):
        raw = (canonical(value) + "\n").encode()
        h = hashlib.sha256(raw).hexdigest()
        refs[key] = h
        if h not in objects:
            objects[h] = lzma.compress(raw, preset=6)
    raw = (canonical(bundle) + "\n").encode()
    row = dict(
        sections=refs,
        canonical_sha256=hashlib.sha256(raw).hexdigest(),
        compressed_sha256=compressed_sha256
        or hashlib.sha256(lzma.compress(raw, preset=6)).hexdigest(),
    )
    if name in cases and cases[name] != row:
        raise ValueError("conflicting case content")
    cases[name] = row


def load_existing(root):
    objects, cases = {}, {}
    for p in sorted(Path(root).glob(".evidence/er-replay-*/*.json.xz")):
        with lzma.open(p, "rt") as f:
            bundle = json.load(f)
        add_case(
            objects, cases, p.name, bundle, hashlib.sha256(p.read_bytes()).hexdigest()
        )
    return objects, cases


def decode_case(objects, row):
    result = {}
    for key, h in row["sections"].items():
        raw = lzma.decompress(objects[h])
        if hashlib.sha256(raw).hexdigest() != h:
            raise ValueError("corrupt case section")
        result[key] = json.loads(raw)
    raw = (canonical(result) + "\n").encode()
    if hashlib.sha256(raw).hexdigest() != row["canonical_sha256"]:
        raise ValueError("corrupt reconstructed case")
    return result


def archive_upper_bound(objects, source_bytes, member_count):
    # Already compressed sections are ordinary archive members; allowance covers
    # tar headers, names, JSON indexes and worst small gzip expansion.
    return (
        sum(len(b) for b in objects.values())
        + source_bytes
        + 2_000_000
        + 2048 * (len(objects) + member_count)
    )
