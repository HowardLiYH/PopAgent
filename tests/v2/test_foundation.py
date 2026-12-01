from decimal import Decimal
import json
import socket
import sys

import pytest
from pydantic import ValidationError

from trading_agents.v2.config import (
    Artifact,
    ChronologicalSplit,
    ExperimentConfig,
    RunManifest,
)
from trading_agents.v2.contracts import (
    BookLevel,
    BookSnapshot,
    Distribution,
    EventClock,
    Forecast,
    InstrumentKey,
    MarketEvent,
    OrderIntent,
    PerpContext,
    Trade,
)
from trading_agents.v2.guards import ExecutionMode, offline_runtime
from trading_agents.v2.provenance import canonical, digest, file_digest, publish
from trading_agents.v2.timing import (
    OutcomeQueue,
    compatible,
    mark_outcome,
    ordered_events,
    purged_training,
    visible,
)


BTC = InstrumentKey(
    venue="fixture",
    market="linear_perpetual",
    instrument_id="BTC",
    underlying="BTC",
    quote_currency="USD",
    settlement_currency="USD",
)


def context(name="a", t=0, price="100", received=None):
    return MarketEvent(
        event_id=name,
        instrument=BTC,
        source="fixture",
        metadata_version="1",
        clock=EventClock(
            event_ms=t,
            available_ms=t,
            received_ms=t if received is None else received,
            availability_basis="synthetic",
        ),
        payload=PerpContext(mark_price=price),
    )


def forecast(**kwargs):
    values = dict(
        forecast_id="f",
        expert_id="ridge",
        expert_version="1",
        instrument=BTC,
        asof_ms=0,
        produced_ms=1,
        target_id="mark_return_4h",
        horizon_seconds=14400,
        units="simple_return",
        distribution=Distribution(family="point", mean=0.01),
        uncertainty=0.0,
        feature_snapshot_id="s",
        data_coverage=1.0,
        valid_until_ms=10,
    )
    return Forecast(**(values | kwargs))


def config(**kwargs):
    values = dict(
        run_id="v2-test-001",
        purpose="engineering",
        execution=ExecutionMode(),
        seed=1,
        target_id="mark_return_4h",
        split=ChronologicalSplit(
            train_start_ms=0, validation_start_ms=10, test_start_ms=20, test_end_ms=30
        ),
        primary_metric="mse",
        comparison_rule="paired loss",
        baselines=("zero", "equal"),
        loss_scale=0.01,
        loss_clip=1.0,
        fee_rate="0.0004",
        slippage_rate="0.0002",
        latency_ms=1,
        frozen_before_evaluation=True,
    )
    return ExperimentConfig(**(values | kwargs))


@pytest.mark.parametrize("value", [1.1, 1, True, "NaN", "Infinity", "-1", "0", "bad"])
def test_invalid_exchange_numbers(value):
    with pytest.raises(ValidationError):
        PerpContext(mark_price=value)


def test_deep_immutable_and_exact_roundtrip():
    event = context(price="123456.123456789123456789")
    with pytest.raises(ValidationError):
        event.payload.mark_price = Decimal("1")
    with pytest.raises(ValidationError):
        event.clock.event_ms = 2
    assert MarketEvent.model_validate_json(canonical(event)) == event
    assert event.payload.mark_price == Decimal("123456.123456789123456789")
    assert digest(event) == digest(MarketEvent.model_validate_json(canonical(event)))


def test_no_defaults_on_malformed_trade_or_order():
    with pytest.raises(ValidationError):
        Trade(price="1", quantity_base="1")
    with pytest.raises(ValidationError):
        OrderIntent(intent_id="x")
    with pytest.raises(ValidationError):
        PerpContext(mark_price="1", leverage=100)


@pytest.mark.parametrize("values", [(2, 1, 3), (1, 3, 2), (True, 1, 1), (-1, 0, 1)])
def test_clock(values):
    with pytest.raises(ValidationError):
        EventClock(
            event_ms=values[0],
            available_ms=values[1],
            received_ms=values[2],
            availability_basis="observed",
        )


def test_book_ordering():
    def level(p):
        return BookLevel(price=p, quantity_base="1")

    BookSnapshot(bids=(level("99"),), asks=(level("101"),))
    for bids, asks in [
        (("101",), ("100",)),
        (("98", "99"), ("100",)),
        (("99", "99"), ("100",)),
        ((), ("100",)),
    ]:
        with pytest.raises(ValidationError):
            BookSnapshot(bids=tuple(map(level, bids)), asks=tuple(map(level, asks)))


def test_outcome_strict_maturity_and_math():
    a, b = context(), context("b", 14400000, "110", 14400003)
    outcome = mark_outcome(a, b)
    assert outcome.value == 0.1
    assert mark_outcome(a, b, "mark_up_4h").value == 1.0
    queue = OutcomeQueue()
    queue.add(outcome)
    assert queue.mature(14400003) == ()
    assert queue.mature(14400004) == (outcome,)
    assert queue.mature(14400005) == ()
    with pytest.raises(ValueError):
        queue.add(outcome)
    assert not purged_training((outcome,), 14400003)
    assert purged_training((outcome,), 14400004) == (outcome,)


def test_no_same_bar_or_future_endpoints():
    with pytest.raises(ValueError):
        mark_outcome(context(), context("b", 14399999))
    assert visible((context(t=10, received=20),), 20) == ()
    assert len(visible((context(t=10, received=20),), 21)) == 1


def test_deterministic_order_duplicate_conflict_future_mutation():
    a, b, future = context("a"), context("b"), context("future", 10)
    assert ordered_events((b, future, a)) == (a, b, future)
    assert visible((b, future, a), 1) == visible(
        (context("future", 10, "9999"), a, b), 1
    )
    for duplicate in (a, context("a", price="90")):
        with pytest.raises(ValueError):
            ordered_events((a, duplicate))


@pytest.mark.parametrize(
    "change",
    [
        dict(horizon_seconds=3600),
        dict(target_id="funding_cost"),
        dict(asof_ms=1),
        dict(instrument=BTC.model_copy(update={"instrument_id": "ETH"})),
    ],
)
def test_incompatible_pool(change):
    with pytest.raises(ValueError):
        compatible((forecast(), forecast(forecast_id="g", **change)), 2)


def test_late_stale_duplicate_forecasts():
    for time in (1, 11):
        with pytest.raises(ValueError):
            compatible((forecast(),), time)
    with pytest.raises(ValueError):
        compatible((forecast(), forecast()), 2)
    assert compatible((), 2) == ()


@pytest.mark.parametrize("mode", ["replay", "shadow"])
def test_modes_no_network_signing_or_secret_reads(mode, tmp_path):
    policy = ExecutionMode(mode=mode)
    for operation in ("sign", "submit_order", "read_secret", "binance", "http"):
        with pytest.raises(PermissionError):
            policy.authorize(operation)
    with offline_runtime(policy):
        with pytest.raises(PermissionError):
            socket.getaddrinfo("example.com", 443)
        with pytest.raises(PermissionError):
            (tmp_path / ".env").read_text()
    policy.authorize("simulate")


def test_test_mode_disabled_and_no_legacy_imports():
    with pytest.raises(PermissionError):
        ExecutionMode(mode="test").validate_runtime()
    with pytest.raises(ValidationError):
        ExecutionMode(network_enabled=True)
    assert not any(
        name.startswith(
            ("trading_agents.workflow", "trading_agents.backtesting", "ccxt", "openai")
        )
        for name in sys.modules
    )


def test_manifests_and_tampering(tmp_path):
    publish(tmp_path, "data.json", {"x": 1})
    artifact = Artifact(
        path="data.json",
        sha256=file_digest(tmp_path / "data.json"),
        size_bytes=(tmp_path / "data.json").stat().st_size,
    )
    manifest = RunManifest(
        run_id="r",
        config_sha256=digest(config()),
        source_revision="a" * 40,
        source_tree_sha256="b" * 64,
        dependency_versions=("python=3.11",),
        seed=1,
        ordering="received,event,source,event_id/strict-before",
        availability_basis="synthetic",
        dataset=(artifact,),
        artifacts=(),
        limitations=("engineering only",),
    )
    manifest.verify(tmp_path)
    assert RunManifest.model_validate_json(canonical(manifest)) == manifest
    (tmp_path / "data.json").write_text("{}")
    with pytest.raises(ValueError):
        manifest.verify(tmp_path)
    with pytest.raises(FileExistsError):
        publish(tmp_path, "data.json", {})
    with pytest.raises(ValueError):
        publish(tmp_path, "../escape", {})
    with pytest.raises(ValidationError):
        Artifact(path="../escape", sha256="a" * 64, size_bytes=0)
    with pytest.raises(ValueError):
        canonical(float("nan"))


def test_config_claim_boundaries():
    assert ExperimentConfig.model_validate_json(canonical(config())) == config()
    for values in [
        dict(purpose="confirmatory", allow_estimated_availability=True),
        dict(purpose="synthetic", frozen_before_evaluation=False),
        dict(baselines=("zero", "zero")),
        dict(target_id="mark_up_4h"),
    ]:
        with pytest.raises(ValueError):
            config(**values)
    values = json.loads(canonical(config()))
    values["api_key"] = "not-a-secret"
    with pytest.raises(ValueError):
        ExperimentConfig.model_validate_json(json.dumps(values))
