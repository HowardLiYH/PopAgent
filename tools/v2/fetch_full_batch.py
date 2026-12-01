"""Execute only committed public manifests within the shared C0-C7 envelope."""

import argparse
import datetime as dt
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import ssl
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate_plan(plan, envelope):
    group = plan["budget_group"]
    if group not in envelope["budgets"] or not plan.get("permission"):
        raise ValueError("missing source permission or budget")
    if not plan.get("no_retries") or plan.get("redirects") is not False:
        raise ValueError("retry/redirect not permitted")
    names = set()
    for row in plan["requests"]:
        parsed = urllib.parse.urlparse(row["url"])
        allowed = (
            (
                parsed.hostname == "data.binance.vision"
                and parsed.path.startswith("/data/")
            )
            or (
                parsed.hostname == "s3-ap-northeast-1.amazonaws.com"
                and parsed.path == "/data.binance.vision"
            )
            or (
                parsed.hostname == "fapi.binance.com"
                and parsed.path in {"/fapi/v1/fundingRate"}
            )
        )
        if not allowed or parsed.scheme != "https" or parsed.username or parsed.port:
            raise ValueError("unapproved public endpoint")
        if "requestpayer" in row["url"].lower():
            raise ValueError("requester-pays prohibited")
        if (
            row["name"] in {"", ".", ".."}
            or Path(row["name"]).name != row["name"]
            or row["name"] in names
        ):
            raise ValueError("unsafe or duplicate output")
        if not 0 < row["max_bytes"] <= envelope["budgets"][group]["bytes"]:
            raise ValueError("invalid response cap")
        names.add(row["name"])


def remaining(envelope, rows, group):
    selected = [r for r in rows if r["group"] == group]
    budget = envelope["budgets"][group]
    return (
        min(
            envelope["market_requests_max"] - len(rows),
            budget["requests"] - len(selected),
        ),
        min(
            envelope["market_bytes_max"] - sum(r["charged_bytes"] for r in rows),
            budget["bytes"] - sum(r["charged_bytes"] for r in selected),
        ),
    )


def run(plan_path):
    plan_raw = plan_path.read_bytes()
    committed = subprocess.check_output(["git", "show", "HEAD:" + str(plan_path)])
    if committed != plan_raw:
        raise ValueError("manifest must be committed before requests")
    plan = json.loads(plan_raw)
    envelope = json.loads(Path("configs/v2/full_envelope.json").read_text())
    validate_plan(plan, envelope)
    root = Path(".evidence/full-market-001")
    root.mkdir(parents=True, exist_ok=True)
    output = root / plan["batch_id"]
    started = time.monotonic()
    with (root / "requests.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ledger = root / "requests.json"
        rows = json.loads(ledger.read_text()) if ledger.exists() else []
        if any(r["batch"] == plan["batch_id"] for r in rows):
            raise ValueError("attempted batch cannot be retried implicitly")
        output.mkdir(exist_ok=False)
        opener = urllib.request.build_opener(
            NoRedirect,
            urllib.request.HTTPSHandler(
                context=ssl.create_default_context(cafile="/etc/ssl/cert.pem")
            ),
        )
        for spec in plan["requests"]:
            requests, available = remaining(envelope, rows, plan["budget_group"])
            if requests <= 0 or available < spec["max_bytes"]:
                raise RuntimeError("insufficient reserved source budget")
            if time.monotonic() - started > envelope["phase_seconds_max"]:
                raise RuntimeError("phase time cap")
            if (
                shutil.disk_usage(root).free
                < envelope["minimum_free_disk_bytes"] + spec["max_bytes"]
            ):
                raise RuntimeError("disk headroom cap")
            row = {
                **spec,
                "batch": plan["batch_id"],
                "group": plan["budget_group"],
                "plan_sha256": sha(plan_raw),
                "requested_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                "status": "pending",
                "charged_bytes": spec["max_bytes"],
            }
            rows.append(row)
            ledger.write_text(json.dumps(rows, indent=2) + "\n")
            body = b""
            try:
                with opener.open(
                    urllib.request.Request(
                        spec["url"],
                        headers={"User-Agent": "PopAgent-noncommercial-research/1.0"},
                    ),
                    timeout=25,
                ) as response:
                    row["http_status"] = response.status
                    row["headers"] = {
                        k: response.headers.get(k)
                        for k in [
                            "Content-Length",
                            "Content-Type",
                            "Last-Modified",
                            "ETag",
                            "Date",
                        ]
                    }
                    if (
                        int(response.headers.get("Content-Length", 0))
                        > spec["max_bytes"]
                    ):
                        raise ValueError("declared response exceeds cap")
                    body = response.read(spec["max_bytes"])
                    row["status"] = (
                        "success" if len(body) < spec["max_bytes"] else "capped"
                    )
            except urllib.error.HTTPError as exc:
                body = exc.read(min(spec["max_bytes"], 100000))
                row.update(http_status=exc.code, status="http_error", error=str(exc))
            except Exception as exc:
                row.update(status="error", error=str(exc))
            row.update(
                received_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                received_bytes=len(body),
                sha256=sha(body),
            )
            if row["status"] != "error":
                row["charged_bytes"] = len(body)
            (output / spec["name"]).write_bytes(body)
            ledger.write_text(json.dumps(rows, indent=2) + "\n")
            print(
                json.dumps(
                    {
                        k: row.get(k)
                        for k in ["name", "http_status", "status", "received_bytes"]
                    }
                ),
                flush=True,
            )
            if row["status"] != "success":
                raise RuntimeError(
                    "source stopped; no implicit retry or alternate endpoint"
                )
            if "expected_bytes" in spec and len(body) != spec["expected_bytes"]:
                raise ValueError("catalog size changed")
            if (
                "expected_md5" in spec
                and hashlib.md5(body).hexdigest() != spec["expected_md5"]
            ):
                raise ValueError("catalog object digest changed")
            if spec["name"].endswith(".CHECKSUM"):
                source = output / spec["name"].removesuffix(".CHECKSUM")
                if not source.exists() or body.decode().split()[0] != sha(
                    source.read_bytes()
                ):
                    raise ValueError("provider checksum mismatch")
        print(
            json.dumps(
                {
                    "total_requests": len(rows),
                    "received_bytes": sum(r.get("received_bytes", 0) for r in rows),
                    "usd": 0,
                }
            )
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    run(parser.parse_args().manifest)
