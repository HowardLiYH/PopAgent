"""Run complete bounded synthetic account fixtures and save repeat/restore evidence."""

import json
from pathlib import Path
import subprocess
import time

from trading_agents.v2.provenance import canonical
from trading_agents.v2.cross_asset.xpr.fixtures import (
    synthetic_replay,
    independent_equity_states,
)
from trading_agents.v2.cross_asset.xpr.risk import file_hash


def main():
    start = time.monotonic()
    output = Path(".evidence/xpr-engineering-001")
    output.mkdir(parents=True, exist_ok=False)
    artifact = Path("artifacts/v2/xpr-engineering-001")
    artifact.mkdir(parents=True, exist_ok=False)
    rows = []
    for n in (1, 3, 5, 13):
        for mode in ("native_trade_proxy", "verified_funding_trade_valuation"):
            for cash in (False, True):
                engine, states, row = synthetic_replay(n, mode, cash)
                row["external_reference_error"] = independent_equity_states(
                    engine, states
                )
                repeated, _, _ = synthetic_replay(n, mode, cash)
                assert repeated.checkpoint() == engine.checkpoint()
                row["repeated"] = "exact"
                name = f"{n}-{mode}-{cash}"
                (output / (name + ".json")).write_text(
                    canonical({"checkpoint": engine.checkpoint(), "states": states})
                    + "\n"
                )
                row["file"] = name + ".json"
                row["sha256"] = file_hash(output / row["file"])
                rows.append(row)
    result = {
        "run_id": "xpr-engineering-001",
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "config_sha256": file_hash("configs/v2/xpr_frozen.json"),
        "seconds": time.monotonic() - start,
        "new_market_requests": 0,
        "usd": 0,
        "cases": rows,
        "files_bytes": sum(p.stat().st_size for p in output.glob("*")),
    }
    (artifact / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}, indent=2))
    print(
        "Cases",
        len(rows),
        "states",
        sum(x["states"] for x in rows),
        "max discrepancy",
        max(float(x["external_reference_error"]) for x in rows),
    )


if __name__ == "__main__":
    main()
