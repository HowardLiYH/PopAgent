"""Execute only the committed seven-request free metadata/catalog audit."""

import datetime as dt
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

from tools.v2.fetch_xpr_funding import NoRedirect
from trading_agents.v2.execution_audit.sources import current_metadata, catalog


def main():
    plan_path, env_path = (
        Path("configs/v2/ra_source_manifest.json"),
        Path("configs/v2/ra_envelope.json"),
    )
    for p in (plan_path, env_path):
        if subprocess.check_output(["git", "show", "HEAD:" + str(p)]) != p.read_bytes():
            raise ValueError("commit exact source/envelope before access")
    plan, env = json.loads(plan_path.read_text()), json.loads(env_path.read_text())
    if (
        len(plan["requests"]) != 7
        or not plan["permission"]
        or not plan["no_retries"]
        or not plan["no_redirects"]
    ):
        raise ValueError("fixed bounded manifest required")
    output = Path(".evidence/ra-sources-001")
    artifact = Path("artifacts/v2/ra1-sources-001")
    output.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    ledger = dict(
        plan_sha256=hashlib.sha256(plan_path.read_bytes()).hexdigest(),
        requests=[],
        usd=0,
    )
    results, failed_hosts = {}, set()
    opener = urllib.request.build_opener(
        NoRedirect,
        urllib.request.HTTPSHandler(
            context=ssl.create_default_context(cafile="/etc/ssl/cert.pem")
        ),
    )
    for spec in plan["requests"]:
        host = urllib.parse.urlsplit(spec["url"]).hostname
        if host not in ("fapi.binance.com", "s3-ap-northeast-1.amazonaws.com"):
            raise ValueError("unapproved host")
        if host in failed_hosts:
            results[spec["name"]] = dict(status="skipped_after_source_stop")
            continue
        if (
            shutil.disk_usage(".").free < env["minimum_free_disk_bytes"]
            or time.monotonic() - started > env["phase_seconds_max"]
            or len(ledger["requests"]) >= env["requests_max"]
            or sum(r.get("charged_bytes", 0) for r in ledger["requests"])
            + spec["max_bytes"]
            > env["received_market_bytes_max"]
        ):
            raise BufferError("resource cap")
        row = dict(
            spec,
            status="reserved",
            charged_bytes=spec["max_bytes"],
            requested_at=dt.datetime.now(dt.timezone.utc).isoformat(),
        )
        ledger["requests"].append(row)
        (output / "requests.json").write_text(json.dumps(ledger, indent=2) + "\n")
        try:
            with opener.open(spec["url"], timeout=25) as response:
                body = response.read(spec["max_bytes"])
                row.update(
                    http_status=response.status,
                    received_bytes=len(body),
                    charged_bytes=len(body),
                    received_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                    sha256=hashlib.sha256(body).hexdigest(),
                )
                (output / spec["name"]).write_bytes(body)
                if response.status != 200 or len(body) >= spec["max_bytes"]:
                    raise ValueError("HTTP or payload cap stop")
            results[spec["name"]] = (
                current_metadata(body, row["received_at"])
                if spec["kind"] == "current_only_metadata"
                else catalog(body, spec["prefix"])
            )
            row["status"] = "success"
        except Exception as exc:
            if isinstance(exc, urllib.error.HTTPError):
                body = exc.read(min(spec["max_bytes"], 50000))
                (output / (spec["name"] + ".error")).write_bytes(body)
                row.update(
                    http_status=exc.code,
                    received_bytes=len(body),
                    charged_bytes=len(body),
                    sha256=hashlib.sha256(body).hexdigest(),
                )
            row.update(status="failed", error=repr(exc))
            failed_hosts.add(host)
            results[spec["name"]] = dict(status="source_stopped", error=repr(exc))
        (output / "requests.json").write_text(json.dumps(ledger, indent=2) + "\n")
        print(
            json.dumps(
                {
                    k: row.get(k)
                    for k in ("name", "status", "http_status", "received_bytes")
                }
            ),
            flush=True,
        )
    ledger.update(
        seconds=time.monotonic() - started,
        batch="closed; no retry",
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
    )
    (output / "requests.json").write_text(json.dumps(ledger, indent=2) + "\n")
    (artifact / "requests.json").write_bytes((output / "requests.json").read_bytes())
    (artifact / "sources.json").write_text(json.dumps(results, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                requests=len(ledger["requests"]),
                received_bytes=sum(
                    r.get("received_bytes", 0) for r in ledger["requests"]
                ),
                usd=0,
                failed_hosts=sorted(failed_hosts),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
