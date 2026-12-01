import pytest

from trading_agents.v2.full_pipeline.microstructure import (
    HOUR,
    flow_window,
    book_features,
)


def test_flow_missing_is_not_zero_and_future_does_not_change_feature():
    origin = 48 * HOUR
    bars = {
        t: dict(volume_base=10, taker_buy_base=6, trades=2)
        for t in range(origin - 24 * HOUR, origin, HOUR)
    }
    value = flow_window(bars, origin)
    assert value["flow_feature"] == pytest.approx(0.2)
    assert value["info_available_ms"] < origin
    bars[origin] = dict(volume_base=999, taker_buy_base=0, trades=10)
    assert flow_window(bars, origin) == value
    bars.pop(origin - HOUR)
    assert flow_window(bars, origin) is None
    bars[origin - HOUR] = dict(volume_base=0, taker_buy_base=0, trades=0)
    assert flow_window(bars, origin) is None


def test_l2_microprice_units_and_invalid_book():
    r = book_features([(99, 3)], [(101, 1)])
    assert r == {"mid": 100, "spread": 2, "microprice": 100.5, "depth_imbalance": 0.5}
    assert book_features([(99, 300)], [(101, 100)]) == r
    with pytest.raises(ValueError):
        book_features([(101, 1)], [(100, 1)])
    with pytest.raises(ValueError):
        book_features([], [(100, 1)])
