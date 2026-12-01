from copy import deepcopy
import numpy as np
import pytest
from trading_agents.v2.execution_audit.frozen_capacity import restore_expert, job


def ridge():
    return dict(
        expert_id="momentum_linear",
        domain="price",
        kind="ridge",
        columns=[2],
        alpha=100.0,
        center=[2.0],
        scale=[2.0],
        y_center=0.1,
        limit=10.0,
        parameters=[0.2],
    )


def test_restore_frozen_ridge_matches_known_arithmetic_without_fit(monkeypatch):
    from trading_agents.v2.experts import FittedExpert

    monkeypatch.setattr(
        FittedExpert, "fit", lambda *args: pytest.fail("unexpected fit")
    )
    m = restore_expert(ridge())
    assert np.allclose(m.predict([[0, 0, 4, 0, 0, 0, 0]]), [0.3])
    row, metrics = job(dict(id="a", snapshot=ridge(), features=[[0, 0, 4, 0, 0, 0, 0]]))
    assert row["id"] == "a" and metrics["rss_bytes"] > 0


def test_restore_rejects_changed_schema_scale_and_bucket_order():
    s = ridge()
    for key, value in [("scale", [0]), ("columns", [1]), ("parameters", [1, 2])]:
        bad = deepcopy(s)
        bad[key] = value
        with pytest.raises(ValueError):
            restore_expert(bad)
    buckets = dict(
        s,
        expert_id="funding_buckets",
        domain="perpetual",
        kind="buckets",
        columns=[5],
        parameters=dict(edges=[1, 0], means=[0.1, 0.2, 0.3]),
    )
    with pytest.raises(ValueError):
        restore_expert(buckets)
    buckets["parameters"] = dict(edges=[0.0, 1.0], means=[0.1, 0.2, 0.3])
    assert np.allclose(restore_expert(buckets).predict([[0, 0, 0, 0, 0, 6, 0]]), [0.3])
