"""Unit-preserving native flow and quote features; no signal promotion."""

import csv
import hashlib
import io
import math
from pathlib import Path
import zipfile

HOUR = 3600000


def read_flow(source):
    path = Path(source["path"])
    if hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
        raise ValueError("changed pinned flow source")
    with zipfile.ZipFile(path) as z:
        if len(z.namelist()) != 1 or z.infolist()[0].file_size > 10000000:
            raise ValueError("invalid archive")
        rows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
    result = []
    for r in rows:
        if not r[0].isdigit():
            continue
        if len(r) != 12:
            raise ValueError("native USD-M kline schema required")
        start, end = int(r[0]), int(r[6]) + 1
        volume, buy, trades = float(r[5]), float(r[9]), int(r[8])
        if (
            start % HOUR
            or end != start + HOUR
            or not all(map(math.isfinite, [volume, buy]))
            or not 0 <= buy <= volume
            or trades < 0
        ):
            raise ValueError("invalid flow timestamp/amount")
        result.append(
            dict(
                boundary=end,
                volume_base=volume,
                taker_buy_base=buy,
                trades=trades,
                source_hash=source["sha256"],
                received_at=source["received_at"],
            )
        )
    return result


def flow_window(bars, origin):
    required = range(origin - 24 * HOUR, origin, HOUR)
    if any(t not in bars for t in required):
        return None
    rows = [bars[t] for t in required]
    if any(r["volume_base"] <= 0 or r["trades"] <= 0 for r in rows):
        return None
    volume = sum(r["volume_base"] for r in rows)
    signed = 2 * sum(r["taker_buy_base"] for r in rows) / volume - 1
    return dict(
        signed_taker_imbalance=signed,
        flow_feature=abs(signed),
        info_available_ms=origin - HOUR + 300000,
        flow_first_boundary=origin - 24 * HOUR,
        flow_last_boundary=origin - HOUR,
        flow_bars=24,
    )


def book_features(bids, asks):
    """Price and base-quantity L2 levels only; aggregate percentage bands cannot call this."""
    for side in [bids, asks]:
        if (
            not side
            or len({p for p, q in side}) != len(side)
            or any(not math.isfinite(p + q) or p <= 0 or q <= 0 for p, q in side)
        ):
            raise ValueError("invalid L2 levels")
    bid, bq = max(bids)
    ask, aq = min(asks)
    if bid >= ask:
        raise ValueError("crossed or locked quote")
    return {
        "mid": (ask + bid) / 2,
        "spread": ask - bid,
        "microprice": (ask * bq + bid * aq) / (bq + aq),
        "depth_imbalance": (sum(q for p, q in bids) - sum(q for p, q in asks))
        / (sum(q for p, q in bids) + sum(q for p, q in asks)),
    }
