"""One-shot funding-only frozen batch. No credentials, redirects or retries."""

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
    plan_path = Path("artifacts/v2/xpr-scope-001/funding_plan.json")
    plan = json.loads(plan_path.read_text())
    output = Path(".evidence/xpr-funding-001")
    output.mkdir(parents=True, exist_ok=False)
    ledger_path = output / "requests.json"
    ledger = {
        "run_id": "xpr-funding-001",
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
        if spec["name"].removesuffix(".CHECKSUM") in missing:
            continue
        used = sum(x["budget_bytes"] for x in ledger["requests"])
        if (
            len(ledger["requests"]) >= 200
            or used >= 200000000
            or time.monotonic() - started >= 2700
        ):
            raise RuntimeError("frozen batch budget exhausted")
        cap = min(spec["max_bytes"], 200000000 - used)
        prefix = f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{spec['symbol']}/"
        if (
            spec["url"] != prefix + spec["name"]
            or "/" in spec["name"]
            or ".." in spec["name"]
        ):
            raise ValueError("nonfunding/unlisted path")
        row = {
            **spec,
            "requested_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "status": "pending",
            "budget_bytes": cap,
        }
        ledger["requests"].append(row)
        ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")
        body = b""
        try:
            with opener.open(
                urllib.request.Request(
                    spec["url"],
                    headers={"User-Agent": "PopAgent-XPR-noncommercial-history/1.0"},
                ),
                timeout=25,
            ) as response:
                row["http_status"] = response.status
                row["headers"] = {
                    k: response.headers.get(k)
                    for k in (
                        "Content-Length",
                        "Content-Type",
                        "Last-Modified",
                        "ETag",
                        "Date",
                    )
                }
                if int(response.headers.get("Content-Length", 0)) > cap:
                    raise ValueError("declared size exceeds cap")
                body = response.read(cap)
                row["status"] = "success" if len(body) < cap else "capped_stop"
        except urllib.error.HTTPError as exc:
            body = exc.read(min(cap, 100000))
            row.update(status="http_error", http_status=exc.code, error=str(exc))
        except Exception as exc:
            row.update(status="error", error=str(exc))
        row.update(
            received_at=dt.datetime.now(dt.timezone.utc).isoformat(),
            bytes=len(body),
            sha256=hashlib.sha256(body).hexdigest(),
        )
        if row["status"] != "error":
            row["budget_bytes"] = len(body)
        (output / spec["name"]).write_bytes(body)
        ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")
        print(
            json.dumps(
                {k: row.get(k) for k in ("name", "status", "http_status", "bytes")}
            ),
            flush=True,
        )
        if row.get("http_status") == 404:
            missing.add(spec["name"])
        elif row["status"] != "success":
            raise SystemExit("STOP: preserve attempted batch; no implicit resume/retry")
        if spec["name"].endswith(".CHECKSUM"):
            zipped = output / spec["name"].removesuffix(".CHECKSUM")
            if (
                body.decode().split()[0]
                != hashlib.sha256(zipped.read_bytes()).hexdigest()
            ):
                raise SystemExit("STOP checksum mismatch")
    ledger.update(
        completed_at=dt.datetime.now(dt.timezone.utc).isoformat(),
        seconds=time.monotonic() - started,
    )
    ledger_path.write_text(json.dumps(ledger, indent=2) + "\n")
    print(
        json.dumps(
            {
                "completed": len(ledger["requests"]),
                "bytes": sum(x["budget_bytes"] for x in ledger["requests"]),
                "usd": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
