import numpy as np
import pandas as pd
import pytest
from trading_agents.v2.cached import COLUMNS, features, validate_frame


def frames():
    index = pd.date_range("2023-12-25", periods=240, freq="h", tz="UTC")
    price = np.arange(240, dtype=float) + 100
    mark = pd.DataFrame(
        {c: price.copy() for c in ("open", "high", "low", "close")}, index=index
    )
    trade = mark.copy()
    trade["volume"] = 1000.0
    funding = pd.DataFrame(
        {"last_funding_rate": 0.0008, "funding_interval_hours": 8}, index=index[::8]
    )
    return {"mark": mark, "trade": trade, "funding": funding}


def test_features_exact_horizon_closed_bar_and_lagged_funding():
    data = frames()
    result = features(data)
    origin = result.index[50]
    assert origin == data["mark"].index[50] + pd.Timedelta(hours=1)
    assert result.loc[origin, "outcome"] == pytest.approx(154 / 150 - 1)
    assert result.loc[origin, "funding_per_hour"] == pytest.approx(0.0001)
    assert result.loc[origin, "decision_time"] == origin + pd.Timedelta(
        minutes=5, milliseconds=1
    )
    assert result.loc[origin, "label_available"] == origin + pd.Timedelta(
        hours=4, minutes=5
    )


def test_future_mutation_and_gaps_not_filled():
    data = frames()
    a = features(data)
    changed = {k: v.copy() for k, v in data.items()}
    changed["mark"].iloc[150:] = 1e6
    changed["trade"].iloc[150:] = 1e6
    b = features(changed)
    pd.testing.assert_frame_equal(
        a.iloc[:150][list(COLUMNS)], b.iloc[:150][list(COLUMNS)]
    )
    missing = frames()
    missing["mark"] = missing["mark"].drop(missing["mark"].index[100])
    gap = features(missing)
    assert not gap.eligible_features.iloc[100]
    assert not gap.eligible_outcome.iloc[96]
    absent = frames()
    absent["funding"] = absent["funding"].iloc[:1]
    assert not features(absent).eligible_features.iloc[100]


def test_invalid_dates_and_training_boundary():
    data = frames()
    invalid = data["mark"].copy()
    invalid.index = invalid.index.tz_localize(None)
    with pytest.raises(ValueError):
        validate_frame(invalid, "mark")
    result = features(data)
    cut = pd.Timestamp("2024-01-01", tz="UTC")
    training = result[result.label_available < cut]
    assert (training.index + pd.Timedelta(hours=4) < cut).all()


def test_features_available_before_forecast_and_decision():
    f = features(frames())
    assert (f.feature_available < f.decision_time).all()
    assert (f.feature_available <= f.decision_time - pd.Timedelta(milliseconds=1)).all()
