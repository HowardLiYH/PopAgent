"""Bounded deterministic ingress and single-writer atomic checkpoints."""

import fcntl
from copy import deepcopy
import heapq
import json
import os
import shutil
from pathlib import Path

from ..provenance import canonical, digest

PRIORITY = {
    "valuation": 0,
    "feature": 1,
    "forecast": 2,
    "proxy_settlement": 3,
    "verified_settlement": 3,
    "decision": 4,
    "print": 5,
    "outcome": 6,
    "expiry": 7,
    "rollback": 8,
}


def event_key(event):
    if (
        type(event.get("known_ms")) is not int
        or event["known_ms"] < 0
        or not isinstance(event.get("id"), str)
        or not event["id"]
        or not isinstance(event.get("namespace"), str)
        or not event["namespace"]
        or ":" in event["namespace"]
    ):
        raise ValueError("invalid event identity/clock")
    return (event["known_ms"], PRIORITY[event["kind"]], event["namespace"], event["id"])


class BoundedQueue:
    def __init__(self, capacity=64):
        if capacity < 1:
            raise ValueError("positive queue capacity required")
        self.capacity = capacity
        self.heap = []
        self.seen = {}
        self.watermark = None
        self.high_water = 0
        self.rejected = 0

    def put(self, event):
        key = event_key(event)
        identity = (event["namespace"], event["id"])
        fingerprint = digest(event)
        if identity in self.seen:
            if self.seen[identity] != fingerprint:
                raise ValueError("conflicting queued identity")
            return False
        if self.watermark is not None and key <= self.watermark:
            self.rejected += 1
            raise ValueError("late event after committed watermark")
        if len(self.heap) >= self.capacity:
            self.rejected += 1
            raise BufferError("backpressure: caller retains unaccepted event")
        heapq.heappush(self.heap, (key, deepcopy(event)))
        self.seen[identity] = fingerprint
        self.high_water = max(self.high_water, len(self.heap))
        return True

    def drain(self, consumer, through_ms):
        count = 0
        while self.heap and self.heap[0][0][0] <= through_ms:
            key, event = self.heap[0]
            consumer(event)  # failed commit leaves item pending, no silent loss
            heapq.heappop(self.heap)
            self.seen.pop((event["namespace"], event["id"]))
            self.watermark = key
            count += 1
        return count


class AtomicStore:
    def __init__(self, path, max_bytes=16000000):
        self.path = Path(path)
        self.max_bytes = max_bytes
        self.bytes_written = 0
        if any(p.is_symlink() for p in (self.path, *self.path.parents)):
            raise ValueError("unsafe checkpoint path")
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def read(self):
        if not self.path.exists():
            return None
        if self.path.stat().st_size > self.max_bytes:
            raise ValueError("checkpoint cap")
        r = json.loads(self.path.read_text())
        if r.get("schema") != 1 or digest(r["state"]) != r["hash"]:
            raise ValueError("checkpoint version/hash mismatch")
        return r

    def write(self, state, expected_hash=None, interrupt=False):
        if shutil.disk_usage(self.path.parent).free < 6000000000 + self.max_bytes:
            raise BufferError("preserve6GB disk headroom; no commit")
        body = {"schema": 1, "state": state, "hash": digest(state)}
        raw = (canonical(body) + "\n").encode()
        if len(raw) > self.max_bytes:
            raise BufferError("durable state cap; no commit")
        with self.path.with_suffix(self.path.suffix + ".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            old = self.read()
            if (old["hash"] if old else None) != expected_hash:
                raise ValueError("stale checkpoint writer")
            temporary = self.path.with_name(self.path.name + ".pending-" + body["hash"])
            with temporary.open("xb") as f:
                f.write(raw if not interrupt else raw[: len(raw) // 2])
                self.bytes_written += len(raw) if not interrupt else len(raw) // 2
                f.flush()
                os.fsync(f.fileno())
            if interrupt:
                raise InterruptedError(
                    "injected interrupted write; prior checkpoint retained"
                )
            os.replace(temporary, self.path)
            fd = os.open(self.path.parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        return body["hash"]
