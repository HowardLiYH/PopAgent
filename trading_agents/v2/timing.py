"""Strict-before decision cutoff; explicit target registry and overlap purge."""

from .contracts import Contract, MarketEvent, Name, Outcome, Forecast
from .provenance import digest


class TargetSpec(Contract):
    target_id: Name
    horizon_seconds: int
    units: str
    primary: bool


TARGETS = (
    TargetSpec(
        target_id="mark_return_4h",
        horizon_seconds=14400,
        units="simple_return",
        primary=True,
    ),
    TargetSpec(
        target_id="mark_return_1h",
        horizon_seconds=3600,
        units="simple_return",
        primary=False,
    ),
    TargetSpec(
        target_id="mark_up_4h",
        horizon_seconds=14400,
        units="probability",
        primary=False,
    ),
)


def target_spec(target_id):
    for target in TARGETS:
        if target.target_id == target_id:
            return target
    raise ValueError("unknown target; event-risk targets need a separate registry")


def validate_forecast(forecast: Forecast):
    forecast = Forecast.model_validate(forecast)
    target = target_spec(forecast.target_id)
    if (forecast.horizon_seconds, forecast.units) != (
        target.horizon_seconds,
        target.units,
    ):
        raise ValueError("target horizon/units mismatch")
    return forecast


def compatible(forecasts, decision_ms):
    if not forecasts:
        return ()
    first = validate_forecast(forecasts[0])
    key = (
        first.instrument,
        first.target_id,
        first.horizon_seconds,
        first.units,
        first.asof_ms,
    )
    seen = set()
    for item in forecasts:
        validate_forecast(item)
        if (
            item.instrument,
            item.target_id,
            item.horizon_seconds,
            item.units,
            item.asof_ms,
        ) != key:
            raise ValueError("incompatible forecasts")
        if not item.produced_ms < decision_ms <= item.valid_until_ms:
            raise ValueError("late or stale forecast")
        if item.forecast_id in seen:
            raise ValueError("duplicate forecast")
        seen.add(item.forecast_id)
    return tuple(forecasts)


def ordered_events(events):
    seen = {}
    for raw in events:
        event = MarketEvent.model_validate(raw)
        if event.event_id in seen:
            raise ValueError("duplicate event ID (including exact repeats)")
        seen[event.event_id] = event
    return tuple(
        sorted(
            seen.values(),
            key=lambda e: (e.clock.known_ms, e.clock.event_ms, e.source, e.event_id),
        )
    )


def visible(events, decision_ms):
    return tuple(e for e in ordered_events(events) if e.clock.known_ms < decision_ms)


def mark_outcome(start, end, target_id="mark_return_4h"):
    spec = target_spec(target_id)
    if (
        start.instrument != end.instrument
        or start.payload.kind != "context"
        or end.payload.kind != "context"
    ):
        raise ValueError("two mark observations for the same instrument required")
    delta = end.clock.event_ms - start.clock.event_ms
    if delta != spec.horizon_seconds * 1000:
        raise ValueError("exact target endpoints required; no silent forward fill")
    value = float(end.payload.mark_price / start.payload.mark_price - 1)
    if spec.units == "probability":
        value = float(value > 0)
    ids = (start.event_id, end.event_id)
    return Outcome(
        outcome_id=digest((target_id, ids)),
        instrument=start.instrument,
        target_id=target_id,
        horizon_seconds=spec.horizon_seconds,
        start_ms=start.clock.event_ms,
        end_ms=end.clock.event_ms,
        available_ms=max(start.clock.known_ms, end.clock.known_ms),
        value=value,
        source_event_ids=ids,
    )


def purged_training(outcomes, validation_start_ms):
    """Closed label intervals: a boundary-touching training label is purged."""
    return tuple(
        o
        for o in outcomes
        if o.end_ms < validation_start_ms and o.available_ms < validation_start_ms
    )


class OutcomeQueue:
    def __init__(self):
        self.pending = {}
        self.delivered = set()

    def add(self, outcome):
        outcome = Outcome.model_validate(outcome)
        if outcome.outcome_id in self.pending or outcome.outcome_id in self.delivered:
            raise ValueError("duplicate outcome")
        self.pending[outcome.outcome_id] = outcome

    def mature(self, decision_ms):
        ready = sorted(
            (o for o in self.pending.values() if o.available_ms < decision_ms),
            key=lambda o: (o.available_ms, o.end_ms, o.outcome_id),
        )
        for item in ready:
            del self.pending[item.outcome_id]
            self.delivered.add(item.outcome_id)
        return tuple(ready)
