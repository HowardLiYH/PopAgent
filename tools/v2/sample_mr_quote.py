"""One exact authorized GET, bounded before and during reads; never retry."""

import csv
import gzip
import json
import math
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from trading_agents.v2.moe_research.resources import guard  # noqa: E402
from trading_agents.v2.moe_research.study import write_json  # noqa: E402
from trading_agents.v2.provenance import file_digest  # noqa: E402

URL = "https://datasets.tardis.dev/v1/binance-futures/book_ticker/2025/01/01/BTCUSDT.csv.gz"
COMPRESSED = 10_000_000
DECOMPRESSED = 100_000_000


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_body(response, destination, *, cap, deadline, check=lambda: None):
    length = response.headers.get("Content-Length")
    declared = int(length) if length is not None else None
    if declared is not None and (declared < 0 or declared > cap):
        return dict(
            status="declared_length_exceeds_cap",
            declared_bytes=declared,
            received_bytes=0,
        )
    total, complete = 0, False
    with destination.open("xb") as out:
        while total < cap:
            check()
            if time.monotonic() > deadline:
                raise TimeoutError("quote deadline")
            block = response.read(min(65536, cap - total))
            if not block:
                complete = True
                break
            out.write(block)
            total += len(block)
            if declared is not None and total == declared:
                complete = True
                break
    if declared is not None and total != declared:
        complete = False
    return dict(
        status="downloaded" if complete else "partial_compressed_cap_or_truncation",
        declared_bytes=declared,
        received_bytes=total,
    )


def inspect_gzip(path, *, cap=DECOMPRESSED, deadline):
    count = total = missing = crossed = invalid = backwards = negative_latency = 0
    spreads, gaps, latency = [], [], []
    first = last = previous = None
    fields = None
    with gzip.open(path, "rb") as source:
        while total < cap:
            if time.monotonic() > deadline:
                raise TimeoutError("quote parsing deadline")
            line = source.readline(min(1_000_000, cap - total))
            if not line:
                break
            total += len(line)
            if not line.endswith(b"\n"):
                raise BufferError("decompressed cap or oversized CSV line")
            cells = next(csv.reader([line.decode("utf8")]))
            if fields is None:
                fields = cells
                required = {
                    "exchange",
                    "symbol",
                    "timestamp",
                    "local_timestamp",
                    "ask_amount",
                    "ask_price",
                    "bid_price",
                    "bid_amount",
                }
                if not required.issubset(fields):
                    raise ValueError("unexpected quote schema")
                continue
            if len(cells) != len(fields):
                raise ValueError("malformed quote row")
            row = dict(zip(fields, cells))
            if row["exchange"] != "binance-futures" or row["symbol"] != "BTCUSDT":
                raise ValueError("unexpected source identity")
            event, local = int(row["timestamp"]), int(row["local_timestamp"])
            if not 1735689600000000 <= local < 1735776000000000:
                raise ValueError("local arrival outside authorized UTC day")
            first = local if first is None else min(first, local)
            last = local if last is None else max(last, local)
            if previous is not None:
                gaps.append((local - previous) / 1e6)
                backwards += local < previous
            previous = local
            latency.append((local - event) / 1e6)
            negative_latency += local < event
            count += 1
            names = ["ask_amount", "ask_price", "bid_price", "bid_amount"]
            if any(not row[k] for k in names):
                missing += 1
                continue
            aq, ask, bid, bq = [float(row[k]) for k in names]
            if not all(math.isfinite(v) and v > 0 for v in [aq, ask, bid, bq]):
                invalid += 1
                continue
            if ask < bid:
                crossed += 1
                continue
            spreads.append(20000 * (ask - bid) / (ask + bid))
        else:
            raise BufferError("decompressed cap; no completion claim")

    def quantiles(values):
        return (
            dict(
                zip(
                    ["min", "p50", "p95", "p99", "max"],
                    np.quantile(values, [0, 0.5, 0.95, 0.99, 1]).tolist(),
                )
            )
            if values
            else None
        )

    return dict(
        rows=count,
        decompressed_bytes=total,
        schema=fields,
        first_arrival_us=first,
        last_arrival_us=last,
        valid_two_sided=len(spreads),
        missing_sides=missing,
        crossed=crossed,
        invalid=invalid,
        arrival_reversals=backwards,
        negative_latency=negative_latency,
        spread_bps=quantiles(spreads),
        arrival_gap_seconds=quantiles(gaps),
        arrival_minus_event_seconds=quantiles(latency),
        clock_caveat="Provider arrival clock; exchange timestamp may use provider fallback. Not original publication/version history.",
    )


def main():
    out = ROOT / ".evidence/mr-quote-001"
    # Worst case: 10 MB raw + archive copy, ~48 MB archive, 3 MB restore.
    guard(ROOT, additional=71_000_000)
    if out.exists():
        raise ValueError("request already spent or attempted; never retry")
    out.mkdir()
    start = time.monotonic()
    write_json(
        out / "request.json",
        dict(
            url=URL,
            method="GET",
            attempts=1,
            redirects=False,
            retries=False,
            maximum_compressed=COMPRESSED,
            maximum_decompressed=DECOMPRESSED,
            usd=0,
        ),
    )
    receipt = dict(url=URL, requests=1, received_bytes=0, usd=0)
    raw = out / "sample.csv.gz"
    try:
        opener = urllib.request.build_opener(NoRedirect)
        req = urllib.request.Request(
            URL,
            headers={
                "Accept-Encoding": "identity",
                "User-Agent": "PopAgent-bounded-research/1",
            },
        )
        with opener.open(req, timeout=45) as response:
            receipt["http_status"] = response.status
            receipt.update(
                read_body(
                    response,
                    raw,
                    cap=COMPRESSED,
                    deadline=start + 900,
                    check=lambda: guard(ROOT, additional=61_000_000),
                )
            )
        if receipt["status"] == "downloaded":
            receipt["inspection"] = inspect_gzip(raw, deadline=start + 900)
            receipt["status"] = "complete_one_day_feasibility_only"
    except urllib.error.HTTPError as error:
        receipt.update(status="http_rejected_no_retry", http_status=error.code)
        error.close()
    except Exception as error:
        receipt.update(status="stopped_no_retry", error=repr(error))
    if raw.exists():
        receipt.update(received_bytes=raw.stat().st_size, raw_sha256=file_digest(raw))
    receipt.update(
        seconds=time.monotonic() - start,
        raw_published=False,
        annual_execution_certified=False,
    )
    write_json(out / "receipt.json", receipt)
    write_json(ROOT / "artifacts/v2/mr-quote-001/receipt.json", receipt)
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
