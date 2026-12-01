from decimal import Decimal as D
import json
from pathlib import Path
import time

from test_ef_replay import fixture
from trading_agents.v2.execution_fidelity.marks import MarkBook
from trading_agents.v2.rule_execution.replay import run_case
from trading_agents.v2.rule_execution.engine import RuleEngine
from trading_agents.v2.provenance import digest

CFG = json.loads(Path("configs/v2/er_frozen.json").read_text())


def test_complete_rule_replay_keeps_funding_cashbook_and_original_clocks():
    cfg, marks, trades, fund, tape, case = fixture()
    result, bundle = run_case(
        case,
        cfg,
        (MarkBook(marks), trades, fund, tape),
        CFG["scenarios"]["C"],
        "C",
        time.monotonic() + 20,
    )
    assert result["final_equity"] == 9938.3699475
    assert D(result["max_external_error"]) <= D("1e-18")
    assert D(result["per_asset"]["BTCUSDT"]["net_pnl"]) == D("-61.6300525")
    assert result["order_status_counts"] == {"filled": 1}
    assert result["fixed_fill_fee_only_double_equity"] == str(
        D(bundle["final_account_state"]["equity"]) - D(result["fees"])
    )
    e = RuleEngine(**bundle["init"])
    for action in bundle["actions"]:
        e.act(action["command"])
        assert e.actions[-1] == action
    assert e.account.state() == bundle["final_account_state"]
    assert result["frozen_weight_sequence_hash"] == digest(
        [bundle["decisions"][0]["weight_hash"]]
    )


def test_rejected_small_adjustment_and_cash_remain_zero_without_fake_fills():
    cfg, marks, trades, fund, tape, case = fixture()
    tape[0]["weights"] = [0.001]
    result, bundle = run_case(
        case,
        cfg,
        (MarkBook(marks), trades, fund, tape),
        CFG["scenarios"]["C"],
        "C",
        time.monotonic() + 20,
    )
    assert result["return_pct"] == 0 and result["fills"] == 0
    assert result["rejection_reasons"] == {"below_minimum_notional": 1}
    assert D(bundle["adapter"][0]["residual_quantity"]) == 1 / D(10)
    case["policy"] = "P0"
    result, bundle = run_case(
        case,
        cfg,
        (MarkBook(marks), trades, fund, tape),
        CFG["scenarios"]["C"],
        "C",
        time.monotonic() + 20,
    )
    assert (
        result["return_pct"] == 0
        and result["order_attempts"] == 0
        and not bundle["adapter"]
    )
