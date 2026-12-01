"""Hash-pinned native-only inventory; no performance calculations."""

from pathlib import Path
import collections
import csv
import datetime as dt
import hashlib
import io
import json
import zipfile

base = Path(__file__).parent
inventory = [
    x for x in json.loads((base / "cache_inventory.json").read_text()) if x["eligible"]
]
ledger = json.loads(Path(".evidence/xv/requests.json").read_text())
receipts = {r["name"]: r for r in ledger["requests"]}
for r in ledger["requests"]:
    if r["status"] != "success" or r["name"].endswith(".CHECKSUM"):
        continue
    path = Path(".evidence/xv/raw") / r["name"]
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == r["sha256"]
    checksum = receipts[r["name"] + ".CHECKSUM"]
    cp = path.with_name(path.name + ".CHECKSUM")
    assert hashlib.sha256(cp.read_bytes()).hexdigest() == checksum["sha256"]
    expected, name = cp.read_text().strip().split()
    assert expected == r["sha256"] and name == r["name"]
    inventory.append(
        {
            "path": str(path),
            "symbol": r["symbol"],
            "sha256": r["sha256"],
            "bytes": r["bytes"],
            "received_at": r["received_at"],
            "url": r["url"],
            "eligible": True,
        }
    )
seen = set()
totals = collections.defaultdict(list)
zeros = collections.Counter()
sources = []
for r in inventory:
    assert r["path"] not in seen
    seen.add(r["path"])
    p = Path(r["path"])
    assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
    with zipfile.ZipFile(p) as z:
        assert (
            len(z.namelist()) == 1
            and z.testzip() is None
            and z.infolist()[0].file_size < 10000000
        )
        rows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
    if not rows[0][0].isdigit():
        rows = rows[1:]
    ts = []
    for row in rows:
        assert len(row) == 12
        t = int(row[0])
        assert int(row[6]) == t + 3599999 and t % 3600000 == 0
        prices = [float(row[i]) for i in (1, 2, 3, 4)]
        assert all(__import__("math").isfinite(v) and v > 0 for v in prices)
        assert (
            prices[2]
            <= min(prices[0], prices[3])
            <= max(prices[0], prices[3])
            <= prices[1]
        )
        assert 0 <= float(row[9]) <= float(row[5]) and 0 <= float(row[10]) <= float(
            row[7]
        )
        ts.append(t)
        zeros[r["symbol"]] += int(float(row[5]) == 0 or int(row[8]) == 0)
    assert len(ts) == len(set(ts)) and ts == sorted(ts)
    totals[r["symbol"]] += ts
    sources.append(
        {
            **r,
            "rows": len(rows),
            "first_open_ms": ts[0],
            "last_close_ms": ts[-1] + 3599999,
        }
    )
coverage = {}
for sym, ts in totals.items():
    ts.sort()
    assert len(ts) == len(set(ts)), ("duplicate hours", sym)
    coverage[sym] = {
        "bars": len(ts),
        "first_utc": dt.datetime.fromtimestamp(
            ts[0] / 1000, dt.timezone.utc
        ).isoformat(),
        "last_utc": dt.datetime.fromtimestamp(
            (ts[-1] + 3599999) / 1000, dt.timezone.utc
        ).isoformat(),
        "gaps": int((ts[-1] - ts[0]) / 3600000 + 1) - len(ts),
        "zero_volume_or_trades": zeros[sym],
    }
(base / "sources.json").write_text(json.dumps(sources, indent=2) + "\n")
summary = {
    "coverage": coverage,
    "requests": len(ledger["requests"]),
    "bytes": sum(r["bytes"] for r in ledger["requests"]),
    "usd": 0,
    "phases": ledger["phases"],
    "source_objects": len(sources),
    "total_bars": sum(v["bars"] for v in coverage.values()),
}
(base / "coverage.json").write_text(json.dumps(summary, indent=2) + "\n")
(base / "receipts.json").write_bytes(Path(".evidence/xv/requests.json").read_bytes())
print(json.dumps(summary))
