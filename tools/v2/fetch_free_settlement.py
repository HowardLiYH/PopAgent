"""One exact funding-archive revision batch; no API marks, credentials or retries."""

import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import ssl
import subprocess
import time
import urllib.request

from tools.v2.fetch_xpr_funding import NoRedirect


def validate(plan):
    if (
        len(plan["requests"]) != 8
        or not plan["permission"]
        or not plan["no_retries"]
        or not plan["no_redirects"]
    ):
        raise ValueError("fixed eight-request funding-only plan required")
    expected = {
        f"{s}-fundingRate-2026-06{suffix}"
        for s in ("XAUUSDT", "XAGUSDT", "CLUSDT", "BZUSDT")
        for suffix in (".zip", ".zip.CHECKSUM")
    }
    if {r["name"] for r in plan["requests"]} != expected:
        raise ValueError("wrong fixed objects")
    for row in plan["requests"]:
        symbol = row["name"].split("-", 1)[0]
        expected_url = f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{row['symbol']}/{row['name']}"
        cap = 512 if row["name"].endswith(".CHECKSUM") else 65536
        if (
            row["symbol"] != symbol
            or row["url"] != expected_url
            or row["max_bytes"] != cap
        ):
            raise ValueError("unapproved endpoint or cap")


def main():
    plan_path = Path("configs/v2/free_settlement_manifest.json")
    env_path = Path("configs/v2/free_followup_envelope.json")
    for p in (plan_path, env_path):
        if subprocess.check_output(["git", "show", "HEAD:" + str(p)]) != p.read_bytes():
            raise ValueError("commit manifest before payload")
    plan = json.loads(plan_path.read_text())
    env = json.loads(env_path.read_text())
    validate(plan)
    if shutil.disk_usage(".").free < env["minimum_free_disk_bytes"]:
        raise BufferError("disk reserve")
    out = Path(".evidence/free-settlement-source-001")
    out.mkdir(parents=True, exist_ok=False)
    opener = urllib.request.build_opener(
        NoRedirect,
        urllib.request.HTTPSHandler(
            context=ssl.create_default_context(cafile="/etc/ssl/cert.pem")
        ),
    )
    ledger = dict(
        plan_sha256=hashlib.sha256(plan_path.read_bytes()).hexdigest(),
        requests=[],
        external_usd=0,
    )
    start = time.monotonic()
    for spec in plan["requests"]:
        if (
            len(ledger["requests"]) >= env["market_requests_max"]
            or sum(r.get("charged_bytes", 0) for r in ledger["requests"])
            + spec["max_bytes"]
            > env["market_received_bytes_max"]
            or time.monotonic() - start > env["phase_seconds_max"]
        ):
            raise RuntimeError("budget stop")
        row = dict(
            spec,
            requested_at=dt.datetime.now(dt.timezone.utc).isoformat(),
            status="reserved",
            charged_bytes=spec["max_bytes"],
        )
        ledger["requests"].append(row)
        (out / "requests.json").write_text(json.dumps(ledger, indent=2) + "\n")
        try:
            with opener.open(spec["url"], timeout=25) as response:
                body = response.read(spec["max_bytes"])
                row.update(
                    http_status=response.status,
                    received_bytes=len(body),
                    charged_bytes=len(body),
                    sha256=hashlib.sha256(body).hexdigest(),
                    received_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                )
                if len(body) >= spec["max_bytes"] or response.status != 200:
                    raise RuntimeError("response cap or access stop")
                (out / spec["name"]).write_bytes(body)
            if (
                spec["name"].endswith(".CHECKSUM")
                and body.decode().split()[0]
                != hashlib.sha256(
                    (out / spec["name"].removesuffix(".CHECKSUM")).read_bytes()
                ).hexdigest()
            ):
                raise ValueError("checksum mismatch")
            row["status"] = "success"
        except Exception as exc:
            row.update(status="failed", error=str(exc))
            (out / "requests.json").write_text(json.dumps(ledger, indent=2) + "\n")
            raise
        (out / "requests.json").write_text(json.dumps(ledger, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                requests=len(ledger["requests"]),
                received_bytes=sum(r["received_bytes"] for r in ledger["requests"]),
                seconds=time.monotonic() - start,
                external_usd=0,
            )
        )
    )


if __name__ == "__main__":
    main()
