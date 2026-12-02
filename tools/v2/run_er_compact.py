"""Complete scenario C directly into the final lossless archive; no extra case copies."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
import traceback

import pandas as pd

from tools.v2.run_er_benchmark import pinned_inputs, sha
from tools.v2.evidence_archive import verify
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.execution_fidelity.marks import MarkBook
from trading_agents.v2.provenance import digest
from trading_agents.v2.rule_execution.bundle import (
    add_case,
    load_existing,
    archive_upper_bound,
)
from trading_agents.v2.rule_execution.replay import run_case
from trading_agents.v2.rule_execution.resources import guard


def sources(root):
    names = set()
    for pattern in [
        "trading_agents/v2/**/*.py",
        ".evidence/ef-inputs-001/*",
        "configs/v2/er*.json",
    ]:
        names.update(p for p in root.glob(pattern) if p.is_file())
    for name in [
        "trading_agents/__init__.py",
        "tools/v2/run_er_benchmark.py",
        "tools/v2/run_er_compact.py",
        "tools/v2/reproduce_er.py",
        "tools/v2/evidence_archive.py",
        "configs/v2/ef_benchmark_frozen.json",
        "configs/v2/requirements.txt",
        "artifacts/v2/er2-B-001/results.json",
        "artifacts/v2/er2-B-001/receipt.json",
        "artifacts/v2/er0-freeze-001/preflight.json",
        "docs/v2/ER_EXECUTION_PLAN.md",
    ]:
        names.add(root / name)
    blobs = {str(p.relative_to(root)): p.read_bytes() for p in sorted(names)}
    if sum(map(len, blobs.values())) > 6_000_000 or len(blobs) > 500:
        raise BufferError("ER pinned source package exceeds frozen layout bounds")
    return blobs


def pack(blobs):
    import gzip
    import tarfile

    output = io.BytesIO()
    with gzip.GzipFile(fileobj=output, mode="wb", mtime=0, filename="") as gz:
        with tarfile.open(fileobj=gz, mode="w|") as tar:
            for name, data in sorted(blobs.items()):
                info = tarfile.TarInfo(name)
                info.size = len(data)
                info.mode = 0o644
                info.mtime = 0
                tar.addfile(info, io.BytesIO(data))
    return output.getvalue()


def execute(artifact, archive, manifest):
    root = Path(".")
    er, cfg, source = pinned_inputs(root)
    env = json.loads(Path("configs/v2/er_envelope.json").read_text())
    for name in [
        "configs/v2/er_frozen.json",
        "configs/v2/er_envelope.json",
        "configs/v2/er_storage_v2.json",
    ]:
        if (
            subprocess.check_output(["git", "show", "HEAD:" + name])
            != Path(name).read_bytes()
        ):
            raise ValueError("uncommitted ER protocol")
    subprocess.run(
        [
            "git",
            "diff",
            "--exit-code",
            "HEAD",
            "--",
            "trading_agents/v2/rule_execution",
            "tools/v2/run_er_compact.py",
            "tools/v2/reproduce_er.py",
        ],
        check=True,
        capture_output=True,
    )
    protected = json.loads(
        Path("artifacts/v2/er0-freeze-001/protected.json").read_text()
    )
    if any(sha(p) != h for p, h in protected["files"].items()):
        raise ValueError("changed protected evidence")
    for p, h in cfg["original_inputs"].items():
        if sha(p) != h:
            raise ValueError("changed original input " + p)
    source_commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip()
    before = guard(root, env)
    artifact.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    rows = []
    phase = start
    try:
        with offline_runtime(ExecutionMode()):
            blobs = sources(root)
            source_size = sum(map(len, blobs.values()))
            objects, cases = load_existing(root)
            if len(cases) != 13:
                raise ValueError("expected complete original B family")
            print(
                json.dumps(
                    dict(
                        stage="loaded_B",
                        cases=len(cases),
                        section_bytes=sum(map(len, objects.values())),
                        source_bytes=source_size,
                    )
                ),
                flush=True,
            )
            marks = MarkBook(
                pd.read_parquet(source / "marks.parquet").to_dict("records")
            )
            trades = pd.read_parquet(source / "trades.parquet").to_dict("records")
            fund = pd.read_parquet(source / "funding.parquet").to_dict("records")
            for case in er["run_family"]:
                phase = time.monotonic()
                tape = pd.read_parquet(
                    source / (case["run_id"] + "-decisions.parquet")
                ).to_dict("records")
                result, bundle = run_case(
                    case,
                    cfg,
                    (marks, trades, fund, tape),
                    er["scenarios"]["C"],
                    "C",
                    start + env["phase_seconds_max"],
                )
                expected = [
                    None
                    if case["policy"] == "P0"
                    or not hasattr(r.get("weights"), "__len__")
                    else digest(
                        dict(
                            origin=int(r["origin"]),
                            symbols=list(r["symbols"]),
                            weights=[float(w) for w in r["weights"]],
                        )
                    )
                    for r in tape
                ]
                if (
                    result["frozen_weight_sequence_hash"] != digest(expected)
                    or result["days"] != 365
                    or len(bundle["decisions"]) != 365
                ):
                    raise ValueError("changed frozen tape/dates")
                add_case(objects, cases, result["run_id"] + ".json.xz", bundle)
                bound = archive_upper_bound(
                    objects, source_size + 500000, len(blobs) + 2
                )
                # Final archive is C's first stored full journal; fresh restore is the second copy.
                guard(root, env, additional=2 * bound)
                rows.append(result)
                (artifact / "progress.json").write_text(
                    json.dumps(
                        dict(
                            completed=len(rows),
                            last_run=result["run_id"],
                            reserved_archive_and_restore=2 * bound,
                        ),
                        indent=2,
                    )
                    + "\n"
                )
                print(
                    json.dumps(
                        {
                            k: result[k]
                            for k in [
                                "run_id",
                                "return_pct",
                                "fills",
                                "admitted_orders",
                                "max_external_error",
                            ]
                        }
                        | {
                            "seconds": round(time.monotonic() - phase, 3),
                            "reserved_archive_and_restore": 2 * bound,
                        }
                    ),
                    flush=True,
                )
                del bundle
            result_bytes = (json.dumps(rows, indent=2, allow_nan=False) + "\n").encode()
            blobs["artifacts/v2/er2-C-001/results.json"] = result_bytes
            index = dict(
                version="er-sections-v1",
                cases=cases,
                objects={
                    h: dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
                    for h, b in sorted(objects.items())
                },
            )
            blobs[".evidence/er-case-index.json"] = (
                json.dumps(index, indent=2) + "\n"
            ).encode()
            blobs.update(
                {".evidence/er-objects/" + h + ".xz": b for h, b in objects.items()}
            )
            compressed = pack(blobs)
            expanded = sum(map(len, blobs.values()))
            guard(root, env, additional=len(compressed) + expanded + len(result_bytes))
            if time.monotonic() - start > env["phase_seconds_max"]:
                raise TimeoutError("compact phase deadline")
            archive.parent.mkdir(parents=True, exist_ok=True)
            manifest.parent.mkdir(parents=True, exist_ok=True)
            with archive.open("xb") as f:
                f.write(compressed)
            receipt = dict(
                version=1,
                run_id="er3-final-001",
                source_commit=source_commit,
                dataset_permission="cached public market research; complete journals local only",
                archive_file=archive.name,
                archive_sha256=hashlib.sha256(compressed).hexdigest(),
                archive_bytes=len(compressed),
                uncompressed_bytes=expanded,
                files=[
                    dict(path=n, bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
                    for n, b in sorted(blobs.items())
                ],
                publication="local only; no upload authorization implied",
            )
        with manifest.open("x") as f:
            f.write(json.dumps(receipt, indent=2) + "\n")
        with (artifact / "results.json").open("xb") as f:
            f.write(result_bytes)
        verify(archive, manifest)
    except Exception as exc:
        (artifact / "failure.json").write_text(
            json.dumps(
                dict(
                    error=repr(exc),
                    traceback=traceback.format_exc(),
                    completed=len(rows),
                ),
                indent=2,
            )
            + "\n"
        )
        raise
    run_receipt = dict(
        source_commit=receipt["source_commit"],
        runs=len(rows),
        scenario="C",
        seconds=time.monotonic() - start,
        peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        * (1 if sys.platform == "darwin" else 1024),
        before_stored_bytes=before["stored_bytes"],
        case_count=len(cases),
        unique_sections=len(objects),
        archive_manifest=str(manifest),
        archive_sha256=receipt["archive_sha256"],
        archive_bytes=receipt["archive_bytes"],
        restore_bytes=expanded,
        config_sha256=sha("configs/v2/er_frozen.json"),
        market_requests=0,
        new_fits=0,
        usd=0,
        storage=guard(root, env),
    )
    with (artifact / "receipt.json").open("x") as f:
        f.write(json.dumps(run_receipt, indent=2) + "\n")
    print(
        json.dumps({k: v for k, v in run_receipt.items() if k != "storage"}, indent=2),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", type=Path, required=True)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    a = p.parse_args()
    execute(a.artifact, a.archive, a.manifest)
