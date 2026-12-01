"""Pinned native prices and full-identity funding records; no network calls."""

import csv
from dataclasses import dataclass
from decimal import Decimal
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from ...provenance import digest
from ..panel import HOUR, DELAY
from .risk import file_hash


@dataclass(frozen=True)
class FundingRecord:
    symbol: str
    effective_ms: int
    rate: str
    reference: str | None
    classification: str
    interval_hours: int | None
    source_hash: str
    source_path: str
    source_row: int
    source_event_id: str
    receipt_ms: int
    availability_basis: str = "retrospective_effective_plus5min_assumption"

    def __post_init__(self):
        if self.effective_ms < 0 or not Decimal(self.rate).is_finite():
            raise ValueError("invalid funding time/rate")
        if self.reference is not None and (
            not Decimal(self.reference).is_finite() or Decimal(self.reference) <= 0
        ):
            raise ValueError("invalid actual reference")
        if len(self.source_hash) != 64 or not self.source_event_id:
            raise ValueError("source identity required")


def zip_rows(path):
    with zipfile.ZipFile(path) as z:
        if len(z.namelist()) != 1 or z.infolist()[0].file_size > 10000000:
            raise ValueError("invalid source archive")
        return list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))))


class NativePrices:
    def __init__(self, sources, instruments):
        rows = []
        for source in sources:
            if file_hash(source["path"]) != source["sha256"]:
                raise ValueError("changed pinned price input")
            symbol = source["symbol"]
            meta = instruments[symbol]
            launch = meta.get("launch_ms")
            latest = (
                launch + (meta.get("launch_uncertainty_seconds") or 0) * 1000
                if launch
                else None
            )
            with zipfile.ZipFile(source["path"]) as z:
                if len(z.namelist()) != 1 or z.infolist()[0].file_size > 10000000:
                    raise ValueError("invalid prices ZIP")
                csvrows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
            for row in csvrows:
                if not row[0].isdigit():
                    continue
                start = int(row[0])
                boundary = int(row[6]) + 1
                if start % HOUR or boundary != start + HOUR:
                    raise ValueError("invalid hourly timestamps")
                active = Decimal(row[5]) > 0 and int(row[8]) > 0
                valid = active and (latest is None or boundary > latest)
                valid_open = active and (latest is None or start >= latest)
                if Decimal(row[1]) <= 0 or Decimal(row[4]) <= 0:
                    raise ValueError("invalid native price")
                rows.append(
                    (
                        symbol,
                        start,
                        boundary,
                        row[1],
                        row[4],
                        valid,
                        valid_open,
                        source["sha256"],
                    )
                )
        self.frame = pd.DataFrame(
            rows,
            columns=[
                "symbol",
                "open_ms",
                "boundary_ms",
                "open",
                "close",
                "valid",
                "valid_open",
                "source_hash",
            ],
        )
        if self.frame.duplicated(["symbol", "open_ms"]).any():
            raise ValueError("ambiguous native price version")
        self.groups = {
            s: g.set_index("boundary_ms").sort_index()
            for s, g in self.frame.groupby("symbol")
        }
        self.opens = {
            (r.symbol, int(r.open_ms)): r.open
            for r in self.frame.itertuples()
            if r.valid_open
        }
        self.closes = {
            (r.symbol, int(r.boundary_ms)): r.close
            for r in self.frame.itertuples()
            if r.valid
        }
        self.valid_times = {
            s: g[g.valid].index.to_numpy() for s, g in self.groups.items()
        }

    def close(self, symbol, boundary):
        return self.closes.get((symbol, boundary))

    def open(self, symbol, time):
        return self.opens.get((symbol, time))

    def funding_proxy(self, symbol, effective):
        times = self.valid_times[symbol]
        k = np.searchsorted(times, effective - DELAY, side="left") - 1
        if k < 0:
            return None
        t = int(times[k])
        # Missing hour cannot silently become an arbitrarily stale proxy.
        if effective - t > HOUR + DELAY:
            return None
        return t, self.closes[symbol, t]


def funding_records(plan, request_ledger):
    records = []
    objects = []
    for spec in plan["reuse_crypto"]:
        path = Path(spec["path"])
        if file_hash(path) != spec["sha256"]:
            raise ValueError("changed crypto receipt")
        payload = json.loads(path.read_text())
        symbol = payload["parameters"]["symbol"]
        if symbol not in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
            raise ValueError("unexpected crypto source")
        for i, row in enumerate(payload["response"]):
            if row["symbol"] != symbol:
                raise ValueError("funding instrument mismatch")
            records.append(
                FundingRecord(
                    symbol,
                    int(row["fundingTime"]),
                    row["fundingRate"],
                    row.get("markPrice"),
                    row.get("rateType", "UNKNOWN"),
                    8,
                    spec["sha256"],
                    str(path),
                    i,
                    digest((symbol, row["fundingTime"], spec["sha256"], i)),
                    int(payload["received_ms"]),
                )
            )
        objects.append(
            {
                "symbol": symbol,
                "path": str(path),
                "sha256": spec["sha256"],
                "rows": len(payload["response"]),
                "kind": "existing_API_receipt",
            }
        )
    sources = []
    for spec in plan["reuse_xc"]:
        if "_checksum" in spec["path"]:
            continue
        checksum = next(
            x
            for x in plan["reuse_xc"]
            if x["symbol"] == spec["symbol"] and "_checksum" in x["path"]
        )
        old_ledger = json.loads(
            Path("artifacts/v2/xc-history-001/request_receipts.json").read_text()
        )
        receipt_row = next(
            r for r in old_ledger["requests"] if r["sha256"] == spec["sha256"]
        )
        receipt = int(pd.Timestamp(receipt_row["received_at"]).timestamp() * 1000)
        sources.append((spec, checksum, receipt))
    reqs = {r["name"]: r for r in request_ledger["requests"]}
    for row in request_ledger["requests"]:
        if row["name"].endswith(".CHECKSUM") or row["status"] != "success":
            continue
        check = reqs.get(row["name"] + ".CHECKSUM")
        if not check or check["status"] != "success":
            continue
        spec = {**row, "path": str(Path(".evidence/xpr-funding-001") / row["name"])}
        checksum = {
            **check,
            "path": str(Path(".evidence/xpr-funding-001") / check["name"]),
        }
        receipt = int(pd.Timestamp(row["received_at"]).timestamp() * 1000)
        sources.append((spec, checksum, receipt))
    for source, check, receipt in sources:
        if (
            file_hash(source["path"]) != source["sha256"]
            or file_hash(check["path"]) != check["sha256"]
        ):
            raise ValueError("funding object hash mismatch")
        if Path(check["path"]).read_text().split()[0] != source["sha256"]:
            raise ValueError("provider checksum mismatch")
        rows = zip_rows(source["path"])
        for i, row in enumerate(rows):
            records.append(
                FundingRecord(
                    source["symbol"],
                    int(row["calc_time"]),
                    row["last_funding_rate"],
                    None,
                    "UNKNOWN",
                    int(row["funding_interval_hours"]),
                    source["sha256"],
                    source["path"],
                    i,
                    digest((source["symbol"], row["calc_time"], source["sha256"], i)),
                    receipt,
                )
            )
        objects.append(
            {
                "symbol": source["symbol"],
                "path": source["path"],
                "sha256": source["sha256"],
                "rows": len(rows),
                "kind": "native_archive_checksum",
            }
        )
    keys = {}
    for r in records:
        key = (r.symbol, r.effective_ms)
        if key in keys:
            raise ValueError(
                "duplicate/conflicting effective funding records; resolve source versions"
            )
        keys[key] = r
    return sorted(
        records, key=lambda r: (r.effective_ms, r.symbol, r.source_event_id)
    ), objects


def funding_coverage(records, symbols, start, end):
    """Nominal ordinary 00/08/16 coverage diagnostic, raw timestamps unchanged.

    Not a test for completeness of unknown exceptional corporate events.
    """
    result = {}
    for symbol in symbols:
        rows = [
            r for r in records if r.symbol == symbol and start <= r.effective_ms < end
        ]
        hours = {r.effective_ms // HOUR * HOUR for r in rows}
        intervals = sorted(
            {r.interval_hours for r in rows if r.interval_hours is not None}
        )
        ordinary_hours = intervals[0] if len(intervals) == 1 else 8
        missing = [
            t for t in range(start, end, ordinary_hours * HOUR) if t not in hours
        ]
        ordered = sorted(rows, key=lambda r: r.effective_ms)
        stable_gaps = []
        for left, right in zip(ordered, ordered[1:]):
            interval = left.interval_hours
            if interval and interval == right.interval_hours:
                a, b = (
                    left.effective_ms // HOUR * HOUR,
                    right.effective_ms // HOUR * HOUR,
                )
                stable_gaps.extend(range(a + interval * HOUR, b, interval * HOUR))
        missing = sorted(set(missing + stable_gaps))
        counts = {
            t: sum(r.effective_ms // HOUR * HOUR == t for r in rows) for t in hours
        }
        result[symbol] = {
            "records": len(rows),
            "nominal_regular_interval_hours": ordinary_hours,
            "missing_nominal": missing,
            "eligible_suffix_start_ms": (
                (max(missing) // (24 * HOUR) + 1) * 24 * HOUR if missing else start
            ),
            "same_hour_extra_records": sum(v - 1 for v in counts.values()),
            "unknown_classification": sum(r.classification == "UNKNOWN" for r in rows),
            "missing_actual_reference": sum(r.reference is None for r in rows),
            "interval_hours": sorted(
                {r.interval_hours for r in rows if r.interval_hours is not None}
            ),
            "eligible_nominal_proxy": bool(rows) and not missing,
            "verified_funding_eligible": bool(rows)
            and not missing
            and all(
                r.reference is not None and r.classification == "Regular" for r in rows
            ),
            "exceptional_completeness": "unverified"
            if any(r.classification == "UNKNOWN" for r in rows)
            else "ordinary records only; no blanket venue claim",
        }
    return result
