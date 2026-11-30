import numpy as np
import pytest
from trading_agents.v2.experts import (
    REGISTRY,
    FittedExpert,
    eligible_forecasts,
    domain_equal_weights,
)
from test_foundation import BTC, forecast


def test_four_distinct_models_train_only_and_missing_rejection():
    rng = np.random.default_rng(55)
    x = rng.normal(size=(200, 7))
    y = 0.01 * x[:, 0] + 0.003 * (x[:, 5] > 0)
    models = [FittedExpert(s).fit(x[:100], y[:100]) for s in REGISTRY]
    before = [m.snapshot() for m in models]
    values = np.column_stack([m.predict(x[100:]) for m in models])
    assert values.shape == (100, 4) and np.isfinite(values).all()
    for i in range(4):
        for j in range(i):
            assert not np.allclose(values[:, i], values[:, j])
    changed = x[100:].copy()
    changed[90:] += 100
    for model in models:
        assert np.array_equal(model.predict(x[100:190]), model.predict(changed[:90]))
    assert before == [m.snapshot() for m in models]
    with pytest.raises(ValueError):
        models[0].predict(np.full((1, 7), np.nan))


def test_optional_late_missing_fallback_and_unequal_domains():
    good = forecast()
    late = forecast(forecast_id="late", produced_ms=2)
    accepted, reasons = eligible_forecasts(
        (good, late, None), 2, BTC, "mark_return_4h", 0
    )
    assert accepted == (good, None, None) and reasons[0] is None
    assert np.allclose(
        domain_equal_weights(("a", "a", "b"), [True] * 3), [0.25, 0.25, 0.5]
    )
    assert np.allclose(
        domain_equal_weights(("a", "a", "b"), [False, False, True]), [0, 0, 1]
    )
    assert not domain_equal_weights(("a", "b"), [False, False]).any()
