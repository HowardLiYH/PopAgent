"""ER reproducer v2: compare serialized Decimal journals in canonical form.

The archived v1 additionally compared Python Decimal values to decoded strings.
That comparison is representation-dependent; full canonical/compressed hashes
and every independent source/accounting check remain unchanged here.
"""

import argparse
import hashlib
import json
import lzma
from pathlib import Path
import resource
import sys
import time

import pandas as pd

from tools.v2.evidence_archive import verify
from tools.v2.run_er_benchmark import pinned_inputs
from trading_agents.v2.execution_fidelity.marks import MarkBook
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import canonical
from trading_agents.v2.rule_execution.bundle import decode_case
from trading_agents.v2.rule_execution.replay import run_case
from trading_agents.v2.rule_execution.resources import guard


def reproduce(archive, manifest, resource_root, receipt):
    verify(archive, manifest)
    root = Path(".")
    er, cfg, source = pinned_inputs(root)
    env = json.loads(Path("configs/v2/er_envelope.json").read_text())
    before = guard(resource_root, env)
    index = json.loads(Path(".evidence/er-case-index.json").read_text())
    objects = {}
    for h, row in index["objects"].items():
        data = Path(".evidence/er-objects", h + ".xz").read_bytes()
        if (
            len(data) != row["bytes"]
            or hashlib.sha256(data).hexdigest() != row["sha256"]
        ):
            raise ValueError("restored section mismatch")
        objects[h] = data
    rows = []
    start = time.monotonic()
    with offline_runtime(ExecutionMode()):
        marks = MarkBook(pd.read_parquet(source / "marks.parquet").to_dict("records"))
        trades = pd.read_parquet(source / "trades.parquet").to_dict("records")
        fund = pd.read_parquet(source / "funding.parquet").to_dict("records")
        for scenario in ["B", "C"]:
            deadline = time.monotonic() + env["phase_seconds_max"]
            for case in er["run_family"]:
                guard(resource_root, env)
                tape = pd.read_parquet(
                    source / (case["run_id"] + "-decisions.parquet")
                ).to_dict("records")
                stats, bundle = run_case(
                    case,
                    cfg,
                    (marks, trades, fund, tape),
                    er["scenarios"][scenario],
                    scenario,
                    deadline,
                )
                name = stats["run_id"] + ".json.xz"
                expected = index["cases"][name]
                stored = decode_case(objects, expected)
                raw = (canonical(bundle) + "\n").encode()
                if (
                    canonical(bundle) != canonical(stored)
                    or hashlib.sha256(raw).hexdigest() != expected["canonical_sha256"]
                ):
                    raise ValueError("nonexact source reproduction " + name)
                if (
                    hashlib.sha256(lzma.compress(raw, preset=6)).hexdigest()
                    != expected["compressed_sha256"]
                ):
                    raise ValueError("nonexact original compressed bytes " + name)
                rows.append(
                    dict(
                        case=name,
                        canonical_sha256=expected["canonical_sha256"],
                        compressed_sha256=expected["compressed_sha256"],
                        states=stats["states"],
                        max_external_error=stats["max_external_error"],
                    )
                )
                print(
                    json.dumps(dict(case=name, source_reproduction="byte-exact")),
                    flush=True,
                )
                del stored, bundle, raw
    result = dict(
        cases=rows,
        case_count=len(rows),
        all_journals_source_reproduced=True,
        max_cashbook_error=max(float(r["max_external_error"]) for r in rows),
        seconds=time.monotonic() - start,
        peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        * (1 if sys.platform == "darwin" else 1024),
        before_stored_bytes=before["stored_bytes"],
        storage=guard(resource_root, env),
        new_market_requests=0,
        new_model_fits=0,
        usd=0,
        reproduction_scratch_disk_bytes=0,
    )
    receipt.parent.mkdir(parents=True, exist_ok=True)
    with receipt.open("x") as f:
        f.write(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in result.items() if k not in ["cases", "storage"]}, indent=2
        ),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--resource-root", type=Path, required=True)
    p.add_argument("--receipt", type=Path, required=True)
    a = p.parse_args()
    reproduce(a.archive, a.manifest, a.resource_root, a.receipt)
