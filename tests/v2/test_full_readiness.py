import pytest

from trading_agents.v2.full_pipeline.readiness import (
    audit_settlements,
    exact_accounting_blockers,
    HOUR,
)


def row(t, identifier, **kwargs):
    return dict(
        symbol="TEST",
        source_hash="a" * 64,
        source_event_id=identifier,
        effective_ms=t,
        rate="0",
        interval_hours=4,
        reference=None,
        classification="UNKNOWN",
        receipt_ms=100 * HOUR,
        availability_basis="retrospective",
        **kwargs,
    )


def test_independent_gap_keeps_same_hour_events_and_unknown_zero_rate():
    rows = [row(0, "a"), row(8 * HOUR + 1, "b"), row(8 * HOUR + 9, "c")]
    report = audit_settlements(rows + [rows[0]])["TEST"]
    assert report["rows"] == 3
    assert report["gap_slots_between_equal_documented_intervals"] == [4 * HOUR]
    assert len(report["same_hour_pairs"][0]) == 2
    assert report["unknown_types"] == 3
    assert (
        len(
            exact_accounting_blockers(
                coverage=report,
                rights=False,
                dated_rules=False,
                exceptional_inventory=False,
            )
        )
        == 6
    )
    with pytest.raises(ValueError, match="conflicting"):
        audit_settlements(rows + [{**rows[0], "rate": "-0.1"}])


def test_event_type_never_inferred_from_sign_or_nearby_event():
    rows = [
        row(0, "a"),
        {
            **row(1, "b"),
            "rate": "-0.01",
            "classification": "Special",
            "reference": "100",
        },
    ]
    report = audit_settlements(rows)["TEST"]
    assert report["unknown_types"] == 1 and report["missing_references"] == 1
    assert report["same_hour_pairs"][0][0]["classification"] == "UNKNOWN"
