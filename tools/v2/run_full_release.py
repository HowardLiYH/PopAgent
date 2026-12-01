"""One frozen, guarded integration bundle; synthetic engineering only."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import time

from trading_agents.v2.full_pipeline.fixtures import integrated_fixture
from trading_agents.v2.full_pipeline.report import write_report
from trading_agents.v2.full_pipeline.runtime import Pipeline
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import canonical, digest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--config", type=Path, default=Path("configs/v2/full_release_frozen.json")
    )
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    if (
        subprocess.check_output(["git", "show", "HEAD:" + str(args.config)])
        != args.config.read_bytes()
    ):
        raise ValueError("commit protocol before acceptance")
    config = json.loads(args.config.read_text())
    storage = Path("configs/v2/full_remaining_storage.json")
    if (
        subprocess.check_output(["git", "show", "HEAD:" + str(storage)])
        != storage.read_bytes()
    ):
        raise ValueError("commit storage amendment")
    if shutil.disk_usage(".").free < 6000000000:
        raise BufferError("disk headroom")
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    rows, engines = {}, {}
    with offline_runtime(ExecutionMode()):
        for case in config["cases"]:
            name = case["id"]
            dest = args.output / name
            dest.mkdir()
            runtime, report = integrated_fixture(
                **case["arguments"], store_path=dest / "checkpoint.json"
            )
            state = runtime.checkpoint()
            assert canonical(Pipeline.restore(state).checkpoint()) == canonical(state)
            assert float(report["independent_equity_error"]) == 0
            (dest / "complete.json").write_text(canonical(state) + "\n")
            (dest / "summary.json").write_text(canonical(report) + "\n")
            write_report(runtime, dest / "report.html")
            rows[name] = report
            engines[name] = canonical(state["engine"])
            if time.monotonic() - start > 2700:
                raise TimeoutError("phase cap")
        for n in (1, 3, 5, 13):
            assert rows[f"{n}-cash"]["metrics"]["fills"] == 0
            assert not rows[f"{n}-cash"]["decision"]["approved"]
            assert rows[f"{n}-reference"]["decision"]["approved"]
        for domain in config["optional_domains"]:
            assert engines["3-reference"] == engines["without-" + domain]
        assert engines["3-reference"] == engines["3-price-only"]
        assert not rows["without-price"]["decision"]["approved"]
        assert rows["without-price"]["metrics"]["fills"] == 0
        base = rows["3-reference"]
        stress = rows["high-variance"]
        assert sum(abs(w) for w in stress["decision"]["weights"].values()) <= sum(
            abs(w) for w in base["decision"]["weights"].values()
        )
        assert float(rows["double-cost"]["account"]["fees"]) >= float(
            base["account"]["fees"]
        )
    receipt = dict(
        run_id=config["run_id"],
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        config_hash=digest(config),
        cases=rows,
        cases_passed=len(rows),
        optional_ablations_identical=True,
        minimal_full_execution_identical=True,
        seconds=time.monotonic() - start,
        evidence_bytes=sum(
            p.stat().st_size for p in args.output.rglob("*") if p.is_file()
        ),
        external_usd=0,
        market_requests=0,
        scientific_R11="deferred; no new eligible useful signal",
        scope="synthetic known truth; no financial efficacy or tier certification",
    )
    if receipt["seconds"] > 2700 or receipt["evidence_bytes"] > 20000000:
        raise RuntimeError("resource cap")
    (args.output / "results.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: v for k, v in receipt.items() if k != "cases"}, indent=2))


if __name__ == "__main__":
    main()
