"""Bounded frozen native archive batch. No retry, redirects, credentials or API."""

import datetime as dt
import hashlib
import json
from pathlib import Path
import ssl
import sys
import time
import urllib.error
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


base = Path(__file__).parent
plan_bytes = (base / "acquisition_plan.json").read_bytes()
plan = json.loads(plan_bytes)
batch = sys.argv[1]
assert batch in ("core", "extension")
root = Path(".evidence/xv/raw")
ledger_path = Path(".evidence/xv/requests.json")
ledger = (
    json.loads(ledger_path.read_text())
    if ledger_path.exists()
    else {
        "plan_sha256": hashlib.sha256(plan_bytes).hexdigest(),
        "requests": [],
        "phases": {},
    }
)
assert ledger["plan_sha256"] == hashlib.sha256(plan_bytes).hexdigest()
assert batch not in ledger["phases"], "No implicit rerun or resume"
assert not any(r["status"] not in ("success", "missing") for r in ledger["requests"])
ledger["phases"][batch] = {"started_at": dt.datetime.now(dt.timezone.utc).isoformat()}
opener = urllib.request.build_opener(
    NoRedirect,
    urllib.request.HTTPSHandler(
        context=ssl.create_default_context(cafile="/etc/ssl/cert.pem")
    ),
)
start = time.monotonic()
missing = set()
for spec in plan["requests"]:
    if spec["batch"] != batch or spec["name"].removesuffix(".CHECKSUM") in missing:
        continue
    assert time.monotonic() - start < 2700
    assert len(ledger["requests"]) < 250
    used = sum(r.get("budget_bytes", 0) for r in ledger["requests"])
    cap = min(spec["cap_bytes"], 1_000_000_000 - used)
    assert cap > 0 and spec["url"].startswith(
        "https://data.binance.vision/data/futures/um/monthly/klines/"
    )
    rec = {
        **spec,
        "requested_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "status": "pending",
        "budget_bytes": cap,
    }
    ledger["requests"].append(rec)
    ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")
    body = bytearray()
    try:
        with opener.open(spec["url"], timeout=25) as r:
            rec["http_status"] = r.status
            rec["last_modified"] = r.headers.get("Last-Modified")
            assert int(r.headers.get("Content-Length", 0)) <= cap
            while len(body) < cap:
                chunk = r.read(min(65536, cap - len(body)))
                if not chunk:
                    break
                body.extend(chunk)
            rec["status"] = "success" if len(body) < cap else "size_stop"
    except urllib.error.HTTPError as e:
        body.extend(e.read(min(cap, 100_000)))
        rec.update(
            http_status=e.code, status="missing" if e.code == 404 else "denied_or_error"
        )
    except Exception as e:
        rec.update(status="error", error=str(e))
    rec.update(
        bytes=len(body),
        sha256=hashlib.sha256(body).hexdigest(),
        received_at=dt.datetime.now(dt.timezone.utc).isoformat(),
    )
    if rec["status"] != "error":
        rec["budget_bytes"] = len(body)
    (root / spec["name"]).write_bytes(body)
    ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")
    print(spec["name"], rec["status"], len(body), flush=True)
    if rec["status"] == "missing":
        missing.add(spec["name"])
    elif rec["status"] != "success":
        raise SystemExit("Source stopped; no retry or alternate route")
ledger["phases"][batch]["elapsed_seconds"] = time.monotonic() - start
ledger["phases"][batch]["completed_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")
