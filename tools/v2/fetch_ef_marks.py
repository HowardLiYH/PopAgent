"""Exact zero-cost mark archive acquisition; no retries, redirects or accounts."""

import argparse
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
from trading_agents.v2.execution_fidelity.marks import parse_mark_zip, SYMBOLS


def validate(plan):
    expected = []
    for month in ["2024-12"] + [f"2025-{m:02}" for m in range(1, 13)]:
        for s in SYMBOLS:
            for suffix, cap in (("", 262144), (".CHECKSUM", 512)):
                name = f"{s}-1h-{month}.zip{suffix}"
                expected.append(
                    dict(
                        symbol=s,
                        month=month,
                        name=name,
                        url=f"https://data.binance.vision/data/futures/um/monthly/markPriceKlines/{s}/1h/{name}",
                        max_bytes=cap,
                    )
                )
    if (
        plan["requests"] != expected
        or not plan["permission"]
        or not plan["no_retries"]
        or not plan["no_redirects"]
    ):
        raise ValueError("only exact fixed crypto mark manifest is allowed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=("probe", "remaining"), required=True)
    args = ap.parse_args()
    plan_path, env_path = (
        Path("configs/v2/ef_mark_manifest.json"),
        Path("configs/v2/ef_envelope.json"),
    )
    for p in (plan_path, env_path):
        if subprocess.check_output(["git", "show", "HEAD:" + str(p)]) != p.read_bytes():
            raise ValueError("commit exact manifest/envelope before payload")
    plan, env = json.loads(plan_path.read_text()), json.loads(env_path.read_text())
    validate(plan)
    out = Path(".evidence/ef-marks-001")
    plan_hash = hashlib.sha256(plan_path.read_bytes()).hexdigest()
    if args.phase == "probe":
        out.mkdir(parents=True, exist_ok=False)
        ledger = dict(plan_sha256=plan_hash, requests=[], external_usd=0)
        specs = plan["requests"][:6]
    else:
        ledger = json.loads((out / "requests.json").read_text())
        if (
            ledger["plan_sha256"] != plan_hash
            or len(ledger["requests"]) != 6
            or any(r["status"] != "success" for r in ledger["requests"])
        ):
            raise ValueError("exact successful six-request probe required; no retry")
        for r in ledger["requests"]:
            if (
                hashlib.sha256((out / r["name"]).read_bytes()).hexdigest()
                != r["sha256"]
            ):
                raise ValueError("changed probe input")
        specs = plan["requests"][6:]
    opener = urllib.request.build_opener(
        NoRedirect,
        urllib.request.HTTPSHandler(
            context=ssl.create_default_context(cafile="/etc/ssl/cert.pem")
        ),
    )
    started = time.monotonic()
    for spec in specs:
        if shutil.disk_usage(".").free < env["minimum_free_disk_bytes"]:
            raise BufferError("disk reserve stop")
        if (
            len(ledger["requests"]) >= env["requests_max"]
            or sum(r.get("charged_bytes", 0) for r in ledger["requests"])
            + spec["max_bytes"]
            > env["received_market_bytes_max"]
            or time.monotonic() - started > env["phase_seconds_max"]
        ):
            raise RuntimeError("resource stop")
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
                if response.status != 200 or len(body) >= spec["max_bytes"]:
                    raise ValueError("HTTP/cap stop")
                (out / spec["name"]).write_bytes(body)
            if spec["name"].endswith(".CHECKSUM"):
                zipped = out / spec["name"].removesuffix(".CHECKSUM")
                if (
                    body.decode().split()[0]
                    != hashlib.sha256(zipped.read_bytes()).hexdigest()
                ):
                    raise ValueError("checksum stop")
                parsed = parse_mark_zip(
                    zipped.read_bytes(),
                    spec["symbol"],
                    spec["month"],
                    hashlib.sha256(zipped.read_bytes()).hexdigest(),
                    ledger["requests"][-2]["received_at"],
                )
                row["validated_rows"] = len(parsed)
            row["status"] = "success"
        except Exception as exc:
            row.update(status="failed", error=str(exc))
            (out / "requests.json").write_text(json.dumps(ledger, indent=2) + "\n")
            raise
        (out / "requests.json").write_text(json.dumps(ledger, indent=2) + "\n")
        if spec["name"].endswith(".CHECKSUM"):
            print(
                json.dumps(
                    dict(
                        completed_requests=len(ledger["requests"]),
                        symbol=spec["symbol"],
                        month=spec["month"],
                        rows=row["validated_rows"],
                    )
                ),
                flush=True,
            )
    print(
        json.dumps(
            dict(
                phase=args.phase,
                requests=len(ledger["requests"]),
                received_bytes=sum(r["received_bytes"] for r in ledger["requests"]),
                seconds=time.monotonic() - started,
                external_usd=0,
            )
        )
    )


if __name__ == "__main__":
    main()
