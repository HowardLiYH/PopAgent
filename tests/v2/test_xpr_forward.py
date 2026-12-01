from copy import deepcopy
import json

import pytest

from trading_agents.v2.cross_asset.panel import DELAY
from trading_agents.v2.cross_asset.xpr.forward import (
    ForecastLog,
    DisabledLogger,
    synthetic_slot,
)


def test_disabled_defaults_and_append_restore_once(tmp_path):
    path = tmp_path / "log.jsonl"
    slot = synthetic_slot()
    t = slot["target_start_ms"]
    with pytest.raises(DisabledLogger):
        ForecastLog(path).slot(slot, t - 1)
    assert not path.exists()
    log = ForecastLog(path, enabled=True, synthetic=True)
    assert log.slot(slot, t - 1) and not log.slot(slot, t - 1)
    assert not log.slot(slot, t + 10000)
    assert log.records()[0]["record"]["kind"] == "forecast_slot"
    due = slot["target_end_ms"] + DELAY
    with pytest.raises(ValueError):
        log.outcome(slot["slot_id"], 0.001, due, due, "c" * 64)
    assert log.outcome(slot["slot_id"], 0.001, due, due + 1, "c" * 64)
    assert not ForecastLog(path, enabled=True, synthetic=True).outcome(
        slot["slot_id"], 0.001, due, due + 2, "c" * 64
    )
    assert len(ForecastLog(path).records()) == 2


def test_late_cannot_backfill_and_bad_fit_misses(tmp_path):
    slot = synthetic_slot()
    t = slot["target_start_ms"]
    log = ForecastLog(tmp_path / "log", enabled=True, synthetic=True)
    log.slot(slot, t)
    assert log.records()[0]["record"]["kind"] == "missed_slot"
    assert not log.slot(slot, t - 1)
    assert log.records()[0]["record"]["kind"] == "missed_slot"
    changed = deepcopy(slot)
    changed["forecasts"]["R0"]["variance"] = 0.5
    with pytest.raises(ValueError):
        log.slot(changed, t - 1)
    with pytest.raises(ValueError):
        log.outcome(
            slot["slot_id"],
            0.1,
            slot["target_end_ms"] + DELAY,
            slot["target_end_ms"] + DELAY + 1,
            "c" * 64,
        )
    new = deepcopy(slot)
    new["slot_id"] = "fit"
    new["forecasts"]["R1"]["max_label_maturity_ms"] = new["forecasts"]["R1"][
        "training_cutoff_ms"
    ]
    log.slot(new, t - 1)
    assert "immature_or_late_fit" in log.records()[-1]["record"]["reasons"]


def test_receipt_process_and_chain_failures(tmp_path):
    slot = synthetic_slot()
    t = slot["target_start_ms"]
    path = tmp_path / "log"
    log = ForecastLog(path, enabled=True, synthetic=True)
    slot["source_receipts"][0]["actual_received_ms"] = t
    log.slot(slot, t - 1)
    assert log.records()[0]["record"]["kind"] == "missed_slot"
    rows = path.read_text().splitlines()
    x = json.loads(rows[0])
    x["record"]["slot"]["forecasts"]["R0"]["variance"] = 0.4
    path.write_text(json.dumps(x) + "\n")
    with pytest.raises(ValueError, match="chain"):
        ForecastLog(path).records()
    path.write_text("partial")
    with pytest.raises(ValueError, match="incomplete"):
        ForecastLog(path).records()


def test_actual_reserved_interval_cannot_be_logged(tmp_path):
    from datetime import datetime

    slot = synthetic_slot()
    shift = (
        int(datetime.fromisoformat("2027-01-15T00:00:00+00:00").timestamp() * 1000)
        - slot["target_start_ms"]
    )
    for key in (
        "target_start_ms",
        "target_end_ms",
        "feature_end_ms",
        "process_start_ms",
        "process_complete_ms",
    ):
        slot[key] += shift
    with pytest.raises(DisabledLogger, match="reserved"):
        ForecastLog(tmp_path / "actual", enabled=True).slot(
            slot, slot["target_start_ms"] - 1
        )
    assert not (tmp_path / "actual").exists()
