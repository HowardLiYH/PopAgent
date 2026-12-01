"""One-shot frozen public-source audit; no retries, redirects or credentials."""

import datetime as dt
import hashlib
import json
from pathlib import Path
import ssl
import time
import urllib.error
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main():
    base = Path(__file__).parent
    plan_path = base / "sample_plan.json"
    plan = json.loads(plan_path.read_text())
    root = Path(".evidence/xc-20261201/market")
    root.mkdir(parents=True, exist_ok=True)
    ledger_path = root / "requests.json"
    if ledger_path.exists():
        raise RuntimeError("One-shot batch already attempted; no implicit resume")
    ledger = {
        "plan_sha256": hashlib.sha256(plan_path.read_bytes()).hexdigest(),
        "started_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "requests": [],
        "usd": 0,
    }
    opener = urllib.request.build_opener(
        NoRedirect,
        urllib.request.HTTPSHandler(
            context=ssl.create_default_context(cafile="/etc/ssl/cert.pem")
        ),
    )
    started = time.monotonic()
    missing = set()
    for spec in plan["requests"]:
        if spec["name"].removesuffix("_checksum") in missing:
            continue
        assert time.monotonic() - started < 2700
        assert len(ledger["requests"]) < 25
        used = sum(r.get("budget_bytes", 0) for r in ledger["requests"])
        cap = min(spec["max_response_bytes"], 50_000_000 - used)
        assert cap > 0
        url = spec["url"]
        assert url.startswith(
            (
                "https://data.binance.vision/data/futures/um/monthly/",
                "https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&",
            )
        )
        rec = {
            **spec,
            "requested_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "status": "pending",
            "budget_bytes": cap,
        }
        ledger["requests"].append(rec)
        ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")
        body = b""
        try:
            with opener.open(
                urllib.request.Request(
                    url, headers={"User-Agent": "PopAgent-XC-free-history-audit/1.0"}
                ),
                timeout=25,
            ) as r:
                rec["http_status"] = r.status
                rec["headers"] = {
                    k: r.headers.get(k)
                    for k in (
                        "Content-Length",
                        "Content-Type",
                        "Last-Modified",
                        "ETag",
                        "Date",
                    )
                }
                if int(r.headers.get("Content-Length", 0)) > cap:
                    raise ValueError("Declared payload exceeds cap")
                body = r.read(cap)
                rec["status"] = "success" if len(body) < cap else "capped_stop"
        except urllib.error.HTTPError as e:
            body = e.read(min(cap, 100_000))
            rec.update(status="http_error", http_status=e.code, error=str(e))
        except Exception as e:
            rec.update(status="error", error=str(e))
        rec.update(
            received_at=dt.datetime.now(dt.timezone.utc).isoformat(),
            bytes=len(body),
            sha256=hashlib.sha256(body).hexdigest(),
        )
        if rec["status"] != "error":
            rec["budget_bytes"] = len(body)
        (root / (spec["name"] + ".body")).write_bytes(body)
        ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")
        print(
            json.dumps(
                {k: rec.get(k) for k in ("name", "status", "http_status", "bytes")}
            ),
            flush=True,
        )
        if rec.get("http_status") == 404:
            missing.add(spec["name"])
        elif rec["status"] != "success":
            raise SystemExit(
                "Batch stopped; preserve ledger and resolve before any continuation"
            )
    ledger["completed_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")


if __name__ == "__main__":
    main()
