"""Independent numerical/causal boundaries for the fixed PC evaluation."""

import socket
import numpy as np
import pandas as pd
import pytest
from trading_agents.v2.paper_control.diagnostic import (
    TAU,
    S_MAX,
    BASKET,
    scale,
    loss,
    diagnostic,
    allocations,
)
from trading_agents.v2.paper_control.study import eligible_origins
from trading_agents.v2.cross_asset.xpr.risk import NativeRiskPanel, covariance
from trading_agents.v2.guards import ExecutionMode, offline_runtime


def test_analytic_minimum_against_independent_grid():
    grid = np.linspace(0, 0.75, 100001)
    for z in (0.0, 1e-8, 1e-5, 0.001, 0.1):
        objective = np.square(grid * np.sqrt(z) / (0.1 / np.sqrt(365)) - 1)
        assert loss(scale(z), z) <= objective.min() + 1e-12
        if z > 0:
            assert abs(float(scale(z)) - grid[np.argmin(objective)]) <= 0.75 / 100000


def test_zero_proxy_and_cap_equivalence():
    a, b = diagnostic(1e-9, 0), diagnostic(2e-9, 0)
    assert a["J"] == a["oracle_J"] == 1 and a["regret"] == 0
    assert a["scale"] == b["scale"] == S_MAX
    assert a["normalized_qlike"] is None
    assert diagnostic(1e-9, 1e-10)["regret"] == 0


def test_uncapped_relation_is_not_qlike():
    h, y = 0.01, 0.04
    row = diagnostic(h, y)
    assert not row["capped"] and not row["oracle_capped"]
    assert row["regret"] == pytest.approx((np.sqrt(y / h) - 1) ** 2)
    assert row["regret"] != pytest.approx(row["normalized_qlike"])
    assert row["normalized_qlike"] - row["regret"] == pytest.approx(
        2 * (np.sqrt(y / h) - 1 - np.log(np.sqrt(y / h)))
    )


@pytest.mark.parametrize("h", [0, -1, float("nan"), float("inf")])
def test_nonpositive_invalid_forecast(h):
    with pytest.raises(ValueError):
        diagnostic(h, 0.001)


def test_psd_direction_and_common_caps():
    v = np.array([0.0001, 0.001, 0.01])
    r = 0.8 * np.ones((3, 3)) + 0.2 * np.eye(3)
    a = allocations(v, r)
    assert np.linalg.eigvalsh(covariance(v, r)).min() > 0
    assert np.allclose(np.asarray(a["fixed_weights"]) / BASKET, scale(a["h"]))
    assert not np.allclose(np.asarray(a["weights"]) / np.sum(a["weights"]), BASKET)
    for key in ("weights", "fixed_weights"):
        w = np.array(a[key])
        assert (w >= 0).all() and (w <= 0.25).all() and w.sum() <= 1
        assert w @ np.asarray(a["covariance"]) @ w <= TAU**2 + 1e-16
    with pytest.raises(ValueError):
        covariance(v, np.array([[1, 2, 0], [2, 1, 0], [0, 0, 1]]))


def test_correlation_future_mutation_and_calendar_gap():
    hour = 3600000
    day = 24 * hour
    frame = pd.DataFrame(
        [
            dict(
                symbol=s,
                boundary_ms=t,
                close=np.exp(0.0001 * i * (1 + k % 2) + 0.001 * np.sin(i / 17 + k)),
                volume=1,
                trades=1,
            )
            for k, s in enumerate(("A", "B", "C"))
            for i, t in enumerate(range(0, 100 * day + hour, hour))
        ]
    )
    panel = NativeRiskPanel(frame, {})
    origin = 80 * day
    r, times = panel.correlation(("A", "B", "C"), origin)
    changed = frame.copy()
    changed.loc[changed.boundary_ms >= origin, "close"] *= 3
    r2, times2 = NativeRiskPanel(changed, {}).correlation(("A", "B", "C"), origin)
    assert np.array_equal(r, r2) and times == times2
    assert all(t + day + 300000 < origin for t in times)
    changed = frame[~frame.boundary_ms.eq(70 * day + hour)]
    gap = NativeRiskPanel(changed, {})
    assert 70 * day not in gap.daily(("A", "B", "C"))
    assert len(gap.prices) == len(panel.prices)


def test_common_missing_forecast_holds_all_without_compressing_calendar():
    origin = 1735689600000
    frame = pd.DataFrame(
        [
            dict(
                symbol=s,
                origin=origin,
                target=1.0,
                target_valid=True,
                **{m: 1.0 for m in ("B0", "B1", "B2", "B4", "B5", "MR-S")},
            )
            for s in ("BTCUSDT", "ETHUSDT", "SOLUSDT")
        ]
    )
    frame.loc[0, "MR-S"] = np.nan

    class Panel:
        def daily(self, s):
            return {origin: np.eye(3)}

        def correlation(self, s, t):
            return np.eye(3), [t - 86400000 * 2]

    days = eligible_origins(frame, Panel())
    assert len(days) == 365 and not any(d["operational_eligible"] for d in days)
    assert days[0]["origin"] == origin and days[-1]["origin"] == origin + 364 * 86400000


def test_offline_transport_is_denied():
    with offline_runtime(ExecutionMode()):
        with pytest.raises(PermissionError):
            socket.create_connection(("example.com", 443))
