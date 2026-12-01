from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from trading_agents.v2.cross_asset.panel import DAY, DELAY, HOUR
from trading_agents.v2.cross_asset.xpr.risk import (
    NativeRiskPanel,
    RiskForecast,
    covariance,
)


def forecast():
    return RiskForecast(
        "binance",
        "usdsm",
        "BTCUSDT",
        "R0",
        "V0ewma",
        "trade_log_rv_24h",
        100 * DAY,
        DAY,
        100 * DAY - HOUR,
        100 * DAY,
        "modeled",
        99 * DAY,
        98 * DAY,
        101 * DAY,
        "a" * 64,
        "b" * 64,
        "c" * 64,
        "history_based",
        0.001,
        None,
    )


def test_risk_contract_guards():
    f = forecast()
    assert f.eligible(f.origin_ms) and not f.eligible(f.expires_ms)
    for updates in (
        {"variance": -1},
        {"variance": float("nan")},
        {"variance": None},
        {"feature_end_ms": f.origin_ms - DELAY},
        {"max_label_maturity_ms": f.training_cutoff_ms},
        {"target": "return"},
        {"training_cutoff_ms": f.origin_ms + 1},
    ):
        with pytest.raises(ValueError):
            replace(f, **updates)
    assert replace(f, variance=None, abstention="missing").variance is None


@pytest.mark.parametrize("n", [1, 3, 5, 13])
def test_covariance_dimensions_and_psd(n):
    r = 0.8 * np.ones((n, n)) + 0.2 * np.eye(n)
    v = np.arange(1, n + 1) * 0.0001
    s = covariance(v, r)
    assert np.allclose(np.diag(s), v)
    assert np.linalg.eigvalsh(s).min() > 0
    with pytest.raises(ValueError):
        covariance(v, r[:-1])
    if n > 1:
        r[0, 1] = r[1, 0] = 4
        with pytest.raises(ValueError):
            covariance(v, r)


def fixture():
    t = np.arange(0, 100 * DAY + HOUR, HOUR)
    rows = []
    for s, f in [("A", 0.001), ("B", 0.002)]:
        rows.extend(
            {
                "symbol": s,
                "boundary_ms": int(x),
                "close": float(np.exp(np.sin(x / DAY) * f + x / DAY * 0.001)),
                "volume": 1,
                "trades": 1,
            }
            for x in t
        )
    return pd.DataFrame(rows), {"A": {}, "B": {}}


def test_maturity_gap_and_future_mutation():
    frame, meta = fixture()
    panel = NativeRiskPanel(frame, meta)
    t = 80 * DAY
    r, used = panel.correlation(["A", "B"], t)
    assert len(used) == 60 and max(used) + DAY + DELAY < t
    frame.loc[frame.boundary_ms >= t, "close"] *= 8
    mutated = NativeRiskPanel(frame, meta)
    assert np.array_equal(r, mutated.correlation(["A", "B"], t)[0])
    assert np.array_equal(panel.signs(["A", "B"], t), mutated.signs(["A", "B"], t))
    missing = frame[~((frame.symbol == "B") & (frame.boundary_ms == 20 * DAY + HOUR))]
    assert 20 * DAY not in NativeRiskPanel(missing, meta).daily(["A", "B"])
    assert panel.correlation(["A", "B"], 30 * DAY)[0] is None
    assert panel.correlation(["A", "B"], 30 * DAY + DELAY)[0] is None
    assert panel.correlation(["A", "B"], 30 * DAY + DELAY + 1)[0] is not None


def test_launch_and_no_activity_excluded():
    frame, meta = fixture()
    meta["B"] = {"launch_ms": 10 * DAY + HOUR // 2, "launch_uncertainty_seconds": 0}
    frame.loc[
        (frame.symbol == "A") & (frame.boundary_ms == 50 * DAY + HOUR), "trades"
    ] = 0
    panel = NativeRiskPanel(frame, meta)
    assert 10 * DAY not in panel.daily(["A", "B"])
    assert 50 * DAY not in panel.daily(["A", "B"])
    assert panel.signs(["A", "B"], 65 * DAY).tolist() == [0, 0]


def test_archived_fit_identity_and_age_switch(tmp_path):
    import json
    from trading_agents.v2.cross_asset.xpr.risk import ArchivedProvider, digest

    t = int(pd.Timestamp("2026-05-01", tz="UTC").timestamp() * 1000)
    fit = {
        "id": "a" * 64,
        "source_hash": "b" * 64,
        "cutoff": t,
        "max_maturity": t - DAY,
    }
    key = digest({"source": fit["source_hash"], "fit": fit})
    row = {
        "symbol": "A",
        "origin": t,
        "V1": 0.01,
        "V3": 0.02,
        "V0ewma": 0.03,
        "V1_fit": key,
        "V3_fit": key,
        "x0": -1.0,
        "x1": -1.0,
        "x2": -1.0,
        "last": 0.03,
        "ewma": 0.03,
    }
    for name in ("cross", "legacy"):
        pd.DataFrame([row]).to_parquet(tmp_path / (name + ".parquet"))
    pd.DataFrame(
        [{"symbol": "A", "target_valid": True, "maturity": t - DAY}]
    ).to_parquet(tmp_path / "daily_examples.parquet")
    (tmp_path / "fits.jsonl").write_text(json.dumps(fit) + "\n")
    meta = {
        "A": {
            "venue": "binance",
            "namespace": "usdsm",
            "asset_class": "equity",
            "launch_ms": t - 119 * DAY,
        }
    }
    provider = ArchivedProvider(tmp_path, meta)
    assert provider.forecast("cross", "A", t, "R1").variance == 0.01
    assert provider.forecast("cross", "A", t, "R2").variance == 0.02
    meta["A"]["launch_ms"] = t - 120 * DAY
    assert provider.forecast("cross", "A", t, "R2").variance == 0.01
    meta["A"]["launch_uncertainty_seconds"] = 86400
    assert (
        provider.forecast("cross", "A", t, "R2").abstention
        == "ambiguous_120_day_threshold"
    )
    fit["max_maturity"] = t
    provider.fits[key] = fit
    with pytest.raises(ValueError, match="immature"):
        provider.forecast("cross", "A", t, "R1")
