"""Serial engineering replay: receipt -> decision -> later print -> ledger."""

from decimal import Decimal
from .contracts import Distribution, Forecast, PortfolioTarget
from .execution import RiskEngine, SimulatedOMS, target_to_intent
from .ledger import Ledger
from .provenance import digest
from .timing import OutcomeQueue, mark_outcome, ordered_events


def replay(
    events,
    metadata,
    policy="no_trade",
    initial="10000",
    fee_rate="0.00045",
    slippage="0.0002",
    latency_ms=1,
):
    if policy not in ("no_trade", "two_mark_trend"):
        raise ValueError("unregistered engineering policy")
    events = ordered_events(events)
    if not events or any(e.instrument != metadata.instrument for e in events):
        raise ValueError("nonempty single-instrument fixture required")
    ledger = Ledger(initial, metadata.instrument.settlement_currency)
    oms = SimulatedOMS(
        ledger, (metadata,), fee_rate=fee_rate, slippage=slippage, latency_ms=latency_ms
    )
    risk_engine = RiskEngine(max_gross_fraction="0.2", max_staleness_ms=120000)
    contexts = []
    pending = set()
    labels = OutcomeQueue()
    by_time = {}
    forecasts = []
    decisions = []
    equity = []
    outcomes = []
    risks = []

    def decide(clock):
        matured = labels.mature(clock)
        outcomes.extend(matured)
        # Pending IOC orders are cancelled at a new target clock.
        for key in tuple(oms.remaining):
            if oms.remaining[key] > 0:
                oms.cancel(key, "superseded")
        visible = [e for e in contexts if e.clock.known_ms < clock]
        if not visible:
            return
        latest = visible[-1]
        signal = Decimal("0")
        if policy == "two_mark_trend" and len(visible) >= 2:
            signal = latest.payload.mark_price / visible[-2].payload.mark_price - 1
        feature_id = digest(tuple(e.event_id for e in visible[-2:]))
        f = Forecast(
            forecast_id=digest((policy, clock, feature_id)),
            expert_id=policy,
            expert_version="engineering-1",
            instrument=metadata.instrument,
            asof_ms=latest.clock.event_ms,
            produced_ms=clock - 1,
            target_id="mark_return_4h",
            horizon_seconds=14400,
            units="simple_return",
            distribution=Distribution(family="point", mean=float(signal)),
            uncertainty=0.0,
            feature_snapshot_id=feature_id,
            data_coverage=1.0,
            valid_until_ms=clock + 120000,
        )
        forecasts.append(f)
        snapshot = ledger.snapshot()
        mark = latest.payload.mark_price
        q = Decimal("0") if signal == 0 else Decimal("0.01") * (1 if signal > 0 else -1)
        t = PortfolioTarget(
            decision_id=digest((f.forecast_id, "target")),
            asof_ms=clock,
            instrument=metadata.instrument,
            target_quantity_base=q,
            target_notional_usd=q * mark,
            target_weight=float(q * mark / snapshot.equity)
            if snapshot.equity > 0
            else 0.0,
            leverage_setting=1,
            margin_mode="cross",
            forecast_ids=(f.forecast_id,),
            risk_snapshot_id=snapshot.snapshot_id,
        )
        r = risk_engine.evaluate(
            t, snapshot, metadata, mark, latest.clock.known_ms, clock
        )
        decisions.append(t)
        risks.append(r)
        if r.approved:
            current = ledger.positions.get(
                metadata.instrument, {"quantity": Decimal("0")}
            )["quantity"]
            intent = target_to_intent(t, current, metadata, clock + 120000)
            if intent:
                oms.submit(intent, r, t)

    for event in events:
        now = event.clock.known_ms
        for clock in sorted(c for c in pending if c <= now):
            decide(clock)
            pending.remove(clock)
        if event.payload.kind == "context":
            ledger.mark(
                event.instrument,
                event.payload.mark_price,
                now,
                "mark:" + event.event_id,
            )
            contexts.append(event)
            start = by_time.get(event.clock.event_ms - 14400000)
            if start:
                labels.add(mark_outcome(start, event))
            by_time[event.clock.event_ms] = event
            pending.add(now + 1)
        elif event.payload.kind == "funding":
            # Late funding must not charge today's quantity for an old exposure.
            ledger.settle(event.instrument, event.payload, event.clock.event_ms)
        oms.observe(event)
        equity.append(ledger.snapshot())
    for clock in sorted(pending):
        decide(clock)
    for key in oms.remaining:
        if oms.remaining[key] > 0:
            oms.cancel(key, "end_of_fixture")
    return {
        "policy": policy,
        "forecasts": forecasts,
        "decisions": decisions,
        "risk": risks,
        "orders": tuple(oms.orders.values()),
        "fills": tuple(oms.fills),
        "equity": equity,
        "outcomes": outcomes,
        "checkpoint": oms.checkpoint(),
        "bridge": {
            "initial": ledger.initial,
            "external_flows": ledger.flows,
            "mark_and_execution_pnl": ledger.mark_pnl,
            "fees": ledger.fees,
            "funding_pnl": ledger.funding,
            "final_equity": ledger.snapshot().equity,
        },
        "limitations": (
            "Engineering sparse-fixture replay; no financial-performance inference",
            "Trade-print participation model, not executable order-book reconstruction",
            "No outcome imputation; four-hour endpoints may be absent",
            "No historical funding reference supplied; zero settlements means unavailable, not zero funding rates",
        ),
    }
