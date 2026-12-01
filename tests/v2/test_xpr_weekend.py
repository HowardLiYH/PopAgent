from datetime import date
import json
from pathlib import Path

import numpy as np
import pandas as pd

from trading_agents.v2.cross_asset.xpr.weekend import (
    local_ms,
    weekend_schedule,
    trade_return,
    slope,
)


def test_calendar_dst_and_holiday_exclusion():
    cfg = json.loads(Path("configs/v2/xpr_frozen.json").read_text())
    rows = weekend_schedule(cfg)
    excluded = {r["weekend"]: r["reason"] for r in rows if r["reason"]}
    assert excluded == {
        "2026-05-22": "holiday_adjacent_or_early",
        "2026-06-19": "holiday_adjacent_or_early",
        "2026-07-03": "holiday_adjacent_or_early",
        "2026-09-04": "holiday_adjacent_or_early",
        "2026-10-30": "outside_endpoint_window",
    }
    assert len([r for r in rows if not r["reason"]]) == 25
    assert pd.Timestamp(local_ms(date(2026, 10, 23), 20), unit="ms", tz="UTC").hour == 0
    assert pd.Timestamp(local_ms(date(2026, 11, 6), 20), unit="ms", tz="UTC").hour == 1


def test_signed_simple_returns_costs_and_nonleverage():
    class Prices:
        pass

    flat = trade_return(1, "100", "100", "100", 1, [], Prices(), 1, 2)
    assert flat["traded"] and flat["price_after_cost_return"] < -0.00119
    assert flat["proxy_accounted_return"] == flat["price_after_cost_return"]
    more = trade_return(1, "100", "100", "100", 2, [], Prices(), 1, 2)
    assert more["price_after_cost_return"] < flat["price_after_cost_return"]
    short = trade_return(-1, "100", "100", "90", 1, [], Prices(), 1, 2)
    assert 0 < short["price_after_cost_return"] < 0.1
    gap = trade_return(1, "100", "200", "200", 1, [], Prices(), 1, 2)
    assert not gap["traded"] and gap["rejection"] == "entry_margin_gap"
    assert not trade_return(0, "100", "100", "100", 1, [], Prices(), 1, 2)["traded"]


def test_intercept_regression_returns_slope_not_carry_ratio():
    frame = pd.DataFrame(
        {"W": [-0.02, -0.01, 0.01, 0.02] * 2, "symbol": ["A"] * 4 + ["B"] * 4}
    )
    frame["future"] = 0.004 - 0.3 * frame.W + np.where(frame.symbol == "B", 0.002, 0)
    assert np.isclose(slope(frame, "future", True), -0.3)
