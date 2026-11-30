"""Reproduce an immutable local fixture twice; export event-level evidence."""

import argparse
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.config import Artifact, RunManifest  # noqa: E402
from trading_agents.v2.data import load_fixture  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import canonical, digest, file_digest, publish  # noqa: E402
from trading_agents.v2.replay import replay  # noqa: E402


def run(fixture, output, revision):
    if output.exists():
        raise ValueError("new run directory required")
    source, metadata, events = load_fixture(fixture)
    config = {
        "run_id": "v2-tiny-btc-20261130",
        "policies": ["no_trade", "two_mark_trend"],
        "initial": "10000",
        "fee_rate": "0.00045",
        "slippage": "0.0002",
        "latency_ms": 1,
        "target_quantity_base": "0.01",
        "purpose": "engineering",
        "primary": "Decimal equity reconciliation and deterministic artifacts",
        "frozen_before_replay": True,
    }
    output.mkdir(parents=True)
    publish(output, "config.json", config)
    # Copy all manifest-verified inputs so the exported run is self contained.
    import shutil

    shutil.copytree(fixture, output / "fixture")
    summaries = []
    for policy in config["policies"]:
        a = replay(events, metadata, policy=policy)
        b = replay(events, metadata, policy=policy)
        if canonical(a) != canonical(b):
            raise ArithmeticError("replay not deterministic")
        publish(output, policy + ".json", a)
        summaries.append(
            {
                "policy": policy,
                "sha256": digest(a),
                "identical_runs": True,
                "forecasts": len(a["forecasts"]),
                "fills": len(a["fills"]),
                "mature_outcomes": len(a["outcomes"]),
                "risk_rejections": sum(not r.approved for r in a["risk"]),
                "bridge": a["bridge"],
            }
        )
    publish(output, "summary.json", summaries)
    inputs = tuple(
        Artifact(
            path=str(p.relative_to(output)),
            sha256=file_digest(p),
            size_bytes=p.stat().st_size,
        )
        for p in sorted((output / "fixture").iterdir())
    )
    artifacts = tuple(
        Artifact(path=p.name, sha256=file_digest(p), size_bytes=p.stat().st_size)
        for p in sorted(output.iterdir())
        if p.is_file()
    )
    source_hash = digest(
        {
            str(p.relative_to(ROOT)): file_digest(p)
            for directory in ("trading_agents/v2", "tools/v2")
            for p in sorted((ROOT / directory).glob("*.py"))
        }
    )
    manifest = RunManifest(
        run_id=config["run_id"],
        config_sha256=digest(config),
        source_revision=revision,
        source_tree_sha256=source_hash,
        dependency_versions=("python=" + platform.python_version(),),
        seed=20261130,
        ordering=source.ordering,
        availability_basis="observed",
        dataset=inputs,
        artifacts=artifacts,
        limitations=source.limitations
        + ("No matured four-hour labels in sparse short fixture",),
    )
    publish(output, "manifest.json", manifest)
    manifest.verify(output)
    return summaries


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixture", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--revision", required=True)
    args = p.parse_args()
    with offline_runtime(ExecutionMode()):
        print(canonical(run(args.fixture, args.output, args.revision)))
