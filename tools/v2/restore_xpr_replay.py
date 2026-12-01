"""Re-execute saved commands and compare complete chains, states and order lifecycle."""

import argparse
import gzip
import json
from pathlib import Path

from trading_agents.v2.provenance import digest
from trading_agents.v2.cross_asset.xpr.allocation import ResearchEngine


def restore(path):
    with gzip.open(path, "rt") as handle:
        bundle = json.load(handle)
    engine = ResearchEngine(**bundle["init"])
    for row in bundle["actions"]:
        engine.act(row["command"])
        if engine.actions[-1] != row:
            raise ValueError("command/state/hash chain differs")
    if (
        engine.account.state() != bundle["final_account_state"]
        or engine.actions[-1]["chain"] != bundle["final_chain"]
    ):
        raise ValueError("final account mismatch")
    if digest(engine.orders) != digest(bundle["orders"]):
        raise ValueError("order lifecycle mismatch")
    return {
        "file": path.name,
        "actions": len(engine.actions),
        "chain": bundle["final_chain"],
        "equity": str(engine.account.equity),
        "internal_error": str(engine.account.max_error),
        "status": "exact",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    result = [restore(p) for p in sorted(args.directory.glob("*.json.gz"))]
    with args.receipt.open("x") as handle:
        json.dump(result, handle, indent=2)
    print(
        json.dumps(
            {
                "restored_runs": len(result),
                "states": sum(r["actions"] for r in result),
                "status": "exact",
            }
        )
    )
