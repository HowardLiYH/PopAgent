"""Network-free minimal BTC or N-instrument synthetic integration CLI."""

import argparse
import json
from pathlib import Path

from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import canonical
from trading_agents.v2.full_pipeline.fixtures import integrated_fixture
from trading_agents.v2.full_pipeline.report import write_report
from trading_agents.v2.full_pipeline.capabilities import Registry


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets", type=int, choices=[1, 3, 5, 13], default=1)
    parser.add_argument("--reference-fixture", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--registry", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    with offline_runtime(ExecutionMode()):
        runtime, report = integrated_fixture(
            args.assets,
            policy="fixed_reference" if args.reference_fixture else "cash",
            store_path=args.output / "checkpoint.json",
            full_domains=args.reference_fixture,
            registry=Registry.restore(json.loads(args.registry.read_text()))
            if args.registry
            else None,
        )
        (args.output / "summary.json").write_text(canonical(report) + "\n")
        (args.output / "complete.json").write_text(
            canonical(runtime.checkpoint()) + "\n"
        )
        write_report(runtime, args.output / "report.html")
    print(canonical(report))


if __name__ == "__main__":
    main()
