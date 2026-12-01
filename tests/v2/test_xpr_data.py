import numpy as np
import pytest

from trading_agents.v2.cross_asset.panel import HOUR, DELAY
from trading_agents.v2.cross_asset.xpr.data import (
    FundingRecord,
    NativePrices,
    funding_coverage,
)


def record(t, rate="-.0001", reference=None):
    return FundingRecord(
        "A", t, rate, reference, "UNKNOWN", 8, "a" * 64, "fixture", 0, str(t), 999999999
    )


def test_distinct_same_hour_records_and_unknown_type():
    rows = [
        record(0),
        record(8 * HOUR + 1),
        record(8 * HOUR + 2000),
        record(16 * HOUR + 1),
    ]
    c = funding_coverage(rows, ["A"], 0, 24 * HOUR)["A"]
    assert c["records"] == 4 and c["same_hour_extra_records"] == 1
    assert c["unknown_classification"] == 4 and c["eligible_nominal_proxy"]
    assert not c["verified_funding_eligible"]
    assert not funding_coverage(rows[:-1], ["A"], 0, 24 * HOUR)["A"][
        "eligible_nominal_proxy"
    ]
    with pytest.raises(ValueError):
        record(0, rate="NaN")
    with pytest.raises(ValueError):
        record(0, reference="0")


def test_funding_proxy_strict_availability_and_missing_hour():
    p = object.__new__(NativePrices)
    p.valid_times = {"A": np.array([HOUR, 2 * HOUR, 3 * HOUR])}
    p.closes = {("A", i * HOUR): str(100 + i) for i in (1, 2, 3)}
    assert p.funding_proxy("A", 3 * HOUR + DELAY) == (2 * HOUR, "102")
    assert p.funding_proxy("A", 3 * HOUR + DELAY + 1) == (3 * HOUR, "103")
    assert p.funding_proxy("A", 5 * HOUR) is None
    # A future same-hour close is never used for a settlement immediately after open.
    assert p.funding_proxy("A", 3 * HOUR + 1) == (2 * HOUR, "102")


def test_four_hour_gap_is_not_zero_or_eight_hour_complete():
    from dataclasses import replace

    rows = [replace(record(h * HOUR + 1), interval_hours=4) for h in (0, 8, 12, 16, 20)]
    coverage = funding_coverage(rows, ["A"], 0, 24 * HOUR)["A"]
    assert coverage["missing_nominal"] == [4 * HOUR]
    assert not coverage["eligible_nominal_proxy"]
    assert coverage["eligible_suffix_start_ms"] == 24 * HOUR
