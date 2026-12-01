from decimal import Decimal
import gzip
import json
import time
import pandas as pd
import pytest

from trading_agents.v2.execution_fidelity.marks import MarkBook, HOUR, DELAY
from trading_agents.v2.execution_fidelity.replay import (
    DAY,
    run_case,
    fixed_fill_revaluation,
)


def fixture():
    cfg = dict(symbols=["BTCUSDT"], start_ms=DAY, end_ms=2 * DAY)
    marks = []
    trades = []
    for t in range(DAY - HOUR, 2 * DAY + HOUR, HOUR):
        marks.append(
            dict(
                symbol="BTCUSDT",
                boundary_ms=t,
                close="100",
                assumed_available_ms=t + DELAY,
                basis="binance_native_mark_close",
                source_sha256="a" * 64,
            )
        )
        trades.append(
            dict(
                symbol="BTCUSDT",
                open_ms=t - HOUR,
                boundary_ms=t,
                open="105",
                close="100",
                valid=True,
                valid_open=True,
                source_hash="b" * 64,
            )
        )
    fund = [
        dict(
            symbol="BTCUSDT",
            effective_ms=DAY + 8 * HOUR,
            reference="110",
            rate=".01",
            classification="Regular",
            source_hash="c" * 64,
            source_event_id="fund",
        )
    ]
    tape = [dict(origin=DAY, symbols=["BTCUSDT"], weights=[0.1], reason="admitted")]
    case = dict(
        run_id="synthetic-verified_funding_trade_valuation-P1-R0-c1",
        policy="P1",
        risk_policy="R0",
        cost_multiplier=1,
    )
    return cfg, marks, trades, fund, tape, case


def test_complete_one_day_replay_cashflow_exports_and_fixed_fill_identity(tmp_path):
    cfg, marks, trades, fund, tape, case = fixture()
    result = run_case(
        case,
        cfg,
        (MarkBook(marks), trades, fund, tape),
        tmp_path,
        time.monotonic() + 20,
    )
    assert result["fills"] == 1 and result["funding_events"] == 1
    assert result["final_equity"] == pytest.approx(9938.3699475)
    assert Decimal(result["max_external_error"]) <= Decimal("1e-18")
    fills = pd.read_parquet(tmp_path / (result["run_id"] + "-fills.parquet"))
    assert int(fills.effective_ms.iloc[0]) > int(fills.created_ms.iloc[0])
    with gzip.open(tmp_path / (result["run_id"] + ".json.gz"), "rt") as f:
        bundle = json.load(f)
    marks[-1]["close"] = "120"
    _, _, fixed = fixed_fill_revaluation(bundle, MarkBook(marks), cfg)
    assert Decimal(fixed["final_valuation_difference"]) == 200
    assert fixed["final_equity"] == pytest.approx(10138.3699475)
    assert Decimal(fixed["old_final_equity_error"]) == 0


def test_cash_no_fills_and_missing_mark_cannot_silently_use_trade(tmp_path):
    cfg, marks, trades, fund, tape, case = fixture()
    case.update(policy="P0", risk_policy="cash")
    result = run_case(
        case,
        cfg,
        (MarkBook(marks), trades, fund, tape),
        tmp_path,
        time.monotonic() + 20,
    )
    assert result["fills"] == 0 and result["return_pct"] == 0
    with pytest.raises(ValueError, match="missing"):
        run_case(
            case,
            cfg,
            (MarkBook(marks[:-1]), trades, fund, tape),
            tmp_path,
            time.monotonic() + 20,
        )
