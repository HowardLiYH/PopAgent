"""Validate growing frozen-paper exports without freezing their live status."""

import csv
import hashlib
import json


def digest(value):
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def verify_forward_exports(root, baseline):
    prefix = "pilots/free/forward/"
    base = root / prefix
    results = base / "results"
    for item in baseline:
        path = item["path"]
        if path.startswith(prefix + "results/daily/") or path in {
            prefix + "results/predictions.csv",
            prefix + "results/simulated_trades.csv",
        }:
            old_prefix = (root / path).read_bytes()[: item["bytes"]]
            if hashlib.sha256(old_prefix).hexdigest() != item["sha256"]:
                raise ValueError("published journal/CSV prefix changed")
    events = [
        json.loads(line)
        for p in sorted((results / "daily").glob("*.jsonl"))
        for line in p.read_text().splitlines()
    ]
    events.sort(key=lambda r: r["seq"])
    previous, ids = "0" * 64, set()
    for seq, row in enumerate(events, 1):
        if (
            row["seq"] != seq
            or row["previous_hash"] != previous
            or row["event_id"] in ids
        ):
            raise ValueError("journal ordering/identity failure")
        actual = digest(
            {
                k: row[k]
                for k in ("event_id", "kind", "recorded_at", "payload", "previous_hash")
            }
        )
        if actual != row["hash"]:
            raise ValueError("journal hash failure")
        previous = actual
        ids.add(row["event_id"])
    status = json.loads((results / "status.json").read_text())
    config = json.loads((base / "protocol.json").read_text())
    lock = json.loads((base / "source_lock.json").read_text())
    if status["protocol_hash"] != digest(config) or status[
        "source_lock_hash"
    ] != digest(lock):
        raise ValueError("checkpoint frozen identity changed")
    if (
        status["audit"]["events"] != len(events)
        or status["audit"]["head_hash"] != previous
    ):
        raise ValueError("checkpoint does not match journal")
    predictions = [r for r in events if r["kind"] == "prediction"]
    trades = [r for r in events if r["kind"] == "trade"]
    decisions = [r for r in events if r["kind"] == "decision"]
    if status["prediction_batches"] != len(predictions) or status[
        "simulated_fills"
    ] != len(trades):
        raise ValueError("checkpoint prediction/trade count")
    for label, state in (
        ("completed_decisions", "completed"),
        ("missed_decisions", "missed"),
    ):
        if status[label] != sum(r["payload"]["status"] == state for r in decisions):
            raise ValueError("checkpoint decision count")
    with (results / "predictions.csv").open() as handle:
        exported = list(csv.DictReader(handle))
    expected = {
        (r["hash"], symbol) for r in predictions for symbol in r["payload"]["assets"]
    }
    if (
        len(exported) != len(expected)
        or {(r["prediction_hash"], r["symbol"]) for r in exported} != expected
    ):
        raise ValueError("prediction export differs from journal")
    with (results / "simulated_trades.csv").open() as handle:
        exported = list(csv.DictReader(handle))
    expected = [
        (r["recorded_at"], r["payload"]["account"], r["payload"]["prediction_hash"])
        for r in trades
    ]
    if [
        (r["recorded_at"], r["account"], r["prediction_hash"]) for r in exported
    ] != expected:
        raise ValueError("trade export differs from journal")
    return {
        "events": len(events),
        "head_hash": previous,
        "old_prefixes_preserved": True,
    }
