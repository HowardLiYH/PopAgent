"""Reproduce selected legacy defects locally; these are findings, not acceptance tests."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import inspect
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    attempts = []

    def deny_network(event, _args):
        if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
            attempts.append(event)
            raise RuntimeError("Network disabled for M0 audit")

    sys.addaudithook(deny_network)
    import pandas as pd
    from trading_agents.population.selector_workflow import SelectorWorkflow, HAS_REAL_EXECUTION, PipelineResult
    from trading_agents.backtesting.engine import BacktestEngine
    from trading_agents.backtesting.executor import OrderExecutor
    from trading_agents.models import ExecutionSummary
    from trading_agents.agents.trader import TraderAgent
    from trading_agents.inventory.researcher.calibration import ConformalICP

    observations = {}
    frame = pd.DataFrame({"close": [100., 100.]})
    # Call the pure helper without initializing the model population.
    helper = SelectorWorkflow._simulate_pipeline_pnl
    observations["stay_flat_reward"] = helper(None, [], [], ["StayFlat"], [], frame, {"trend": "neutral"})
    with patch("numpy.random.normal", return_value=0.):
        plain = helper(None, [], [], [], [], frame, {"trend": "bullish"})
        named = helper(None, [], ["TemporalFusion"], [], [], frame, {"trend": "bullish"})
    observations["name_only_reward_increment"] = named - plain
    observations["real_executor_import_available"] = HAS_REAL_EXECUTION
    observations["execution_package_exists"] = (ROOT / "trading_agents/execution").exists()

    engine_kwargs = {"allow_legacy_synthetic": True} if "allow_legacy_synthetic" in inspect.signature(BacktestEngine).parameters else {}
    engine = BacktestEngine(**engine_kwargs)
    result = PipelineResult("a", "r", "t", "risk", [], [], ["ContrarianEntry"], [], .01, .5, True)
    at = datetime(2026, 1, 1, tzinfo=timezone.utc)
    execution = engine._create_execution_from_pipeline(result, pd.Series({"close": 100.}), at)
    observations["profitable_short_method_maps_to"] = execution.direction
    observations["execution_has_symbol"] = hasattr(execution, "symbol")
    observations["conformal_without_residuals"] = ConformalICP().run({"4h": .1}, alpha=.1)
    observations["hold_fallback_direction"] = TraderAgent._fallback_proposal(None, {"recommendation": "HOLD"}, 100.)["direction"]

    pnl = []
    for closing_capital in (10000., 20000.):
        executor = OrderExecutor(10000.)
        order = executor.submit_order(ExecutionSummary("probe", "LONG", "MARKET", 100., 110., 90., .1, 1.))
        executor.check_order_fill(order, pd.Series({"open": 100.}), at)
        executor.current_capital = closing_capital
        executor.close_order(order, "take_profit", pd.Series({"close": 110.}), at)
        pnl.append(order.pnl)
    observations["same_entry_different_closing_capital_pnl"] = pnl

    executor = OrderExecutor(10000.)
    order = executor.submit_order(ExecutionSummary("ambiguous", "LONG", "MARKET", 100., 110., 90., .1, 1.))
    bar = pd.Series({"open": 100., "high": 111., "low": 89., "close": 100.})
    executor.check_order_fill(order, bar, at)
    observations["both_tp_sl_touched_close_reason"] = executor.check_order_close(order, bar, at)
    report = {"scope": "Legacy defect reproduction; no financial acceptance claim", "observed_utc": datetime.now(timezone.utc).isoformat(),
              "network_attempts": attempts, "observations": observations}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
