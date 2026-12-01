"""Hand arithmetic, causal cutoffs, cap isolation, fixed ridge and paired inference."""

import json
import socket
import time

import numpy as np
import pandas as pd
import pytest

from trading_agents.v2.cross_asset.models import (
    design,
    fit_model,
    normalized_qlike,
    predict,
    qlike,
)
from trading_agents.v2.cross_asset.panel import (
    DAY,
    DELAY,
    HOUR,
    age_bucket,
    daily_examples,
    validate_frame,
)
from trading_agents.v2.cross_asset.runner import cap_history, run_study
from trading_agents.v2.cross_asset.statistics import block_interval, compare

BASE = int(pd.Timestamp("2020-01-01", tz="UTC").timestamp() * 1000)
INSTRUMENT = {
    "symbol": "A",
    "asset_class": "crypto",
    "cohort": "core",
    "venue": "fixture",
    "namespace": "test",
    "currency": "USD",
    "quantity_unit": "coin",
    "launch_ms": None,
}


def bars(days=110, step=0.001):
    t = np.arange(days * 24 + 1)
    return pd.DataFrame(
        {
            "boundary_ms": BASE + t * HOUR,
            "close": np.exp(t * step),
            "volume": 1.0,
            "trades": 1,
            "symbol": "A",
            "venue": "fixture",
            "namespace": "test",
        }
    )


def examples():
    a = daily_examples(bars(), INSTRUMENT)
    b = daily_examples(bars(step=0.002), {**INSTRUMENT, "symbol": "B"})
    return pd.concat([a, b], ignore_index=True)


def test_exact_24_return_target_and_feature_boundary():
    g = daily_examples(bars(), INSTRUMENT).set_index("origin")
    row = g.loc[BASE + 40 * DAY]
    assert row.target == pytest.approx(24 * 0.001**2, abs=1e-17)
    assert row["last"] == pytest.approx(row.target, abs=1e-17)
    assert row.feature_end == row.name - HOUR
    assert row.feature_start == row.name - HOUR - 30 * DAY
    assert row.maturity == row.name + DAY + DELAY
    assert not bool(g.iloc[-1].target_valid)


def test_future_and_boundary_t_mutation_cannot_change_origin_features():
    raw = bars()
    t = BASE + 50 * DAY
    before = daily_examples(raw, INSTRUMENT).set_index("origin").loc[t]
    raw.loc[raw.boundary_ms.ge(t), "close"] *= np.exp(
        np.arange(raw.boundary_ms.ge(t).sum()) * 0.001 + 0.1
    )
    after = daily_examples(raw, INSTRUMENT).set_index("origin").loc[t]
    np.testing.assert_array_equal(
        before[["x0", "x1", "x2", "ewma"]], after[["x0", "x1", "x2", "ewma"]]
    )
    assert after.target != before.target


@pytest.mark.parametrize("kind", ["gap", "zero_volume", "zero_trades"])
def test_all_25_endpoints_required(kind):
    raw = bars()
    t = BASE + 50 * DAY
    idx = raw.index[raw.boundary_ms.eq(t + 12 * HOUR)][0]
    if kind == "gap":
        raw = raw.drop(idx)
    else:
        raw.loc[idx, "volume" if kind == "zero_volume" else "trades"] = 0
    result = daily_examples(raw, INSTRUMENT).set_index("origin")
    assert not result.loc[t, "target_valid"]
    assert result.loc[t - DAY, "target_valid"]


def test_flat_traded_returns_remain_zero_and_duplicates_fail():
    raw = bars(step=0)
    assert daily_examples(raw, INSTRUMENT).target.dropna().eq(0).all()
    assert len(validate_frame(pd.concat([raw, raw]))) == len(raw)
    conflict = raw.iloc[:1].copy()
    conflict["close"] = 3.0
    with pytest.raises(ValueError, match="conflicting"):
        validate_frame(pd.concat([raw, conflict]))


def test_prelisting_uncertainty_is_not_cached_age():
    instrument = {**INSTRUMENT, "launch_ms": BASE, "launch_uncertainty_seconds": 86400}
    g = daily_examples(bars(), instrument)
    assert not g.iloc[0].target_valid
    assert not g.iloc[1].target_valid
    assert age_bucket(BASE + 60 * DAY, instrument)[0] == "UNKNOWN"
    assert age_bucket(BASE + 61 * DAY, instrument)[0] == "60-120"
    assert age_bucket(BASE + 61 * DAY, INSTRUMENT)[0] == "UNKNOWN"


def training():
    frame = examples()
    cutoff = BASE + 100 * DAY
    return frame[
        frame.feature_valid & frame.target_valid & frame.maturity.lt(cutoff)
    ].copy(), cutoff


def test_label_exact_maturity_rejected_and_fit_only_standardization():
    train, cutoff = training()
    fit = fit_model(train, "V4", cutoff)
    np.testing.assert_allclose(fit.mean, train[["x0", "x1", "x2"]].mean())
    bad = train.copy()
    bad.loc[bad.index[0], "maturity"] = cutoff
    with pytest.raises(ValueError, match="unmatured"):
        fit_model(bad, "V4", cutoff)
    assert fit.max_maturity < cutoff


def test_ridge_stationarity_smearing_and_unseen_asset():
    train, cutoff = training()
    fit = fit_model(train, "V4", cutoff)
    x = design(
        train,
        fit.columns,
        fit.mean,
        fit.scale,
        fit.groups,
        fit.group_field,
        fit.group_width,
    )
    beta = np.array(fit.coefficients)
    residual = np.log(train.target.to_numpy()) - x @ beta
    penalty = np.array([0.0, 0.01, 0.01, 0.01] + [0.1] * (len(beta) - 4))
    np.testing.assert_allclose(x.T @ residual / len(train), penalty * beta, atol=1e-10)
    assert fit.smear == pytest.approx(np.exp(residual).mean())
    ev = train.iloc[:1].copy()
    ev["symbol"] = "UNSEEN"
    ev["origin"] = cutoff
    values, clips = predict(fit, ev)
    shared = design(ev, fit.columns, fit.mean, fit.scale) @ beta[:4]
    assert values[0] == pytest.approx(np.exp(shared[0]) * fit.smear)
    assert not clips[0]


def test_constant_local_reference_and_capacity_minimum():
    train, cutoff = training()
    one = train[train.symbol.eq("A")]
    assert fit_model(one.iloc[:29], "V1", cutoff) is None
    assert fit_model(one, "V2", cutoff) is None
    fit = fit_model(one, "V1", cutoff)
    ev = one.iloc[:1].assign(origin=cutoff)
    assert predict(fit, ev)[0][0] == pytest.approx(24e-6, rel=1e-8)


def test_cap_removes_target_old_context_and_warmup_from_all_training():
    frame = examples()
    cutoff = BASE + 100 * DAY
    capped = cap_history(frame, "A", cutoff, 60)
    start = cutoff - 60 * DAY
    assert not capped.loc[
        capped.symbol.eq("A") & capped.feature_start.lt(start), "feature_valid"
    ].any()
    early_donor = capped[capped.symbol.eq("B") & capped.feature_start.lt(start)]
    assert early_donor.cross0.isna().all()
    valid = capped[
        capped.symbol.eq("A") & capped.feature_valid & capped.maturity.lt(cutoff)
    ]
    assert len(valid) < 30  # 60 raw days is not 60 usable HAR labels.


def test_deterministic_restart_and_monthly_no_future(tmp_path):
    frame = examples()
    kwargs = dict(
        name="fixture",
        start="2020-03-01",
        end="2020-03-31",
        source_hash="fixture",
        root=tmp_path,
        deadline=time.monotonic() + 60,
    )
    a, fits, _ = run_study(frame, **kwargs)
    b, again, _ = run_study(frame, **kwargs)
    pd.testing.assert_frame_equal(a, b)
    assert fits == again
    assert all(f["max_maturity"] < f["cutoff"] for f in fits)
    assert all(
        json.loads(p.read_text())["source_hash"] == "fixture"
        for p in (tmp_path / "fits").glob("*.json")
    )


def test_qlike_zero_scale_and_positive_identity():
    y = np.array([0.0, 0.2, 2.0])
    a, b = np.array([0.1, 0.4, 1.0]), np.array([0.3, 0.2, 3.0])
    d = qlike(a, y) - qlike(b, y)
    np.testing.assert_allclose(d, qlike(a * 100, y * 100) - qlike(b * 100, y * 100))
    q = normalized_qlike(a, y)
    assert np.isnan(q[0])
    np.testing.assert_allclose(q[1:], qlike(a[1:], y[1:]) - np.log(y[1:]) - 1)


def test_calendar_blocks_series_alignment_empty_dates_and_small_n():
    dates = pd.Series(BASE + np.arange(100) * DAY, index=np.arange(100) + 500)
    effects = pd.Series(np.ones(100) * -0.25, index=dates.index)
    result = block_interval(dates, effects)
    assert result["interval"] == pytest.approx([-0.25, -0.25])
    assert result["blocks"] == 7
    assert block_interval(dates[:10], effects[:10])["interval"] is None
    holes = block_interval(dates[::2], effects[::2])
    assert holes["calendar_days"] == 99 and holes["observed_dates"] == 50


def test_primary_exact_triple_mask_retains_zero():
    frame = pd.DataFrame(
        {
            "symbol": ["A", "B", "A"],
            "origin": [BASE, BASE, BASE + DAY],
            "target": [0.0, 0.2, 1.0],
            "target_valid": True,
            "V1": [0.1, 0.1, 1.0],
            "V3": [np.nan, 0.1, 1.0],
            "V4": [0.1, 0.2, 1.0],
        }
    )
    a = compare(frame, "V4", "V1", triple=True)
    b = compare(frame, "V4", "V3", triple=True)
    assert a["paired_rows"] == b["paired_rows"] == 2
    assert compare(frame, "V4", "V1")["paired_rows"] == 3


def test_suite_network_is_denied():
    with pytest.raises(Exception):
        socket.create_connection(("example.com", 443))
