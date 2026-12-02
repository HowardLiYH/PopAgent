import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import pytest

from trading_agents.v2.moe_research.model import CorrectionModel, softmax
from trading_agents.v2.moe_research.features import Scaling, mature_training
from trading_agents.v2.moe_research.lifecycle import (
    MatureFeedback,
    SpecialistContract,
    DomainObservation,
)
from trading_agents.v2.moe_research.system import SharedExpert, SharedSpecialistSystem
from trading_agents.v2.moe_research.integration import offline_demo, research_registry
from trading_agents.v2.provenance import canonical

DAY = 86400000


def config():
    c = json.loads(Path("configs/v2/mr_frozen.json").read_text())
    c["epochs"] = 3  # fixture-only optimizer calls, not an experimental configuration
    return c


@pytest.mark.parametrize("kind", ["B4", "B5", "MR-S"])
def test_analytic_gradient_matches_every_parameter(kind):
    rng = np.random.default_rng(52)
    x, c = rng.normal(size=(8, 3)), rng.normal(size=(8, 9))
    base, target = np.exp(rng.normal(-5, 0.2, 8)), np.exp(rng.normal(-5, 0.3, 8))
    model = CorrectionModel(kind, config(), 7)
    _, analytic, _ = model.loss_gradient(x, c, base, target)
    for name, p in model.blocks.items():
        for index in np.ndindex(p.value.shape):
            original = p.value[index]
            p.value[index] = original + 1e-6
            plus = model.loss_gradient(x, c, base, target)[0]
            p.value[index] = original - 1e-6
            minus = model.loss_gradient(x, c, base, target)[0]
            p.value[index] = original
            assert analytic[name][index] == pytest.approx(
                (plus - minus) / 2e-6, abs=2e-8
            )


def test_true_sparse_dispatch_and_soft_dispatch():
    model = CorrectionModel("MR-S", config(), 5)
    model.blocks["router"].value[:] = 0
    calls = []

    def features(i):
        calls.append(i)
        if i != 0:
            raise AssertionError("inactive head feature work executed")
        return np.array([0.1, 0.2, 0.3])

    record = model.infer_one(lambda: 0.002, np.zeros(9), features, mode="top1")
    assert record["requested"] == record["actual"] == calls == [0]
    assert record["shared_calls"] == 1
    dense = model.infer_one(
        lambda: 0.002, np.zeros(9), lambda i: np.zeros(3), mode="soft"
    )
    assert dense["actual"] == [0, 1, 2]
    assert sum(dense["weights"]) == pytest.approx(1)
    masked = model.infer_one(
        lambda: 0.002,
        np.zeros(9),
        lambda i: np.zeros(3),
        mode="top1",
        eligible=[False, True, True],
    )
    assert masked["actual"] == [1]


def test_missing_shared_and_specialists_fall_back_without_fabricated_calls():
    model = CorrectionModel("MR-S", config(), 6)

    def forbidden(i):
        raise AssertionError("ineligible head executed")

    none = model.infer_one(lambda: None, np.zeros(9), forbidden)
    assert none["variance"] is None and none["actual"] == []
    fallback = model.infer_one(
        lambda: 0.002, np.zeros(9), forbidden, eligible=[False] * 3
    )
    assert fallback["variance"] == 0.002 and fallback["actual"] == []
    invalid = model.infer_one(
        lambda: 0.002, np.zeros(9), lambda i: [float("nan")] * 3, mode="top1"
    )
    assert (
        invalid["variance"] == 0.002
        and invalid["actual"] == []
        and len(invalid["feature_calls"]) == 1
    )
    context_missing = model.infer_one(lambda: 0.002, np.full(9, np.nan), forbidden)
    assert context_missing["fallback"] == "shared_only"


def test_scores_and_extreme_corrections_stay_positive():
    assert np.isfinite(softmax([[10000, -10000, 0]])).all()
    model = CorrectionModel("MR-S", config(), 8)
    for head in model.heads:
        head.parameters.value[:] = 1e6
    p, _ = model.predict(np.ones((2, 3)), np.ones((2, 9)), np.array([1e-12, 10.0]))
    assert (p > 0).all() and (p <= 10).all()
    with pytest.raises(ValueError):
        softmax([[np.inf, 0]])


def test_independent_optimizer_states_and_exact_restore_continuation():
    model = CorrectionModel("MR-S", config(), 8)
    x, c = np.ones((10, 3)), np.ones((10, 9))
    base, target = np.full(10, 0.001), np.full(10, 0.002)
    before = [h.parameters.value.copy() for h in model.heads]
    receipt = model.fit(x, c, base, target, deadline=time.monotonic() + 10)
    assert receipt["parameter_count"] == 42
    assert all(
        not np.array_equal(a, h.parameters.value) for a, h in zip(before, model.heads)
    )
    assert not np.shares_memory(
        model.heads[0].parameters.first, model.heads[1].parameters.first
    )
    restored = CorrectionModel.restore(json.loads(canonical(model.state())))
    assert canonical(restored.state()) == canonical(model.state())
    for m in [model, restored]:
        m.fit(x, c, base, target, deadline=time.monotonic() + 10)
    assert canonical(restored.state()) == canonical(model.state())
    assert CorrectionModel("B4", config(), 8).parameter_count == 43
    assert CorrectionModel("B5", config(), 8).parameter_count == 12


def test_scaling_uses_training_only():
    x, c = np.arange(12).reshape(4, 3), np.arange(36).reshape(4, 9)
    scaling = Scaling.fit(x, c)
    before = canonical(scaling.state())
    scaling.transform(np.ones((1, 3)) * 1e8, np.ones((1, 9)) * 1e8)
    assert canonical(scaling.state()) == before


def test_prequential_future_mutation_cannot_change_earlier_predictions():
    from trading_agents.v2.moe_research.study import prequential

    rows = fixture_rows()
    rows["feature_valid"] = True
    rows["target_valid"] = True
    cutoffs = [0, 40 * DAY, 80 * DAY, 120 * DAY]
    earlier, _ = prequential(rows, cutoffs, deadline=time.monotonic() + 10)
    mutated = rows.copy()
    mutated.loc[mutated.origin >= 80 * DAY, "target"] *= 1000
    later, _ = prequential(mutated, cutoffs, deadline=time.monotonic() + 10)
    eligible = earlier.origin < 80 * DAY
    np.testing.assert_equal(
        earlier.loc[eligible, "oof_base"].to_numpy(),
        later.loc[eligible, "oof_base"].to_numpy(),
    )
    observed = earlier[np.isfinite(earlier.oof_base)]
    assert (observed.oof_max_maturity < observed.oof_cutoff).all()
    assert (observed.oof_cutoff <= observed.origin).all()


def test_mature_observed_only_feedback_and_idempotency():
    model = CorrectionModel("MR-S", config(), 9)
    prediction = model.infer_one(
        lambda: 0.002, np.zeros(9), lambda i: np.zeros(3), mode="top1"
    )
    feedback = MatureFeedback()
    feedback.register("a", 0, DAY, prediction, model.fingerprint, "a" * 64)
    with pytest.raises(ValueError, match="immature"):
        feedback.release("a", 0.003, DAY, DAY)
    with pytest.raises(ValueError, match="duplicate"):
        feedback.register("a", 0, DAY, prediction, model.fingerprint, "a" * 64)
    result = feedback.release("a", 0.003, DAY + 1, DAY)
    assert len(result["observed_head_losses"]) == 1
    assert result["inactive_feedback"] == "unobserved"
    assert feedback.training_records(DAY) == []
    assert len(feedback.training_records(DAY + 2)) == 1
    assert feedback.release("a", 0.003, DAY + 2, DAY) == result
    with pytest.raises(ValueError, match="conflicting"):
        feedback.release("a", 0.004, DAY + 2, DAY)
    assert MatureFeedback.restore(feedback.state()).state() == feedback.state()


def test_domain_units_and_availability():
    for domain in [
        "price",
        "funding",
        "positioning",
        "microstructure",
        "liquidation",
        "options",
        "cross_market",
    ]:
        SpecialistContract(domain, domain, ("x",))
    with pytest.raises(ValueError, match="incompatible"):
        SpecialistContract("return", "price", ("x",), target="direction")
    assert not DomainObservation("options", None, 0, 1, "a" * 64, "missing").eligible(
        10
    )
    assert not DomainObservation("price", (1.0,), 0, 10, "a" * 64).eligible(10)
    assert DomainObservation("price", (1.0,), 0, 9, "a" * 64).eligible(10)


def fixture_rows():
    rows = []
    for t in range(120):
        for i, s in enumerate(["BTCUSDT", "ETHUSDT"]):
            rows.append(
                dict(
                    symbol=s,
                    origin=t * DAY,
                    maturity=(t + 1) * DAY + 300000,
                    feature_end=t * DAY - 3600000,
                    feature_start=(t - 30) * DAY - 3600000,
                    x0=-6 + 0.2 * np.sin(t),
                    x1=-6 + 0.1 * np.cos(t),
                    x2=-6 + 0.1 * i,
                    target=0.002 * (1 + 0.1 * np.sin(t)),
                    age_days=np.nan,
                    age_bucket="UNKNOWN",
                    asset_class="crypto",
                )
            )
    return pd.DataFrame(rows)


def test_trained_system_integrates_existing_risk_ledger_and_feedback():
    rows = fixture_rows()
    first = SharedExpert.train(rows[rows.maturity < 40 * DAY], 40 * DAY)
    train = rows[(rows.origin >= 40 * DAY) & (rows.maturity < 102 * DAY)].copy()
    train["oof_base"] = first.predict(train)
    train["oof_cutoff"] = 40 * DAY
    train["oof_max_maturity"] = first.fit.max_maturity
    train["oof_fit"] = first.fit.identifier()
    shared = SharedExpert.train(rows[rows.maturity < 102 * DAY], 102 * DAY)
    system = SharedSpecialistSystem.train(
        shared, train, 102 * DAY, config(), 8, deadline=time.monotonic() + 10
    )
    restored = SharedSpecialistSystem.restore(json.loads(canonical(system.state())))
    test = rows[rows.origin == 103 * DAY]
    a = system.infer(test.iloc[[0]])
    b = restored.infer(test.iloc[[0]])
    assert a["variance"] == b["variance"]
    assert canonical(system.state()) == canonical(restored.state())
    assert not research_registry(system).entries["mr_variance"].enabled_for_research
    result = offline_demo(system, test)
    assert result["default_registry_unchanged"] and result["metrics"]["fills"] > 0
    assert result["metrics"]["outcomes"] == 2
    assert float(result["independent_cashbook_error"]) < 1e-18
    assert all(
        len(r["observed_head_losses"]) == 1
        for r in result["mature_feedback"]["observed"].values()
    )
    mutated = train.copy()
    mutated.loc[mutated.index[0], "maturity"] = 102 * DAY
    with pytest.raises(ValueError, match="immature"):
        mature_training(mutated, 102 * DAY)
    mutated = train.copy()
    mutated["oof_max_maturity"] = mutated.origin
    with pytest.raises(ValueError, match="noncausal"):
        mature_training(mutated, 102 * DAY)
    future = test.copy()
    future["feature_end"] = future.origin
    with pytest.raises(ValueError, match="future"):
        system.infer(future.iloc[[0]])
