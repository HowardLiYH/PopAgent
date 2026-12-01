"""Restore redundant XV fit-cache files from the complete canonical fit journal."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.provenance import digest, file_digest  # noqa: E402


def restore(root):
    manifest = json.loads((root / "complete_manifest.json").read_text())
    directory = root / "fits"
    directory.mkdir(exist_ok=True)
    expected = {name for name in manifest if name.startswith("fits/")}
    seen = set()
    for line in (root / "fits.jsonl").read_text().splitlines():
        record = json.loads(line)
        key = digest({"source": record["source_hash"], "fit": record})
        name = "fits/" + key + ".json"
        if name not in expected or name in seen:
            raise ValueError("unexpected or duplicate canonical fit")
        seen.add(name)
        data = json.dumps(record, sort_keys=True, allow_nan=False) + "\n"
        path = root / name
        if path.exists():
            if path.read_text() != data:
                raise ValueError("existing fit differs")
        else:
            with path.open("x") as f:
                f.write(data)
        if (
            file_digest(path) != manifest[name]["sha256"]
            or path.stat().st_size != manifest[name]["bytes"]
        ):
            raise ValueError("restored fit hash/size mismatch")
    if seen != expected:
        raise ValueError("missing canonical fit")
    return {"restored_or_verified_fits": len(seen), "sha256_and_size": "all_match"}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    args = p.parse_args()
    print(json.dumps(restore(args.root), sort_keys=True))
