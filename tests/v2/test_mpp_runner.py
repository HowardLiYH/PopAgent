"""Check study estimands and primary lock without touching primary seeds."""

import json
import numpy as np
import pytest
from tools.v2.run_mpp import execute, inputs, planning, authorize_primary


def test_episode_matches_direct_metrics_and_complete_feedback():
    stream, forecasts, outcomes, common = inputs(79, "missing", "remapped")
    result = execute(stream, forecasts, outcomes, "uniform_past")
    y = np.asarray(result["trace"])[128:, 0]
    error = (y - stream.outcomes[128:]) ** 2
    assert result["metrics"]["mse"] == pytest.approx(error.mean(), abs=1e-15)
    assert result["metrics"]["recurrence_mse"] == pytest.approx(
        error[stream.regimes[128:] == 0].mean(), abs=1e-15
    )
    assert result["identities"]["feedback_count"] == 512
    assert result["storage"]["posterior_count"] == 513
    assert common["common_input_cpu"] > 0


def test_power_gate_is_variance_sensitive_and_not_observed_effect_power():
    from trading_agents.v2.synthetic import FAMILIES

    rows = []
    for seed in range(12):
        for family in FAMILIES:
            if family == "stationary":
                continue
            methods = {
                x: {"metrics": {"recurrence_mse": 1.0}}
                for x in ("uniform_past", "decaying_past")
            }
            methods["fast_memory"] = {
                "metrics": {"recurrence_mse": 0.98 + (seed - 5.5) * 0.0001}
            }
            rows.append(
                {
                    "seed": seed,
                    "family": family,
                    "condition": "clean",
                    "methods": methods,
                }
            )
    assert planning(rows)["gate"] == "PASS"
    for row in rows:
        row["methods"]["fast_memory"]["metrics"]["recurrence_mse"] = (
            0.98 + (row["seed"] - 5.5) * 0.05
        )
    assert planning(rows)["gate"] == "UNDERPOWERED"
    for value in planning(rows)["comparisons"]:
        assert value["assumed_true_ratio"] == 0.98
        assert value["decision_boundary"] == 0.99


def test_primary_rejects_failed_or_changed_design(tmp_path):
    design = tmp_path / "design"
    design.mkdir()
    (design / "planning.json").write_text(
        json.dumps({"gate": "UNDERPOWERED", "primary_permitted_by_design": False})
    )
    (design / "manifest.json").write_text(
        json.dumps({"source_sha256": {}, "files": {}})
    )
    receipt = tmp_path / "publication.json"
    receipt.write_text("{}")
    with pytest.raises(PermissionError):
        authorize_primary(design, receipt, {})
