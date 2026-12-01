from copy import deepcopy
from dataclasses import replace
from decimal import Decimal
import json
from pathlib import Path

import pytest
from tools.v2.fetch_free_settlement import validate
from trading_agents.v2.source_clarification.settlement import (
    Event,
    conditional_cashflows,
    published_expressions,
    us_schedule,
)


def event():
    return Event(
        "one",
        "TEST",
        100,
        "Special",
        "-0.01",
        "100",
        "actual_event_mark",
        "positive_long_pays",
        "underlying",
        "USDT",
        True,
        True,
        0,
        1000,
        "a" * 64,
    )


def test_raw_source_expressions_disagree_and_have_no_default():
    faq = "faq_20261001"
    clearing = "clearing_73A_observed_20261201"
    assert published_expressions(faq, "cash", 100, 1) == Decimal("-0.01")
    assert published_expressions(clearing, "cash", 100, 1) == Decimal(1) / 99
    assert published_expressions(faq, "stock", 100, ratio="0.1") == -Decimal(1) / 11
    assert published_expressions(clearing, "stock", 100, ratio="0.1") == Decimal("-0.1")
    assert published_expressions(faq, "combined", 100, 1, "0.1") == Decimal("-0.1")
    assert (
        published_expressions(clearing, "combined", 100, 1, "0.1")
        == (Decimal(1) / 99) / 10
    )
    for source, m, d in [("auto", 100, 1), (clearing, 1, 1), (faq, "NaN", 1)]:
        with pytest.raises(ValueError):
            published_expressions(source, "cash", m, d)


def test_source_schedule_discrepancy_and_dst():
    faq = us_schedule("faq_20261001", "2026-09-18")
    clearing = us_schedule("clearing_73A_observed_20261201", "2026-09-18")
    assert faq["special_after_regular"] == "2026-09-18T00:00:00+00:00"
    assert faq["hourly_effective"] != clearing["hourly_effective"]
    assert faq["restore_interval"] != clearing["restore_interval"]
    winter = us_schedule("faq_20261001", "2026-12-18")
    assert winter["special_after_regular"] == "2026-12-18T01:00:00+00:00"


def test_conditional_dividend_identity_and_distinct_same_time_events():
    e = event()
    regular = replace(e, event_id="regular", kind="Regular", rate="0.002")
    out = conditional_cashflows([e, e, regular], {"TEST": [(0, "3")]})
    assert len(out) == 2
    assert sum(Decimal(x["cashflow"]) for x in out) == Decimal("2.4")
    assert conditional_cashflows([e], {"TEST": [(0, "-3")]})[0]["cashflow"] == "-3.00"
    with pytest.raises(ValueError, match="conflicting event"):
        conditional_cashflows([e, replace(e, rate="-0.02")], {"TEST": [(0, 3)]})


def test_ineligible_event_fields_never_default_to_faq_or_proxy():
    for changes in [
        dict(reference=None),
        dict(reference="NaN"),
        dict(reference_kind="close"),
        dict(kind="UNKNOWN"),
        dict(rights_verified=False),
        dict(rules_resolved=False),
        dict(rule_to_ms=100),
        dict(rate_convention="unknown"),
        dict(quantity_unit="contracts"),
        dict(timing_exact=False),
    ]:
        with pytest.raises(ValueError):
            conditional_cashflows([replace(event(), **changes)], {"TEST": [(0, 3)]})


def test_event_ordering_unknown_positions_and_future_mutation():
    e = event()
    with pytest.raises(ValueError, match="not zero"):
        conditional_cashflows([e], {})
    with pytest.raises(ValueError, match="same-time"):
        conditional_cashflows([e], {"TEST": [(0, 0), (100, 3)]})
    history = {"TEST": [(0, 0), (101, 3), (500, 999)]}
    out = conditional_cashflows([e, replace(e, actual_ms=102, event_id="two")], history)
    assert [Decimal(x["cashflow"]) for x in out] == [0, 3]
    assert conditional_cashflows([e], history) == conditional_cashflows(
        [e], {"TEST": [(0, 0)]}
    )


def test_fixed_acquisition_manifest_rejects_redirected_symbol_or_cap():
    plan = json.loads(Path("configs/v2/free_settlement_manifest.json").read_text())
    validate(plan)
    for field, value in [
        ("symbol", "OTHER"),
        ("url", "https://example.test/"),
        ("max_bytes", 512),
    ]:
        bad = deepcopy(plan)
        bad["requests"][0][field] = value
        with pytest.raises(ValueError):
            validate(bad)
