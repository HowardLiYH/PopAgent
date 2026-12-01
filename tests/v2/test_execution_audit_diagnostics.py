from decimal import Decimal
import pytest
from trading_agents.v2.execution_audit.diagnostics import (
    HOUR,
    DELAY,
    quantity_flags,
    reduction_compatible,
    notional_flag,
    fee_charge,
    scheduled_minimum,
    latest_available_hour,
    volume_ratio,
)


def test_quantity_offset_lattice_and_unknown_step_stay_distinct():
    assert not quantity_flags(".005", ".003", "1", ".002")["off_step"]
    assert quantity_flags(".004", ".003", "1", ".002")["off_step"]
    assert quantity_flags(".001", ".003", "1", None)["below_minimum"]
    assert quantity_flags(".005", ".003", "1", None)["off_step"] is None
    with pytest.raises(ValueError):
        quantity_flags("0", "0", "1", ".001")


def test_market_notional_uses_mark_and_only_explicit_valid_reduce_only_exemption():
    assert notional_flag(".001", "90000", "100")
    assert not notional_flag(".001", "110000", "100")
    assert reduction_compatible("-.001", ".01")
    assert not notional_flag("-.001", "90000", "100", reduce_only=True, position=".01")
    with pytest.raises(ValueError, match="reverse"):
        notional_flag("-.02", "90000", "100", reduce_only=True, position=".01")
    assert notional_flag("1", "100", None) is None


def test_fee_charge_is_executed_notional_not_margin_or_order_direction():
    assert fee_charge("-2", "100", ".0005") == Decimal(".1")
    with pytest.raises(ValueError):
        fee_charge("2", "NaN", ".0005")


def test_revised_scheduled_boundary_not_superseded_date():
    scenario = dict(
        scheduled_change_ms=9 * HOUR, obsolete_ms=2 * HOUR, before="1", after=".01"
    )
    assert scheduled_minimum(5 * HOUR, scenario) == "1"
    assert scheduled_minimum(9 * HOUR, scenario) == ".01"


def test_most_recent_closed_bar_is_unavailable_until_publication_delay():
    rows = {
        ("BTCUSDT", 0): dict(boundary_ms=HOUR, volume="10"),
        ("BTCUSDT", HOUR): dict(boundary_ms=2 * HOUR, volume="1000"),
    }
    assert latest_available_hour("BTCUSDT", 2 * HOUR, rows)["volume"] == "10"
    assert latest_available_hour("BTCUSDT", 2 * HOUR + DELAY, rows)["volume"] == "10"
    assert (
        latest_available_hour("BTCUSDT", 2 * HOUR + DELAY + 1, rows)["volume"] == "1000"
    )
    assert volume_ratio("1", latest_available_hour("BTCUSDT", 2 * HOUR, rows)) == 0.1
    assert volume_ratio("1", None) is None
    assert volume_ratio("1", dict(volume="0")) is None
