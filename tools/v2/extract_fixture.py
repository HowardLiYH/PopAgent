"""Extract a bounded engineering sample from existing HL SQLite; no requests."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.contracts import (  # noqa: E402
    EventClock,
    InstrumentKey,
    InstrumentMetadata,
    MarketEvent,
    PerpContext,
    Trade,
)
from trading_agents.v2.config import Artifact, RunManifest  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import canonical, digest, file_digest, publish  # noqa: E402


def extract(source, output, revision):
    source = Path(source)
    output = Path(output)
    if output.exists():
        raise ValueError("new fixture directory required")
    db = sqlite3.connect(
        "file:" + str(source / "observations.sqlite") + "?mode=ro", uri=True
    )
    db.row_factory = sqlite3.Row
    db.execute("BEGIN")
    coverage = [
        dict(r)
        for r in db.execute(
            "select kind,coin,count(*) as count,min(time) as start_ms,max(time) as end_ms,min(received) as first_received_ms,max(received) as last_received_ms from records group by kind,coin"
        )
    ]
    contexts = list(
        db.execute(
            "select * from records where kind='context' and coin='BTC' order by time limit 130"
        )
    )
    if len(contexts) < 100:
        raise ValueError("insufficient engineering sample")
    selected = contexts[::12]
    rows = []
    for row in selected:
        rows.append(dict(row))
        rows.extend(
            dict(r)
            for r in db.execute(
                "select * from records where kind='trade' and coin='BTC' and time>? and received>? order by received,key limit 5",
                (row["time"] + 2, row["received"] + 2),
            )
        )
    unique = {(r["kind"], r["coin"], r["key"]): r for r in rows}
    rows = sorted(unique.values(), key=lambda r: (r["received"], r["time"], r["key"]))
    raw_meta = None
    for row in db.execute("select payload from events where kind='http' order by seq"):
        receipt = json.loads(row[0])
        if receipt.get("request", {}).get("type") == "metaAndAssetCtxs":
            raw = (source / "raw" / (receipt["body_sha256"] + ".json")).read_bytes()
            if hashlib.sha256(raw).hexdigest() != receipt["body_sha256"]:
                raise ValueError("raw metadata corrupt")
            meta = json.loads(raw)
            raw_meta = {
                "receipt": receipt,
                "BTC": next(v for v in meta[0]["universe"] if v["name"] == "BTC"),
            }
            break
    if raw_meta is None:
        raise ValueError("metadata receipt missing")
    audit_samples = {
        kind: [
            dict(r)
            for r in db.execute(
                "select * from records where kind=? and coin=? order by time limit 2",
                (kind, "BTC"),
            )
        ]
        for kind in ("candle", "funding")
    }
    db.close()
    instrument = InstrumentKey(
        venue="hyperliquid",
        market="linear_perpetual",
        instrument_id="BTC",
        underlying="BTC",
        quote_currency="USD",
        settlement_currency="USDC",
    )
    metadata = InstrumentMetadata(
        instrument=instrument,
        version="engineering-conservative-1",
        effective_ms=raw_meta["receipt"]["received"],
        available_ms=raw_meta["receipt"]["received"],
        tick_size="1",
        quantity_step="0.00001",
        min_quantity="0.00001",
        min_notional="10",
        max_leverage=1,
        maintenance_fraction=0.05,
        provenance="cached meta; conservative engineering tick/margin/minimum, not full venue rules",
    )
    events = []
    for row in rows:
        raw = json.loads(row["payload"])
        if row["hash"] != digest(
            [row["kind"], row["coin"], row["key"], row["time"], row["received"], raw]
        ):
            raise ValueError("raw receipt checksum mismatch")
        if row["kind"] == "context":
            c = raw["ctx"]
            payload = PerpContext(
                mark_price=c["markPx"],
                oracle_price=c["oraclePx"],
                open_interest_base=c["openInterest"],
                predicted_funding_rate=c["funding"],
            )
            flags = ("source_event_time_unknown",)
        else:
            if raw["side"] not in ("B", "A"):
                raise ValueError("unknown trade side")
            payload = Trade(
                trade_id=str(raw["tid"]),
                side="BUY" if raw["side"] == "B" else "SELL",
                price=raw["px"],
                quantity_base=raw["sz"],
            )
            flags = ()
        events.append(
            MarketEvent(
                event_id=row["hash"],
                instrument=instrument,
                clock=EventClock(
                    event_ms=row["time"],
                    available_ms=row["received"],
                    received_ms=row["received"],
                    availability_basis="observed",
                ),
                source="cached-hyperliquid-public",
                metadata_version=metadata.version,
                payload=payload,
                quality_flags=flags,
            )
        )
    output.mkdir(parents=True)
    (output / "events.jsonl").write_text("".join(canonical(e) + "\n" for e in events))
    publish(output, "metadata.json", metadata)
    publish(output, "raw_receipts.json", rows)
    publish(output, "audit_samples.json", audit_samples)
    publish(output, "metadata_receipt.json", raw_meta)
    publish(
        output,
        "coverage.json",
        {
            "snapshot_kind": "read-only SQLite transaction",
            "coverage": coverage,
            "selected_events": len(events),
            "sampling": "every twelfth of first 130 BTC contexts plus next five trades; deliberately sparse",
            "financial_claims": False,
            "funding_settlement": "unavailable: historical rates lack exact settlement oracle",
            "historical_candles": "trade prices; not mark-return labels",
        },
    )
    files = tuple(
        Artifact(path=p.name, sha256=file_digest(p), size_bytes=p.stat().st_size)
        for p in sorted(output.iterdir())
    )
    source_hash = digest(
        {
            str(p.relative_to(ROOT)): file_digest(p)
            for directory in ("trading_agents/v2", "tools/v2")
            for p in sorted((ROOT / directory).glob("*.py"))
        }
    )
    manifest = RunManifest(
        run_id="v2-hl-cached-fixture-20261130",
        config_sha256=digest({"contexts": 130, "stride": 12, "trades": 5}),
        source_revision=revision,
        source_tree_sha256=source_hash,
        dependency_versions=(
            "python=" + platform.python_version(),
            "sqlite=" + sqlite3.sqlite_version,
        ),
        seed=20261130,
        ordering="received,event,source,event_id/strict-before",
        availability_basis="observed",
        dataset=files,
        artifacts=(),
        limitations=(
            "Sparse engineering sample; not a continuous tradable feed",
            "Context event time is local receipt; exchange timestamp unavailable",
            "No historical funding settlement oracle",
            "Conservative metadata assumptions; no venue-equivalence",
            "Public numeric sample; broader redistribution rights unverified",
        ),
    )
    publish(output, "manifest.json", manifest)
    return {
        "events": len(events),
        "fixture": str(output),
        "manifest_sha256": file_digest(output / "manifest.json"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        print(json.dumps(extract(args.source, args.output, args.revision), indent=2))
