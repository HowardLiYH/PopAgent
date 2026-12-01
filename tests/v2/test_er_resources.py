import pytest
from trading_agents.v2.rule_execution.resources import check_budget

ENV = dict(
    maximum_new_stored_bytes=150000000,
    closing_allowance_bytes=8000000,
    minimum_free_disk_bytes=6000000000,
)


def test_resource_guard_reserves_all_copies_and_closing_evidence():
    check_budget(10000000, 120000000, 7000000000, ENV)
    with pytest.raises(BufferError, match="cap"):
        check_budget(23000000, 120000000, 7000000000, ENV)
    with pytest.raises(BufferError, match="reserve"):
        check_budget(10000000, 120000000, 6100000000, ENV)
