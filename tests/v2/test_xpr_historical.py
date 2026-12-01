import numpy as np

from trading_agents.v2.cross_asset.panel import HOUR, DELAY
from trading_agents.v2.cross_asset.xpr.data import FundingRecord, NativePrices
from trading_agents.v2.cross_asset.xpr.historical import settlement


def test_proxy_and_verified_events_cannot_be_spliced():
    p = object.__new__(NativePrices)
    p.valid_times = {"A": np.array([HOUR, 2 * HOUR, 3 * HOUR])}
    p.closes = {("A", i * HOUR): str(100 + i) for i in (1, 2, 3)}
    r = FundingRecord(
        "A",
        3 * HOUR + 1,
        ".0001",
        "105",
        "Regular",
        8,
        "a" * 64,
        "fixture",
        1,
        "event1",
        999999999,
    )
    proxy = settlement(r, "native_trade_proxy", p)
    verified = settlement(r, "verified_funding_trade_valuation", p)
    assert proxy["reference"] == "102" and verified["reference"] == "105"
    assert proxy["schema"] != verified["schema"] and proxy["kind"] != verified["kind"]
    assert proxy["known_ms"] == r.effective_ms + DELAY
    assert proxy["effective_ms"] == 3 * HOUR + 1
    assert proxy["source_event_id"] == verified["source_event_id"] == "event1"
