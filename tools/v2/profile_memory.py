"""Development-only function-cost profile; never a scientific promotion test."""

import argparse
import cProfile
from pathlib import Path
import pstats
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.competence import MemoryAggregator  # noqa: E402
from trading_agents.v2.learning import OnlineAggregator  # noqa: E402
from trading_agents.v2.continual_study import REGISTRY  # noqa: E402
from trading_agents.v2.synthetic import (  # noqa: E402
    generate,
    forecasts_at,
    outcome_at,
    INSTRUMENT,
    HOUR,
)
from trading_agents.v2.provenance import publish, digest, file_digest  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402


def exercise(stream, forecasts, outcomes, method):
    gate = (
        MemoryAggregator(REGISTRY, INSTRUMENT)
        if method == "memory"
        else OnlineAggregator(6, method)
    )
    trace = []
    for t in range(len(outcomes)):
        now = t * HOUR + 2
        if t >= 4:
            gate.update(str(t - 4), outcomes[t - 4], now)
        p, w = gate.predict(str(t), forecasts[t], stream.contexts[t], now)
        trace.append((p, w.tolist()))
    for t in range(len(outcomes), len(outcomes) + 4):
        gate.update(str(t - 4), outcomes[t - 4], t * HOUR + 2)
    return {
        "trace_sha256": digest(trace),
        "feedback_count": len(gate.scored),
        "memory_snapshot": gate.memory.snapshot() if method == "memory" else None,
    }


def run(output):
    if output.exists():
        raise ValueError("new profile directory required")
    rows = []
    for family in ("stationary", "abrupt", "no_context"):
        stream = generate(6000, family)
        forecasts = tuple(forecasts_at(stream, t) for t in range(512))
        outcomes = tuple(outcome_at(stream, t) for t in range(512))
        for method in ("fixed_share", "discounted", "memory"):
            profiler = cProfile.Profile()
            result = profiler.runcall(exercise, stream, forecasts, outcomes, method)
            stats = pstats.Stats(profiler)
            functions = []
            for (filename, line, function), (
                primitive,
                total,
                self_time,
                cumulative,
                _,
            ) in stats.stats.items():
                path = Path(filename)
                name = (
                    str(path.relative_to(ROOT))
                    if path.is_relative_to(ROOT)
                    else path.name
                )
                functions.append(
                    {
                        "file": name,
                        "line": line,
                        "function": function,
                        "primitive_calls": primitive,
                        "total_calls": total,
                        "self_seconds": self_time,
                        "cumulative_seconds": cumulative,
                    }
                )
            rows.append(
                {
                    "family": family,
                    "method": method,
                    "profiled_total_seconds": stats.total_tt,
                    "functions": sorted(
                        functions,
                        key=lambda r: (
                            -r["self_seconds"],
                            r["file"],
                            r["line"],
                            r["function"],
                        ),
                    ),
                    **result,
                }
            )
    publish(
        output,
        "profile.json",
        {
            "development_seed": 6000,
            "promotion_test": False,
            "fresh_resource_study_run": False,
            "instrumentation_overhead_included": True,
            "source_sha256": {
                str(p.relative_to(ROOT)): file_digest(p)
                for p in sorted((ROOT / "trading_agents/v2").glob("*.py"))
            },
            "rows": rows,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        run(args.output)
