import numpy as np
import pandas as pd
import pytest

from trading_agents.v2.cross_asset.panel import DAY, HOUR
from trading_agents.v2.options_intelligence.study import rolling_study


def sample():
    rows = []
    for i in range(48):
        for j, s in enumerate(["BTCUSDT", "ETHUSDT"]):
            t = (20000 + i) * DAY
            rows.append(
                {
                    "symbol": s,
                    "origin": t,
                    "maturity": t + DAY + 300000,
                    "feature_end": t - HOUR,
                    "feature_start": t - 30 * DAY - HOUR,
                    "target_valid": True,
                    "target": 0.001 + (0.0001 * (i % 7)) + j * 0.0002,
                    "asset_class": "crypto",
                    "x0": -7 + np.sin(i) / 10,
                    "x1": -7 + np.cos(i) / 10,
                    "x2": -7 + np.sin(i / 10) / 10,
                    "own1": -7 + np.cos(i / 2) / 10,
                    "newinfo": np.sin(i / 3),
                    "info_available_ms": t - HOUR + 300000,
                }
            )
    return pd.DataFrame(rows)


def test_new_feature_study_is_strictly_past_only():
    frame = sample()
    p, fits, _ = rolling_study(
        frame, ["BTCUSDT", "ETHUSDT"], "newinfo", minimum_days=31
    )
    cutoff = p.origin.min()
    changed = frame.copy()
    changed.loc[changed.origin >= cutoff, "target"] *= 1000
    q, _, _ = rolling_study(changed, ["BTCUSDT", "ETHUSDT"], "newinfo", minimum_days=31)
    assert np.array_equal(
        p[p.origin == cutoff].forecast, q[q.origin == cutoff].forecast
    )
    assert all(f["max_maturity"] < f["cutoff"] for f in fits)
    assert len(set(p.groupby(["scope", "variant"]).size())) == 1
    tied = frame.copy()
    tied.loc[0, "info_available_ms"] = tied.loc[0, "origin"]
    with pytest.raises(ValueError, match="unavailable"):
        rolling_study(tied, ["BTCUSDT", "ETHUSDT"], "newinfo", minimum_days=31)


def test_static_extra_capacity_does_not_invent_information():
    p, _, _ = rolling_study(
        sample(),
        ["BTCUSDT", "ETHUSDT"],
        "newinfo",
        minimum_days=31,
        include_static=True,
    )
    wide = p.pivot(
        index=["origin", "symbol", "scope"], columns="variant", values="forecast"
    )
    assert np.allclose(wide.price, wide.static, rtol=1e-12, atol=1e-15)
