from pathlib import Path
import pytest
from trading_agents.v2.data import load_fixture
from trading_agents.v2.provenance import digest
from trading_agents.v2.replay import replay
from test_foundation import context
from test_ledger_execution import META, trade


def test_cached_fixture_and_two_runs():
    _, metadata, events = load_fixture(Path("artifacts/v2/hl-fixture-20261130"))
    a = replay(events, metadata, "two_mark_trend")
    assert digest(a) == digest(replay(events, metadata, "two_mark_trend"))
    assert len(a["fills"]) > 0
    assert all(
        fill.time_ms
        > next(o.created_ms for o in a["orders"] if o.intent_id == fill.intent_id)
        for fill in a["fills"]
    )
    assert not a["outcomes"]
    control = replay(events, metadata)
    assert control["bridge"]["final_equity"] == 10000 and not control["fills"]


def test_replay_future_mutation_and_missing_data():
    prefix = (
        context("m0", 1),
        trade(3, name="t0"),
        context("m1", 10, "101"),
        trade(12, name="t1"),
    )
    a = replay(prefix + (context("later", 100, "200"),), META, "two_mark_trend")
    b = replay(prefix + (context("later", 100, "20"),), META, "two_mark_trend")
    assert a["forecasts"][:2] == b["forecasts"][:2]
    assert a["decisions"][:2] == b["decisions"][:2]
    assert a["fills"] == b["fills"]
    with pytest.raises(ValueError):
        replay(prefix + (prefix[0],), META)


def test_mature_label_strictly_after_endpoint_receipt():
    events = (
        context("a", 1),
        context("b", 14400001, "110"),
        context("c", 14400003, "111"),
    )
    result = replay(events, META)
    assert len(result["outcomes"]) == 1
    assert result["outcomes"][0].value == 0.1
