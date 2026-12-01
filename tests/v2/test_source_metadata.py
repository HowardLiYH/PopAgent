from dataclasses import replace
import pytest
from trading_agents.v2.source_clarification.metadata import Fact, resolve, quote_quality


def fact():
    return Fact(
        "multiplier",
        1,
        ("BTCUSDT", "ETHUSDT"),
        "all",
        1000,
        None,
        1000,
        3000,
        "a" * 64,
        "https://example.test/dated",
    )


def query(
    facts,
    *,
    economic=2000,
    decision=2001,
    mode="retrospective_documented",
    family="unknown",
):
    return resolve(
        facts, "multiplier", "BTCUSDT", family, economic, decision, mode=mode
    )


def test_metadata_effective_scope_and_receipt_are_separate():
    f = fact()
    assert query([f], economic=999)["value"] is None
    assert query([f])["value"] == 1
    assert query([f], mode="observed")["value"] is None
    assert query([f], mode="observed", decision=3001)["value"] == 1
    assert query([replace(f, family="daily")])["value"] is None
    assert query([replace(f, effective_to_ms=2000)])["value"] is None
    assert query([replace(f, published_ms=2001)], decision=2002)["value"] is None


def test_conflicts_examples_and_future_mutation_do_not_fill_history():
    f = fact()
    assert query([f, replace(f, value=2, source_hash="b" * 64)])["status"] == "conflict"
    assert query([replace(f, support="current_example")])["status"] == "unresolved"
    before = query([f])
    assert (
        query(
            [
                f,
                replace(
                    f,
                    value=100,
                    effective_from_ms=5000,
                    published_ms=5000,
                    received_ms=6000,
                ),
            ]
        )
        == before
    )
    with pytest.raises(ValueError):
        replace(f, source_hash="x" * 64)


def test_unknown_publication_and_empty_intervals_fail_closed():
    assert query([replace(fact(), published_ms=None)])["value"] is None
    with pytest.raises(ValueError):
        replace(fact(), effective_to_ms=1000)
    with pytest.raises(ValueError):
        query([fact()], mode="assumed")


def test_quality_distinguishes_zero_missing_crossed_and_wrong_side():
    row = dict(
        best_bid_price=0,
        best_ask_price=1,
        mark_price=0.5,
        mark_iv=0.4,
        gamma=0,
        openinterest_contracts=0,
        delta=0,
        side="call",
    )
    assert quote_quality(row) == []
    assert "missing_or_nonfinite:openinterest_contracts" in quote_quality(
        {**row, "openinterest_contracts": None}
    )
    assert "crossed_quote" in quote_quality({**row, "best_bid_price": 2})
    assert "delta_side_mismatch" in quote_quality({**row, "delta": -0.2})
    assert "missing_or_nonfinite:gamma" in quote_quality({**row, "gamma": float("nan")})
