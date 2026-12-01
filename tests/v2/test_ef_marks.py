from copy import deepcopy
import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import zipfile

import pytest
from tools.v2.fetch_ef_marks import validate
from trading_agents.v2.execution_fidelity.marks import (
    HOUR,
    DELAY,
    MarkBook,
    parse_mark_zip,
)


def payload(mutate=None):
    start = int(datetime(2025, 2, 1, tzinfo=timezone.utc).timestamp() * 1000)
    rows = [
        [
            start + i * HOUR,
            "100",
            "102",
            "99",
            "101",
            "0",
            start + (i + 1) * HOUR - 1,
            "0",
            "0",
            "0",
            "0",
            "0",
        ]
        for i in range(28 * 24)
    ]
    if mutate:
        mutate(rows)
    text = io.StringIO()
    csv.writer(text).writerows(rows)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("BTCUSDT-1h-2025-02.csv", text.getvalue())
    return out.getvalue()


def parse(body):
    return parse_mark_zip(body, "BTCUSDT", "2025-02", "a" * 64, "2026-12-01T00:00:00Z")


def test_mark_schema_ignores_liquidity_placeholders_and_retains_two_clocks():
    rows = parse(payload())
    assert len(rows) == 672
    assert "volume" not in rows[0]
    row = rows[0]
    assert row["assumed_available_ms"] == row["boundary_ms"] + DELAY
    assert row["actual_received_at"].startswith("2026")
    book = MarkBook(rows)
    assert (
        book.at("BTCUSDT", row["boundary_ms"], row["assumed_available_ms"])["close"]
        == "101"
    )
    with pytest.raises(ValueError):
        book.at("BTCUSDT", row["boundary_ms"], row["assumed_available_ms"] - 1)
    with pytest.raises(ValueError):
        book.at("ETHUSDT", row["boundary_ms"], row["assumed_available_ms"])


def test_missing_duplicate_nonfinite_and_impossible_ohlc_rejected():
    mutations = [
        lambda r: r.pop(),
        lambda r: r[1].__setitem__(0, r[0][0]),
        lambda r: r[0].__setitem__(4, "NaN"),
        lambda r: r[0].__setitem__(4, "200"),
    ]
    for mutate in mutations:
        with pytest.raises(ValueError):
            parse(payload(mutate))
    rows = parse(payload())
    with pytest.raises(ValueError):
        MarkBook(rows + [rows[0]])
    rows[0]["basis"] = "trade_close"
    with pytest.raises(ValueError):
        MarkBook(rows)


def test_future_mark_mutation_cannot_change_earlier_lookup():
    rows = parse(payload())
    a = MarkBook(rows)
    changed = deepcopy(rows)
    changed[-1]["close"] = "10000"
    b = MarkBook(changed)
    first = rows[0]
    assert a.at("BTCUSDT", first["boundary_ms"], first["assumed_available_ms"]) == b.at(
        "BTCUSDT", first["boundary_ms"], first["assumed_available_ms"]
    )


def test_source_manifest_excludes_tradfi_endpoints_changes_and_extra_calls():
    plan = json.loads(Path("configs/v2/ef_mark_manifest.json").read_text())
    validate(plan)
    for field, value in [
        ("symbol", "NVDAUSDT"),
        ("url", "https://example.test"),
        ("max_bytes", 999999999),
    ]:
        bad = deepcopy(plan)
        bad["requests"][0][field] = value
        with pytest.raises(ValueError):
            validate(bad)
    bad = deepcopy(plan)
    bad["requests"].append(bad["requests"][0])
    with pytest.raises(ValueError):
        validate(bad)
