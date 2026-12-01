"""Read-only aggregate observation of the independently running HL collector."""

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import time


def summarize(heartbeats, groups, peak, host, protocol):
    if len(heartbeats) < 2:
        raise ValueError("insufficient observed heartbeat history")
    first, last = heartbeats[0], heartbeats[-1]
    seconds = (last["time"] - first["time"]) / 1000
    if seconds <= 0:
        raise ValueError("nonpositive observation window")
    change = last["local_bytes"] - first["local_bytes"]
    gaps = [(b["time"] - a["time"]) / 1000 for a, b in zip(heartbeats, heartbeats[1:])]
    return dict(
        first_heartbeat_ms=first["time"],
        last_heartbeat_ms=last["time"],
        observed_window_hours=seconds / 3600,
        heartbeats=len(heartbeats),
        first_local_bytes=first["local_bytes"],
        last_local_bytes=last["local_bytes"],
        endpoint_growth_bytes=change,
        endpoint_growth_bytes_per_day=change * 86400 / seconds,
        longest_heartbeat_gap_seconds=max(gaps),
        heartbeat_gaps_over_120_seconds=sum(g > 120 for g in gaps),
        peak_unique_trade_records_per_event_second=peak,
        record_groups=groups,
        host=host,
        collector_budget=protocol["budget"],
        retention=protocol["flow"]["raw_retention"],
        rights="Existing collector permission only; no new collection or redistribution entitlement inferred",
        reliability="Wall-time observation span and since-boot time include sleep/outages; not continuous awake/network uptime",
        forecasts_or_orders_enabled=False,
        source="read-only SQLite transaction; numeric aggregate records only",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", type=Path, required=True)
    parser.add_argument(
        "--output", type=Path, default=Path(".evidence/ra-collector-001")
    )
    parser.add_argument("--host", type=Path, required=True)
    args = parser.parse_args()
    envelope = json.loads(Path("configs/v2/ra_envelope.json").read_text())
    if shutil.disk_usage(".").free - 1_000_000 < envelope["minimum_free_disk_bytes"]:
        raise BufferError("collector audit output reservation exceeds free reserve")
    lock = json.loads((args.pilot / "source_lock.json").read_text())
    for file, sha in lock.items():
        if hashlib.sha256((args.pilot / file).read_bytes()).hexdigest() != sha:
            raise ValueError("collector source lock changed: " + file)
    protocol = json.loads((args.pilot / "protocol.json").read_text())
    start = time.monotonic()
    connection = sqlite3.connect(
        (args.pilot / "state/observations.sqlite").as_uri() + "?mode=ro",
        uri=True,
        timeout=2,
    )
    connection.execute("PRAGMA query_only=ON")
    connection.set_progress_handler(lambda: int(time.monotonic() - start > 30), 100000)
    connection.execute("BEGIN")
    try:
        cutoff = connection.execute("select max(seq) from events").fetchone()[0]
        heartbeats = []
        for t, payload in connection.execute(
            "select time,payload from events where kind='collector_heartbeat' and seq<=? order by time,seq",
            (cutoff,),
        ):
            p = json.loads(payload)
            heartbeats.append(
                dict(
                    time=t,
                    local_bytes=int(p["local_bytes"]),
                    unique_trades_added=int(p.get("unique_trades_added", 0)),
                    reconnects=int(p.get("reconnects", 0)),
                )
            )
        groups = [
            dict(
                zip(
                    [
                        "kind",
                        "coin",
                        "rows",
                        "first_event_ms",
                        "last_event_ms",
                        "first_received_ms",
                        "last_received_ms",
                    ],
                    row,
                )
            )
            for row in connection.execute(
                "select kind,coin,count(*),min(time),max(time),min(received),max(received) from records group by kind,coin"
            )
        ]
        peak = connection.execute(
            "select max(n) from (select count(*) n from records where kind='trade' group by cast(time/1000 as integer))"
        ).fetchone()[0]
        events = dict(
            connection.execute(
                "select kind,count(*) from events where seq<=? group by kind", (cutoff,)
            )
        )
    finally:
        connection.rollback()
        connection.close()
    host = json.loads(args.host.read_text())
    host.update(
        platform=platform.platform(),
        logical_cpus=os.cpu_count(),
        observed_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        wall_seconds_since_boot=time.time() - host["boot_epoch_seconds"],
    )
    frozen = dict(
        heartbeats=heartbeats,
        groups=groups,
        peak=peak,
        host=host,
        protocol=protocol,
        source_lock=lock,
        max_event_seq=cutoff,
        event_counts=events,
    )
    report = summarize(heartbeats, groups, peak, host, protocol)
    report.update(
        event_counts=events,
        source_lock_verified=True,
        max_event_seq=cutoff,
        seconds=time.monotonic() - start,
        disk_free_bytes=shutil.disk_usage(".").free,
    )
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "frozen.json").write_text(json.dumps(frozen, sort_keys=True) + "\n")
    report["frozen_input_sha256"] = hashlib.sha256(
        (args.output / "frozen.json").read_bytes()
    ).hexdigest()
    (args.output / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
