"""Strict native crypto mark-bar parsing, separate from trade and funding prices."""

import calendar
import csv
from datetime import datetime, timezone
from decimal import Decimal
import io
import zipfile

HOUR = 3600000
DELAY = 300000
SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")


def parse_mark_zip(body, symbol, month, source_hash, received_at):
    if symbol not in SYMBOLS or len(source_hash) != 64 or not received_at:
        raise ValueError("source identity required")
    year, mon = map(int, month.split("-"))
    first = int(datetime(year, mon, 1, tzinfo=timezone.utc).timestamp() * 1000)
    expected = calendar.monthrange(year, mon)[1] * 24
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        if len(z.infolist()) != 1 or z.infolist()[0].file_size > 2000000:
            raise ValueError("invalid mark ZIP")
        if z.namelist()[0] != f"{symbol}-1h-{month}.csv" or z.testzip():
            raise ValueError("wrong member or invalid CRC")
        raw = list(csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())))
    if raw and raw[0][0] == "open_time":
        raw = raw[1:]
    if len(raw) != expected:
        raise ValueError("incomplete monthly grid")
    rows = []
    for i, r in enumerate(raw):
        if len(r) != 12:
            raise ValueError("mark kline schema")
        opened, closed = int(r[0]), int(r[6])
        if opened != first + i * HOUR or closed != opened + HOUR - 1:
            raise ValueError("gap, duplicate, unordered or invalid mark timestamp")
        o, h, low, c = map(Decimal, r[1:5])
        if any(not v.is_finite() or v <= 0 for v in (o, h, low, c)):
            raise ValueError("invalid mark price")
        if not low <= min(o, c) <= max(o, c) <= h:
            raise ValueError("invalid mark OHLC ordering")
        # The schema labels volume/trade fields Ignore; never infer liquidity from them.
        rows.append(
            dict(
                symbol=symbol,
                open_ms=opened,
                boundary_ms=closed + 1,
                open=r[1],
                high=r[2],
                low=r[3],
                close=r[4],
                assumed_available_ms=closed + 1 + DELAY,
                actual_received_at=received_at,
                source_sha256=source_hash,
                basis="binance_native_mark_close",
                currency="USDT",
                availability_basis="retrospective_boundary_plus5min_assumption",
            )
        )
    return rows


class MarkBook:
    def __init__(self, rows):
        self.rows = {}
        for r in rows:
            key = (r["symbol"], r["boundary_ms"])
            if key in self.rows:
                raise ValueError("duplicate mark version")
            if r["basis"] != "binance_native_mark_close" or r["symbol"] not in SYMBOLS:
                raise ValueError("wrong mark source")
            if not Decimal(r["close"]).is_finite() or Decimal(r["close"]) <= 0:
                raise ValueError("invalid mark")
            if r["assumed_available_ms"] != r["boundary_ms"] + DELAY:
                raise ValueError("invalid modeled availability")
            self.rows[key] = dict(r)

    def at(self, symbol, boundary, known_ms):
        row = self.rows.get((symbol, boundary))
        if row is None or row["assumed_available_ms"] > known_ms:
            raise ValueError("missing or not yet available mark; no fallback")
        return row
