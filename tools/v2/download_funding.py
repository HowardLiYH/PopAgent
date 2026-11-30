"""Bounded acquisition of settlement references for the already cached period."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.public_data import PublicDataClient, PublicReadPermission  # noqa: E402
from trading_agents.v2.provenance import publish, file_digest  # noqa: E402

SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")


def windows():
    starts = [
        datetime(y, m, 1, tzinfo=timezone.utc)
        for y in (2025, 2026)
        for m in range(1, 13)
        if (y, m) <= (2026, 11)
    ]
    return [
        (a.strftime("%Y-%m"), int(a.timestamp() * 1000), int(b.timestamp() * 1000) - 1)
        for a, b in zip(starts, starts[1:])
    ]


def validate(receipt, symbol, start, end):
    expected = {"symbol": symbol, "startTime": start, "endTime": end, "limit": 1000}
    if (
        receipt["endpoint"] != "/fapi/v1/fundingRate"
        or receipt["parameters"] != expected
    ):
        raise ValueError("receipt query mismatch")
    rows = receipt["response"]
    if not isinstance(rows, list) or not rows or len(rows) >= 1000:
        raise ValueError("missing or possibly truncated funding response")
    times = []
    for row in rows:
        ms = row["fundingTime"]
        rate, mark = Decimal(row["fundingRate"]), Decimal(row["markPrice"])
        if (
            row["symbol"] != symbol
            or type(ms) is not int
            or not start <= ms <= end
            or not rate.is_finite()
            or not mark.is_finite()
            or mark <= 0
            or row.get("rateType", "Regular") != "Regular"
        ):
            raise ValueError("unsupported or invalid funding record")
        times.append(ms)
    if times != sorted(set(times)):
        raise ValueError("funding timestamps must be unique and ascending")
    return rows


def download(output, permission, cafile=None):
    output.mkdir(parents=True, exist_ok=True)
    if (output / "manifest.json").exists():
        raise ValueError("completed acquisition is immutable")
    config = {
        "run_id": "binance-funding-history-001",
        "symbols": SYMBOLS,
        "windows": windows(),
        "expected_requests": 66,
        "max_requests_per_invocation": 66,
        "per_request_byte_cap": 5000000,
        "source_sha256": file_digest(Path(__file__)),
        "purpose": "settlement metadata for fixed cached historical period; no efficacy evaluation",
        "cost_usd": 0,
        "protocol_sha256": file_digest(
            ROOT / "docs/v2/FUNDING_ACQUISITION_PROTOCOL.md"
        ),
    }
    if (output / "config.json").exists():
        if json.loads((output / "config.json").read_text()) != json.loads(
            json.dumps(config)
        ):
            raise ValueError("acquisition configuration changed")
    else:
        publish(output, "config.json", config)
    client = PublicDataClient(
        PublicReadPermission(binance_allowed=permission),
        request_budget=66,
        cafile=cafile,
    )
    all_rows, receipt_hashes, requests = {}, {}, 0
    for symbol in SYMBOLS:
        rows = []
        for month, start, end in windows():
            name = symbol + "-" + month + ".json"
            path = output / name
            if path.exists():
                receipt = json.loads(path.read_text())
            else:
                receipt = client.get(
                    "/fapi/v1/fundingRate",
                    symbol=symbol,
                    startTime=start,
                    endTime=end,
                    limit=1000,
                )
                requests += 1
                validate(receipt, symbol, start, end)
                publish(output, name, receipt)
                time.sleep(1.0)
            rows.extend(validate(receipt, symbol, start, end))
            receipt_hashes[name] = file_digest(path)
            print(
                symbol + " " + month + ": " + str(len(receipt["response"])), flush=True
            )
        if len({r["fundingTime"] for r in rows}) != len(rows):
            raise ValueError("duplicate settlement across windows")
        all_rows[symbol] = rows
    # Reconcile the already published engineering week without replacing it.
    prior = {
        "BTCUSDT": "binance-funding-sample-20261130/btc-2025-01-funding.json",
        "ETHUSDT": "binance-joint-funding-20261130/eth-2025-01-funding.json",
        "SOLUSDT": "binance-joint-funding-20261130/sol-2025-01-funding.json",
    }
    summary = {}
    for symbol, rows in all_rows.items():
        old = json.loads((ROOT / "artifacts/v2" / prior[symbol]).read_text())[
            "response"
        ]
        index = {r["fundingTime"]: r for r in rows}
        for row in old:
            if any(
                index[row["fundingTime"]][key] != row[key]
                for key in ("symbol", "fundingRate", "markPrice")
            ):
                raise ValueError("previous engineering-week settlement changed")
        differences = [
            b["fundingTime"] - a["fundingTime"] for a, b in zip(rows, rows[1:])
        ]
        nominal = [(r["fundingTime"] + 1800000) // 3600000 for r in rows]
        gaps = [
            {"previous": a["fundingTime"], "next": b["fundingTime"], "hours": nb - na}
            for a, b, na, nb in zip(rows, rows[1:], nominal, nominal[1:])
            if nb - na not in (1, 2, 4, 8)
        ]
        summary[symbol] = {
            "rows": len(rows),
            "first_ms": rows[0]["fundingTime"],
            "last_ms": rows[-1]["fundingTime"],
            "min_interval_ms": min(differences),
            "max_interval_ms": max(differences),
            "unusual_nominal_gaps": gaps,
            "previous_week_21_rows_identical": True,
            "historical_arrival_times": "not provided; collection receipts are current observations",
            "historical_tier_or_liquidation_rules": "not certified by this acquisition",
        }
    publish(output, "coverage.json", summary)
    publish(
        output,
        "manifest.json",
        {
            "files": {p.name: file_digest(p) for p in sorted(output.iterdir())},
            "network_requests_this_invocation": requests,
            "receipt_count": len(receipt_hashes),
            "cost_usd": 0,
            "data_only_no_fitting_or_pnl": True,
        },
    )
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--allow-binance-read", action="store_true")
    parser.add_argument("--cafile")
    args = parser.parse_args()
    download(args.output, args.allow_binance_read, args.cafile)
