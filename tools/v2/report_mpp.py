"""Reconstruct MPP comparisons/planning from compact public seed summaries."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.v2.run_mpp import analyze, planning  # noqa: E402
from trading_agents.v2.provenance import digest  # noqa: E402


def reproduce(directory):
    manifest = json.loads((directory / "manifest.json").read_text())
    rows = [
        row
        for family in manifest["families"]
        for row in json.loads((directory / (family + ".json")).read_text())
    ]
    analysis = analyze(rows, manifest["phase"])
    if analysis != json.loads((directory / "analysis.json").read_text()):
        raise ValueError("analysis reconstruction mismatch")
    result = {
        "analysis_matches": True,
        "analysis_digest": digest(analysis),
        "cases": len(rows),
    }
    if manifest["phase"] == "design":
        plan = planning(rows)
        if plan != json.loads((directory / "planning.json").read_text()):
            raise ValueError("planning reconstruction mismatch")
        result.update(
            planning_matches=True, planning_digest=digest(plan), gate=plan["gate"]
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(reproduce(args.directory), indent=2))
