from copy import deepcopy
import pytest
from trading_agents.v2.rule_execution.bundle import (
    add_case,
    decode_case,
    archive_upper_bound,
)


def test_lossless_dedup_preserves_distinct_case_identity_and_every_field():
    objects, cases = {}, {}
    a = {
        "actions": [{"quantity": "-0.001", "price": "105.01050000"}],
        "statistics": {"run_id": "R1"},
        "states": [{"cash": "10"}],
    }
    b = deepcopy(a)
    b["statistics"]["run_id"] = "R2"
    add_case(objects, cases, "a", a)
    add_case(objects, cases, "b", b)
    assert len(cases) == 2 and len(objects) == 4
    assert (
        decode_case(objects, cases["a"]) == a and decode_case(objects, cases["b"]) == b
    )
    assert archive_upper_bound(objects, 500, 10) > sum(map(len, objects.values())) + 500
    broken = deepcopy(cases["a"])
    broken["canonical_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="reconstructed"):
        decode_case(objects, broken)
    with pytest.raises(ValueError, match="conflicting"):
        add_case(objects, cases, "a", b)


def test_decimal_journals_round_trip_by_canonical_content_not_python_type():
    from decimal import Decimal
    from trading_agents.v2.provenance import canonical

    original = {"orders": {"one": {"quantity": Decimal("0.001000")}}}
    objects, cases = {}, {}
    add_case(objects, cases, "decimal", original)
    restored = decode_case(objects, cases["decimal"])
    assert restored != original
    assert canonical(restored) == canonical(original)
