from copy import deepcopy
import json
import numpy as np
import pytest
from trading_agents.v2.continual_study import routing_case
from trading_agents.v2.retention import (
    parameter_stream,
    parameter_case,
    eligible_rows,
    ridge,
    transfer_case,
    TransferProposal,
    SIGNATURE,
    HOUR,
)
from trading_agents.v2.contracts import Forecast, Outcome


def test_ridge_matches_independent_augmented_least_squares_and_purge():
    stream = parameter_stream(31, "aba")
    rows = list(range(96))
    expected = np.linalg.lstsq(
        np.vstack((stream.x[rows], np.eye(3))),
        np.r_[stream.y[rows] / 0.01, np.zeros(3)],
        rcond=None,
    )[0]
    np.testing.assert_allclose(ridge(stream, rows, 128), expected, atol=1e-14)
    assert eligible_rows(132)[-1] == 128 and eligible_rows(131)[-1] == 95
    for invalid in ([0, 0], [96], [127], [129]):
        with pytest.raises(ValueError, match="ineligible"):
            ridge(stream, invalid, 132)


def test_refit_schedule_exact_budget_and_future_label_invariance():
    stream = parameter_stream(32, "aba")
    a = parameter_case(32, "aba", True, stream)
    changed = deepcopy(stream)
    changed.y[300:] += 5
    b = parameter_case(32, "aba", True, changed)
    for name in a["metrics"]:
        np.testing.assert_array_equal(
            a["trace"]["predictions"][name][:176], b["trace"]["predictions"][name][:176]
        )
        fits = a["trace"]["fit_logs"][name]
        if name == "frozen":
            assert not fits
            continue
        assert len(fits) == 95 and fits[0]["decision_origin"] == 135
        assert all(len(r["rows"]) == len(set(r["rows"])) == 32 for r in fits)
        assert all(max(r["rows"]) <= r["latest_mature_origin"] for r in fits)
        assert all(not set(r["rows"]) & set(range(96, 128)) for r in fits)
        for raw in a["trace"]["forecasts"][name]:
            Forecast.model_validate(raw)
    for raw in a["trace"]["outcomes"]:
        Outcome.model_validate_json(json.dumps(raw))


def test_bank_is_actual_parameter_update_with_separate_capacity_and_probe():
    stream = parameter_stream(33, "aba")
    result = parameter_case(33, "aba", True, stream)
    logs = result["trace"]["fit_logs"]["bank"]
    assert len({r["version"] for r in logs}) > 1
    assert result["metrics"]["bank"]["parameter_capacity"] == 9
    assert result["metrics"]["rolling"]["parameter_capacity"] == 3
    altered = deepcopy(stream)
    altered.probe_y[:] = 999
    second = parameter_case(33, "aba", False, altered)
    for name in result["metrics"]:
        assert (
            result["metrics"][name]["prediction_sha256"]
            == second["metrics"][name]["prediction_sha256"]
        )


def validation_rows(proposal, y):
    def row(i):
        return {
            "origin": i,
            "x": [1, 1, 0],
            "outcome": y,
            "available_ms": (i + 4) * HOUR + 1,
            "prediction_ms": max(i, proposal.origin) * HOUR + 1,
            "recipient": float(0.01 * np.array([1, 1, 0]) @ proposal.checkpoint),
            "candidate": float(0.01 * np.array([1, 1, 0]) @ proposal.candidate),
        }

    return [row(i) for i in range(192, 224)], [row(i) for i in range(96, 124)]


def test_transfer_complete_mature_precommitted_validation_and_exact_rollback():
    proposal = TransferProposal([0, 1, 0], [0, -1, 0], 192)
    val, protected = validation_rows(proposal, 0.01)
    with pytest.raises(ValueError, match="complete"):
        proposal.decide(val[:-1], protected, 228 * HOUR)
    with pytest.raises(ValueError, match="mature"):
        proposal.decide(val, protected, 227 * HOUR + 1)
    invalid = deepcopy(val)
    invalid[0]["candidate"] = 0.01
    with pytest.raises(ValueError, match="provenance"):
        proposal.decide(invalid, protected, 227 * HOUR + 2)
    result = proposal.decide(val, protected, 227 * HOUR + 2)
    assert not result["accepted"] and result["rollback_exact"]
    np.testing.assert_array_equal(proposal.current, proposal.checkpoint)
    with pytest.raises(ValueError, match="complete"):
        proposal.decide(val, protected, 228 * HOUR)


def test_transfer_compatibility_and_acceptance_reference():
    with pytest.raises(ValueError, match="incompatible"):
        TransferProposal([0, 1, 0], [0, 1], 192)
    with pytest.raises(ValueError, match="incompatible"):
        TransferProposal(
            [0, 1, 0], [0, 1, 0], 192, donor_signature=SIGNATURE[:-1] + (1,)
        )
    proposal = TransferProposal([0, 1, 0], [0, 0, 0], 192)
    validation, protected = validation_rows(proposal, 0.008)
    result = proposal.decide(validation, protected, 227 * HOUR + 2)
    assert result["accepted"]
    np.testing.assert_allclose(proposal.current, [0, 0.8, 0])


def test_transfer_selection_is_independent_of_subsequent_evaluation():
    stream = parameter_stream(34, "no_context")
    first = transfer_case(34, "no_context", stream=stream)
    changed = deepcopy(stream)
    changed.y[228:260] += 5
    second = transfer_case(34, "no_context", stream=changed)
    a, b = first["attempts"][0], second["attempts"][0]
    assert a["eligible"] and b["eligible"]
    for key in (
        "accepted",
        "validation_mse",
        "protected_mse",
        "selected_sha256",
        "recipient_parameters",
    ):
        assert a[key] == b[key]
    assert a["evaluation_mse"] != b["evaluation_mse"]
    assert a["decision_ms"] < a["evaluation_start"] * HOUR
    assert not set(a["rows"][0] + a["rows"][1]) & set(range(96, 128))


def test_routing_budget_observed_feedback_and_deterministic_replay():
    a = routing_case(35, "missing", True)
    b = routing_case(35, "missing")
    for name, metrics in a["metrics"].items():
        assert metrics["trace_sha256"] == b["metrics"][name]["trace_sha256"]
        assert (
            metrics["observed_feedback_count"]
            == metrics["warmup_observations"] + metrics["test_observations"]
        )
        weights = np.asarray(a["trace"]["weights"][name])
        active = np.asarray(a["trace"]["active"][name])
        observed = np.asarray(a["trace"]["observed"][name])
        assert np.all(weights[~active] == 0) and not np.any(active & ~observed)
        if name in (
            "fixed",
            "pruned",
            "random",
            "round_robin",
            "archive",
            "memory_archive",
        ):
            assert np.max(active[128:].sum(axis=1)) <= 3
            assert np.max(observed[128:].sum(axis=1)) <= 4
            assert metrics["test_observations"] <= 384 * 4


def test_bootstrap_analysis_is_invariant_to_json_key_sorting():
    from tools.v2.run_continual import analysis
    from trading_agents.v2.provenance import canonical

    rows = []
    names = ("frozen", "rolling", "replay", "bank")
    for family in ("stationary", "aba", "abc", "no_context"):
        for seed in (31, 32, 33):
            rows.append(
                {
                    "seed": seed,
                    "family": family,
                    "metrics": {
                        name: {
                            "mse": (j + 1) * seed / 100,
                            "post_return_mse": (j + 1) / seed,
                            "cpu_seconds": 0.1,
                        }
                        for j, name in enumerate(names)
                    },
                }
            )
    first = analysis("parameters", rows)
    second = analysis("parameters", json.loads(canonical(rows)))
    assert canonical(first) == canonical(second)
