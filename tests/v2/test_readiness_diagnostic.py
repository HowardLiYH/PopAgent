import numpy as np
import pandas as pd
import pytest
from trading_agents.v2.source_clarification.readiness import (
    DAY,
    paired_daily_differences,
    dependence_diagnostic,
)


def losses():
    return pd.DataFrame(
        [
            dict(
                symbol=s, origin=i * DAY, scope="local", variant=v, Q=float(i + offset)
            )
            for i in range(4)
            for s, offset in [("BTCUSDT", 1), ("ETHUSDT", 3)]
            for v in ("price", "information")
        ]
    )


def test_date_pairing_does_not_count_assets_as_independent():
    dates, diff = paired_daily_differences(losses(), "local", "information")
    assert len(dates) == 4
    np.testing.assert_array_equal(diff, np.zeros(4))
    assert dependence_diagnostic(diff, 1)["effective_dates_diagnostic"] is None
    assert (
        dependence_diagnostic([-1e-16, 1e-16, -2e-16, 2e-16], 1)[
            "effective_dates_diagnostic"
        ]
        is None
    )


def test_incomplete_pairs_duplicates_and_calendar_gaps_fail_closed():
    x = losses()
    bad = x.copy()
    bad.loc[bad.origin == 3 * DAY, "origin"] = 4 * DAY
    for frame in [x.iloc[1:], pd.concat([x, x.iloc[:1]]), bad]:
        with pytest.raises(ValueError):
            paired_daily_differences(frame, "local", "information")


def test_hac_against_independent_quadratic_form_and_scaling():
    x = np.array([-3.0, -1.0, 1.0, 3.0, 2.0, -2.0])
    lag = 2
    kernel = np.maximum(
        1 - np.abs(np.subtract.outer(np.arange(len(x)), np.arange(len(x)))) / (lag + 1),
        0,
    )
    centered = x - x.mean()
    expected_lrv = centered @ kernel @ centered / len(x)
    got = dependence_diagnostic(x, lag)
    assert got["long_run_variance"] == pytest.approx(expected_lrv)
    shifted = dependence_diagnostic(7 * x + 100, lag)
    assert got["effective_dates_diagnostic"] == pytest.approx(
        shifted["effective_dates_diagnostic"]
    )


def test_hand_calculations_positive_and_negative_dependence():
    positive = dependence_diagnostic([-1, -1, 1, 1], 1)
    assert positive["effective_dates_diagnostic"] == pytest.approx(3.2)
    negative = dependence_diagnostic([-1, 1, -1, 1], 1)
    assert negative["effective_dates_diagnostic"] == pytest.approx(16)
    assert negative["exceeds_observed"]
    for x, lag in [([1, np.nan, 2], 1), ([1, 2], 2), ([1, 2], -1)]:
        with pytest.raises(ValueError):
            dependence_diagnostic(x, lag)
