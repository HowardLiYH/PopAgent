"""Manual local fixture demo only by default; installs no schedule and calls no network."""

import argparse
from copy import deepcopy
import json
import time
from datetime import datetime
from pathlib import Path

from trading_agents.v2.cross_asset.panel import DELAY
from trading_agents.v2.cross_asset.xpr.forward import ForecastLog, synthetic_slot


def demo(output):
    if output.exists():
        raise ValueError("exclusive synthetic demo file required")
    log = ForecastLog(output, enabled=True, synthetic=True)
    slot = synthetic_slot()
    start = slot["target_start_ms"]
    log.slot(slot, start - 60000)
    assert not log.slot(slot, start - 60000)
    missed = deepcopy(slot)
    missed["slot_id"] = "synthetic-late"
    log.slot(missed, start + 1)
    log = ForecastLog(output, enabled=True, synthetic=True)
    log.outcome(
        slot["slot_id"],
        0.0012,
        slot["target_end_ms"] + DELAY,
        slot["target_end_ms"] + DELAY + 1,
        "c" * 64,
    )
    assert not log.outcome(
        slot["slot_id"],
        0.0012,
        slot["target_end_ms"] + DELAY,
        slot["target_end_ms"] + DELAY + 2,
        "c" * 64,
    )
    rows = ForecastLog(output).records()
    return {
        "records": len(rows),
        "kinds": [r["record"]["kind"] for r in rows],
        "chain": rows[-1]["hash"],
        "default_enabled": False,
        "network_calls": 0,
        "scheduled_tasks_created": 0,
        "actual_forecasts": 0,
        "synthetic_date": "2026-12-05",
        "restore": "hash chain validated",
        "outcomes_scored_once": 1,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--synthetic-demo", action="store_true")
    p.add_argument("--record-slot", type=Path)
    p.add_argument("--enable-manual", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if args.synthetic_demo:
        if args.record_slot or args.enable_manual:
            p.error("synthetic and actual modes cannot mix")
        print(json.dumps(demo(args.output), indent=2))
    elif args.record_slot and args.enable_manual:
        slot = json.loads(args.record_slot.read_text())
        reservation = json.loads(
            Path("configs/v2/experiments/confirmation_reservation.json").read_text()
        )
        low = int(
            datetime.fromisoformat(
                reservation["start_utc"].replace("Z", "+00:00")
            ).timestamp()
            * 1000
        )
        high = int(
            datetime.fromisoformat(
                reservation["end_utc_exclusive"].replace("Z", "+00:00")
            ).timestamp()
            * 1000
        )
        if slot["target_start_ms"] < high and slot["target_end_ms"] > low:
            p.error("reserved target interval remains locked")
        log = ForecastLog(args.output, enabled=True, synthetic=False)
        appended = log.slot(slot, time.time_ns() // 1000000)
        print(
            json.dumps(
                {
                    "appended": appended,
                    "network_calls": 0,
                    "scheduled": False,
                    "evaluation": "locked",
                }
            )
        )
    else:
        p.error(
            "disabled: use synthetic demo; actual manual recording requires future activation approval and explicit flag"
        )
