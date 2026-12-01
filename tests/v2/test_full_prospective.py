from copy import deepcopy
import json

import pytest

from trading_agents.v2.full_pipeline.prospective import ReadinessLog, DisabledLogger
from trading_agents.v2.full_pipeline.adapters import variance_packet
from trading_agents.v2.full_pipeline.capabilities import default_registry

H = 3600000


def sample():
    packet = variance_packet(
        default_registry(),
        "BTCUSDT",
        2 * H,
        0.01,
        source_hash="a" * 64,
        feature_hash="b" * 64,
        feature_end=H,
        available_ms=2 * H - 2000,
    )
    packet["forecast"]["training_cutoff_ms"] = H
    return dict(
        identifier="fixture",
        origin_ms=2 * H,
        packets=[packet],
        source_clocks=[
            dict(
                event_ms=H,
                published_ms=H + 300000,
                received_ms=H + 301000,
                availability_basis="observed",
                permission="synthetic fixture",
                source_hash="a" * 64,
            )
        ],
        process_start_ms=2 * H - 3000,
        process_end_ms=2 * H - 1000,
        now_ms=2 * H - 1,
    )


def test_disabled_no_live_activation(tmp_path):
    with pytest.raises(DisabledLogger):
        ReadinessLog(tmp_path / "a", enabled=True)
    with pytest.raises(DisabledLogger):
        ReadinessLog(tmp_path / "a").slot(**sample())
    assert not (tmp_path / "a").exists()


def test_clocked_prediction_matures_once_and_restores(tmp_path):
    p = tmp_path / "a"
    log = ReadinessLog(p, enabled=True, synthetic=True)
    s = sample()
    assert log.slot(**s)
    frozen = p.read_bytes()
    s["packets"][0]["forecast"]["variance"] = 9
    assert p.read_bytes() == frozen
    with pytest.raises(ValueError, match="immutable"):
        log.slot(**s)
    with pytest.raises(ValueError, match="mature"):
        log.outcome("fixture", 0.02, 26 * H, 26 * H + 1, "c" * 64)
    assert log.outcome("fixture", 0.02, 26 * H + 300000, 27 * H, "c" * 64)
    fresh = ReadinessLog(p, enabled=True, synthetic=True)
    assert not fresh.outcome("fixture", 0.02, 26 * H + 300000, 28 * H, "c" * 64)
    assert len(fresh.log.records()) == 2
    with pytest.raises(ValueError, match="immutable"):
        fresh.outcome("fixture", 0.03, 26 * H + 300000, 28 * H, "c" * 64)
    rows = p.read_text().splitlines()
    x = json.loads(rows[0])
    x["record"]["origin_ms"] += 1
    rows[0] = json.dumps(x)
    p.write_text("\n".join(rows) + "\n")
    with pytest.raises(ValueError, match="chain"):
        fresh.log.records()


def test_late_disclosure_unknown_availability_and_missing_price_abstain(tmp_path):
    variants = []
    s = sample()
    s["source_clocks"][0]["received_ms"] = 2 * H + 1
    variants.append(s)
    s = sample()
    s["source_clocks"][0]["availability_basis"] = "modeled_archive_lag"
    variants.append(s)
    s = sample()
    s["packets"] = []
    variants.append(s)
    s = sample()
    s["now_ms"] = 2 * H
    variants.append(s)
    for i, s in enumerate(variants):
        log = ReadinessLog(tmp_path / str(i), enabled=True, synthetic=True)
        assert log.slot(**s)
        assert log.log.records()[0]["record"]["kind"] == "missed_slot"
        with pytest.raises(ValueError, match="on-time"):
            log.outcome("fixture", 0.02, 26 * H + 300000, 27 * H, "c" * 64)
        if i == 3:
            assert not log.slot(**sample())
        else:
            with pytest.raises(ValueError, match="immutable"):
                log.slot(**sample())


def test_invalid_and_out_of_order_processing_and_partial_journal(tmp_path):
    log = ReadinessLog(tmp_path / "a", enabled=True, synthetic=True)
    s = sample()
    s["process_end_ms"] = s["process_start_ms"] - 1
    with pytest.raises(ValueError, match="processing"):
        log.slot(**s)
    assert log.slot(**sample())
    s = deepcopy(sample())
    s["identifier"] = "earlier"
    s["now_ms"] -= 1
    with pytest.raises(ValueError, match="out-of-order"):
        log.slot(**s)
    with (tmp_path / "a").open("a") as f:
        f.write("{")
    with pytest.raises(ValueError, match="incomplete"):
        log.log.records()


def test_late_processing_is_recorded_and_duplicate_target_rejected(tmp_path):
    s = sample()
    s["process_start_ms"] = 2 * H + 1
    s["process_end_ms"] = 2 * H + 2
    s["now_ms"] = 2 * H + 3
    log = ReadinessLog(tmp_path / "late", enabled=True, synthetic=True)
    assert log.slot(**s)
    assert log.log.records()[0]["record"]["kind"] == "missed_slot"
    assert any(
        "late_forecast" in reason
        for reason in log.log.records()[0]["record"]["reasons"]
    )
    s = sample()
    s["packets"].append(deepcopy(s["packets"][0]))
    with pytest.raises(ValueError, match="duplicate forecast"):
        ReadinessLog(tmp_path / "duplicate", enabled=True, synthetic=True).slot(**s)
    s = sample()
    s["source_clocks"][0]["permission"] = "x" * 100001
    with pytest.raises(BufferError, match="cap"):
        ReadinessLog(tmp_path / "oversized", enabled=True, synthetic=True).slot(**s)
    assert not (tmp_path / "oversized").exists()
