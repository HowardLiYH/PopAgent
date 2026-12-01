"""Reject internally inconsistent exports even when trace hashes are recomputed."""

from copy import deepcopy
import numpy as np
import pytest
from trading_agents.v2.provenance import digest
from trading_agents.v2.synthetic import generate, forecasts_at, outcome_at
from tools.v2.run_memory_resource import METHODS, execute
from tools.v2.audit_memory_resource import audit_record


@pytest.fixture(scope="module")
def record():
    stream = generate(6000, "missing")
    forecasts = tuple(forecasts_at(stream, t) for t in range(512))
    outcomes = tuple(outcome_at(stream, t) for t in range(512))
    results = {m: execute(stream, forecasts, outcomes, m) for m in METHODS}
    return {
        "contexts": stream.contexts.tolist(),
        "expert_predictions": stream.predictions.tolist(),
        "outcomes": stream.outcomes.tolist(),
        "mask": stream.mask.tolist(),
        "regimes_evaluation_only": stream.regimes.tolist(),
        "traces": {m: results[m]["trace"] for m in METHODS if m != "fast_memory"},
        "fast_memory_trace_reference": "memory",
        "fast_memory_trace_sha256": results["fast_memory"]["identities"][
            "trace_sha256"
        ],
        "summary": {
            "all_five_repeats_identical": True,
            "exact_original_fast_equivalence": True,
            "methods": {
                m: {
                    "identities": results[m]["identities"],
                    "metrics": results[m]["metrics"],
                    "median_cpu_seconds": 0.5,
                    "timings": [
                        {
                            "repeat": r,
                            "position_in_order": (METHODS.index(m) - r) % 4,
                            "total_cpu_seconds": 0.5,
                            "cpu_phases": {
                                phase: 0.1
                                for phase in (
                                    "construct",
                                    "warmup",
                                    "evaluation",
                                    "drain",
                                    "export_hashing",
                                )
                            },
                        }
                        for r in range(5)
                    ],
                }
                for m in METHODS
            },
        },
    }


def test_reference_export_and_resource_phases_are_accepted(record):
    audit_record(record, 0)


@pytest.mark.parametrize(
    "corruption", ("prediction", "missing_weight", "mse", "cpu", "repeat_order")
)
def test_corrupt_trace_or_resource_export_is_rejected(record, corruption):
    value = deepcopy(record)
    saved = value["summary"]["methods"]["fixed_share"]
    if corruption == "prediction":
        value["traces"]["fixed_share"][130][0] += 0.01
    elif corruption == "missing_weight":
        t, j = np.argwhere(~np.asarray(value["mask"]))[0]
        value["traces"]["fixed_share"][t][j + 1] = 0.1
    elif corruption == "mse":
        saved["metrics"]["mse"] *= 1.1
    elif corruption == "cpu":
        saved["timings"][0]["cpu_phases"]["export_hashing"] = 0
    else:
        saved["timings"][1]["position_in_order"] = 0
    saved["identities"]["trace_sha256"] = digest(value["traces"]["fixed_share"])
    with pytest.raises(ValueError):
        audit_record(value, 0)
