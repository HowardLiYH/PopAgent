"""Rebuild source tables and all frozen replays from a fresh local archive restore."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import time

import pandas as pd

from trading_agents.v2.cross_asset.xpr.data import NativePrices
from trading_agents.v2.execution_fidelity.marks import MarkBook, parse_mark_zip
from trading_agents.v2.execution_fidelity.replay import run_case, fixed_fill_revaluation
from trading_agents.v2.guards import ExecutionMode, offline_runtime


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reproduce(output, receipt):
    start = time.monotonic()
    cfg = json.loads(Path("configs/v2/ef_benchmark_frozen.json").read_text())
    for p, h in cfg["original_inputs"].items():
        assert sha(Path(p)) == h, p
    root = Path(".evidence/ef-inputs-001")
    manifest = json.loads((root / "manifest.json").read_text())
    for p, r in manifest["files"].items():
        assert sha(root / p) == r["sha256"], p
    reference = Path(".evidence/ef-replay-001")
    expected_rows = json.loads(
        Path("artifacts/v2/ef3-replay-001/results.json").read_text()
    )
    expected = {r["original_run_id"]: r for r in expected_rows}
    assert len(expected) == 13
    original_bytes = sum(p.stat().st_size for p in reference.iterdir() if p.is_file())
    if shutil.disk_usage(output.parent).free - original_bytes < 6000000000:
        raise BufferError("reserve including retained reproduction output")
    output.mkdir(parents=True, exist_ok=False)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    if receipt.exists():
        raise FileExistsError("exclusive reproduction receipt")
    with offline_runtime(ExecutionMode()):
        mark_root = Path(".evidence/ef-marks-001")
        requests = json.loads((mark_root / "requests.json").read_text())["requests"]
        rows = []
        for r in requests:
            p = mark_root / r["name"]
            assert sha(p) == r["sha256"]
            if p.suffix == ".zip":
                assert Path(str(p) + ".CHECKSUM").read_text().split()[0] == r["sha256"]
                rows += parse_mark_zip(
                    p.read_bytes(),
                    r["symbol"],
                    r["month"],
                    r["sha256"],
                    r["received_at"],
                )
        pd.testing.assert_frame_equal(
            pd.DataFrame(rows), pd.read_parquet(root / "marks.parquet")
        )
        sources = json.loads((root / "trade_sources.json").read_text())
        instruments = json.loads(
            Path("artifacts/v2/xv-data-001/instruments.json").read_text()
        )
        native = NativePrices(sources, {s: instruments[s] for s in cfg["symbols"]})
        pd.testing.assert_frame_equal(
            native.frame, pd.read_parquet(root / "trades.parquet")
        )
        fund = pd.read_parquet(".evidence/xpr-funding-001/events.parquet")
        fund = fund[
            fund.symbol.isin(cfg["symbols"])
            & fund.effective_ms.ge(cfg["start_ms"])
            & fund.effective_ms.lt(cfg["end_ms"])
        ].copy()
        pd.testing.assert_frame_equal(
            fund.reset_index(drop=True),
            pd.read_parquet(root / "funding.parquet").reset_index(drop=True),
        )
        marks = MarkBook(rows)
        trades, funding = native.frame.to_dict("records"), fund.to_dict("records")
        receipts = []
        for case in cfg["run_family"]:
            tape_path = root / (case["run_id"] + "-decisions.parquet")
            assert (
                sha(tape_path)
                == cfg["original_inputs"][
                    ".evidence/xpr-replay-001-r2/" + tape_path.name
                ]
            )
            tape = pd.read_parquet(tape_path).to_dict("records")
            result = run_case(
                case, cfg, (marks, trades, funding, tape), output, start + 2700
            )
            want = expected[case["run_id"]]
            assert result == {k: want[k] for k in result}, case["run_id"]
            with gzip.open(
                ".evidence/xpr-replay-001-r2/" + case["run_id"] + ".json.gz", "rt"
            ) as f:
                old = json.load(f)
            fixed, daily, stats = fixed_fill_revaluation(old, marks, cfg)
            assert stats == want["fixed_fill"]
            pd.testing.assert_frame_equal(
                fixed.reset_index(drop=True),
                pd.read_parquet(reference / (result["run_id"] + "-fixed-fill.parquet")),
            )
            pd.testing.assert_frame_equal(
                daily.reset_index(drop=True),
                pd.read_parquet(
                    reference / (result["run_id"] + "-fixed-fill-daily.parquet")
                ),
            )
            matched = []
            for p in sorted(output.glob(result["run_id"] + "*")):
                original = reference / p.name
                if p.name.endswith(".json.gz"):
                    with gzip.open(p, "rb") as a, gzip.open(original, "rb") as b:
                        left, right = a.read(), b.read()
                    assert left == right, p.name
                    h = hashlib.sha256(left).hexdigest()
                    method = "decompressed exact command bundle"
                else:
                    assert p.read_bytes() == original.read_bytes(), p.name
                    h, method = sha(p), "byte-identical"
                matched.append(dict(path=p.name, sha256=h, method=method))
            receipts.append(
                dict(run_id=result["run_id"], result="exact", files=matched)
            )
            print(
                json.dumps(dict(reproduced=result["run_id"], files=len(matched))),
                flush=True,
            )
    value = dict(
        source_rebuild="39 mark ZIPs/checksums, 39 native trade ZIPs, cached funding and all original daily weight tapes",
        source_tables="exact",
        cases=receipts,
        market_requests=0,
        new_model_fits=0,
        usd=0,
        seconds=time.monotonic() - start,
        retained_output=str(output),
        retained_bytes=sum(p.stat().st_size for p in output.iterdir()),
    )
    receipt.write_text(json.dumps(value, indent=2) + "\n")
    print(json.dumps({k: v for k, v in value.items() if k != "cases"}, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--receipt", type=Path, required=True)
    args = ap.parse_args()
    reproduce(args.output, args.receipt)
