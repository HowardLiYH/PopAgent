"""Central deterministic risk and simulated IOC/GTC order lifecycle.

Print-based fills are a conservative engineering assumption, not queue simulation.
A trade may supply at most the configured participation fraction to all orders.
"""

from decimal import Decimal, ROUND_DOWN, ROUND_CEILING, ROUND_FLOOR
from .contracts import (
    Fill,
    InstrumentMetadata,
    OrderIntent,
    PortfolioTarget,
    RiskDecision,
)
from .provenance import digest


class RiskEngine:
    def __init__(
        self, max_gross_fraction="1", max_staleness_ms=60000, fee_buffer="0.002"
    ):
        self.max_gross = Decimal(max_gross_fraction)
        self.max_staleness_ms = max_staleness_ms
        self.fee_buffer = Decimal(fee_buffer)
        if (
            not 0 < self.max_gross <= 1
            or self.max_staleness_ms <= 0
            or self.fee_buffer < 0
        ):
            raise ValueError("invalid conservative risk limits")

    def evaluate(
        self,
        target,
        account,
        metadata,
        mark,
        mark_ms,
        decision_ms,
        pending_notional=Decimal("0"),
    ):
        target = PortfolioTarget.model_validate(target)
        metadata = InstrumentMetadata.model_validate(metadata)
        reasons = []
        if (
            target.instrument != metadata.instrument
            or target.risk_snapshot_id != account.snapshot_id
        ):
            reasons.append("snapshot/instrument mismatch")
        if not mark_ms < decision_ms or decision_ms - mark_ms > self.max_staleness_ms:
            reasons.append("stale or unavailable mark")
        if (
            target.asof_ms != decision_ms
            or account.asof_ms > decision_ms
            or metadata.available_ms >= decision_ms
        ):
            reasons.append("invalid decision/metadata chronology")
        if (
            target.margin_mode != "cross"
            or target.leverage_setting > metadata.max_leverage
        ):
            reasons.append("unsupported margin/leverage")
        if mark <= 0 or account.equity <= 0 or pending_notional < 0:
            reasons.append("invalid mark/equity/reserve")
        notional = target.target_quantity_base * mark
        if target.target_notional_usd != notional:
            reasons.append("quantity/notional mismatch")
        if target.instrument.settlement_currency != account.settlement_currency:
            reasons.append("cross-currency unsupported")
        other_margin = sum(
            (
                p.margin_reserved
                for p in account.positions
                if p.instrument != target.instrument
            ),
            Decimal("0"),
        )
        gross = abs(notional) + other_margin + pending_notional
        if gross > account.equity * self.max_gross:
            reasons.append("gross exposure cap")
        required = (
            abs(notional) / target.leverage_setting
            + other_margin
            + pending_notional
            + gross * self.fee_buffer
        )
        if required > account.equity:
            reasons.append("insufficient margin including pending reserve")
        return RiskDecision(
            decision_id=digest(
                (target.decision_id, account.snapshot_id, tuple(reasons))
            ),
            target_sha256=digest(target),
            max_gross_fraction=float(self.max_gross),
            asof_ms=decision_ms,
            approved=not reasons,
            reasons=tuple(reasons),
            account_snapshot_id=account.snapshot_id,
            target_id=target.decision_id,
        )


def target_to_intent(target, current_quantity, metadata, expires_ms):
    """Round target toward zero before delta; no hidden lot-size defaults."""
    rounded = (target.target_quantity_base / metadata.quantity_step).to_integral_value(
        rounding=ROUND_DOWN
    ) * metadata.quantity_step
    delta = rounded - current_quantity
    mark = (
        target.target_notional_usd / target.target_quantity_base
        if target.target_quantity_base
        else None
    )
    if (
        delta == 0
        or abs(delta) < metadata.min_quantity
        or (mark and abs(delta) * mark < metadata.min_notional)
    ):
        return None
    return OrderIntent(
        intent_id=digest((target.decision_id, str(delta))),
        decision_id=target.decision_id,
        instrument=target.instrument,
        created_ms=target.asof_ms,
        side="BUY" if delta > 0 else "SELL",
        quantity_base=abs(delta),
        limit_price=None,
        time_in_force="IOC",
        reduce_only=current_quantity * delta < 0
        and abs(delta) <= abs(current_quantity),
        expires_ms=expires_ms,
    )


class SimulatedOMS:
    def __init__(
        self,
        ledger,
        metadata,
        fee_rate="0.00045",
        slippage="0.0002",
        latency_ms=1,
        participation="0.01",
        max_pending=100,
    ):
        self.ledger = ledger
        self.metadata = {m.instrument: m for m in metadata}
        self.fee = Decimal(fee_rate)
        self.slippage = Decimal(slippage)
        self.latency = latency_ms
        self.participation = Decimal(participation)
        if (
            self.fee < 0
            or self.slippage < 0
            or type(latency_ms) is not int
            or latency_ms < 0
            or not 0 < self.participation <= 1
        ):
            raise ValueError("invalid execution assumptions")
        self.max_pending = max_pending
        self.orders = {}
        self.remaining = {}
        self.status = {}
        self.approvals = {}
        self.fills = []
        self.observations = {}
        self.active = set()

    def submit(self, intent, risk, target):
        intent = OrderIntent.model_validate(intent)
        target = PortfolioTarget.model_validate(target)
        if (
            digest(target) != risk.target_sha256
            or target.instrument != intent.instrument
        ):
            raise PermissionError("risk approval does not bind this target")
        if intent.intent_id in self.orders:
            if self.orders[intent.intent_id] != intent:
                raise ValueError("conflicting order")
            return False
        current = self.ledger.positions.get(
            intent.instrument, {"quantity": Decimal("0")}
        )["quantity"]
        expected = target_to_intent(
            target, current, self.metadata[intent.instrument], intent.expires_ms
        )
        if expected != intent:
            raise PermissionError("intent differs from approved target delta")
        if (
            not risk.approved
            or risk.target_id != intent.decision_id
            or risk.asof_ms != intent.created_ms
        ):
            raise PermissionError("risk approval required")
        if risk.account_snapshot_id != self.ledger.snapshot().snapshot_id:
            raise PermissionError("account changed after risk approval")
        if (
            intent.instrument not in self.metadata
            or sum(v > 0 for v in self.remaining.values()) >= self.max_pending
        ):
            raise ValueError("instrument unavailable or bounded order queue full")
        # Serial runtime admits one intent per state version. A subsequent intent
        # requires a new snapshot that accounts for outstanding reserves.
        if any(self.remaining.values()):
            raise PermissionError(
                "pending intent must settle/cancel before another admission"
            )
        meta = self.metadata[intent.instrument]
        if (
            intent.quantity_base % meta.quantity_step
            or intent.quantity_base < meta.min_quantity
        ):
            raise ValueError("quantity not aligned to metadata")
        self.orders[intent.intent_id] = intent
        self.remaining[intent.intent_id] = intent.quantity_base
        self.status[intent.intent_id] = "pending"
        self.approvals[intent.intent_id] = risk
        self.active.add(intent.intent_id)
        return True

    def cancel(self, intent_id, reason="cancelled"):
        if intent_id not in self.orders:
            raise ValueError("unknown intent")
        self.remaining[intent_id] = Decimal("0")
        self.status[intent_id] = reason
        self.active.discard(intent_id)

    def observe(self, event):
        identity = digest(event)
        if event.event_id in self.observations:
            if self.observations[event.event_id] != identity:
                raise ValueError("conflicting execution observation")
            return ()
        now = event.clock.known_ms
        produced = []
        liquidity = (
            event.payload.quantity_base * self.participation
            if event.payload.kind == "trade"
            else Decimal("0")
        )
        for key in sorted(self.active):
            order = self.orders[key]
            remaining = self.remaining[key]
            if remaining == 0:
                continue
            if now >= order.expires_ms:
                self.cancel(key, "expired")
                continue
            if order.instrument != event.instrument or event.payload.kind != "trade":
                continue
            if (
                event.clock.event_ms <= order.created_ms
                or now < order.created_ms + self.latency
            ):
                continue
            meta = self.metadata[order.instrument]
            side = 1 if order.side == "BUY" else -1
            price = event.payload.price * (1 + side * self.slippage)
            price = (price / meta.tick_size).to_integral_value(
                rounding=ROUND_CEILING if side > 0 else ROUND_FLOOR
            ) * meta.tick_size
            eligible = (
                order.limit_price is None
                or (side > 0 and price <= order.limit_price)
                or (side < 0 and price >= order.limit_price)
            )
            qty = min(remaining, liquidity)
            position = self.ledger.positions.get(
                order.instrument, {"quantity": Decimal("0")}
            )["quantity"]
            if order.reduce_only:
                qty = min(qty, abs(position)) if position * side < 0 else Decimal("0")
            qty = (qty / meta.quantity_step).to_integral_value(
                rounding=ROUND_DOWN
            ) * meta.quantity_step
            if (
                eligible
                and qty >= meta.min_quantity
                and qty * price >= meta.min_notional
            ):
                # Recheck fill-time collateral; adverse moves cannot consume
                # unlimited margin just because an earlier target was approved.
                equity = self.ledger.snapshot().equity
                gross_other = sum(
                    (
                        abs(p["quantity"]) * self.ledger.marks[i]
                        for i, p in self.ledger.positions.items()
                        if i != order.instrument
                    ),
                    Decimal("0"),
                )
                gross = gross_other + abs(position + side * qty) * price
                fee = qty * price * self.fee
                if gross + fee > equity or gross > equity * Decimal(
                    str(self.approvals[key].max_gross_fraction)
                ):
                    self.cancel(key, "fill-time margin rejected")
                    continue
                fill = Fill(
                    fill_id=digest((key, event.event_id)),
                    intent_id=key,
                    instrument=order.instrument,
                    time_ms=now,
                    side=order.side,
                    quantity_base=qty,
                    price=price,
                    fee_settlement=fee,
                )
                self.ledger.fill(fill)
                produced.append(fill)
                self.fills.append(fill)
                self.remaining[key] -= qty
                liquidity -= qty
                self.status[key] = "filled" if self.remaining[key] == 0 else "partial"
                if self.remaining[key] == 0:
                    self.active.discard(key)
            if order.time_in_force == "IOC" and self.remaining[key] > 0:
                self.cancel(key, "partial_cancelled" if produced else "no_fill")
        self.observations[event.event_id] = identity
        return tuple(produced)

    def checkpoint(self):
        state = {
            "ledger": self.ledger.checkpoint(),
            "metadata": [m.model_dump(mode="json") for m in self.metadata.values()],
            "assumptions": {
                "fee_rate": str(self.fee),
                "slippage": str(self.slippage),
                "latency_ms": self.latency,
                "participation": str(self.participation),
                "max_pending": self.max_pending,
            },
            "orders": {k: o.model_dump(mode="json") for k, o in self.orders.items()},
            "remaining": {k: str(v) for k, v in self.remaining.items()},
            "status": dict(self.status),
            "approvals": {
                k: v.model_dump(mode="json") for k, v in self.approvals.items()
            },
            "fills": [f.model_dump(mode="json") for f in self.fills],
            "observations": dict(self.observations),
        }
        return {"state": state, "sha256": digest(state)}

    @classmethod
    def restore(cls, checkpoint):
        import json
        from .ledger import Ledger

        state = checkpoint["state"]
        if digest(state) != checkpoint["sha256"]:
            raise ValueError("OMS checkpoint integrity failure")
        metadata = tuple(
            InstrumentMetadata.model_validate_json(json.dumps(m))
            for m in state["metadata"]
        )
        oms = cls(Ledger.restore(state["ledger"]), metadata, **state["assumptions"])
        oms.orders = {
            k: OrderIntent.model_validate_json(json.dumps(v))
            for k, v in state["orders"].items()
        }
        oms.remaining = {k: Decimal(v) for k, v in state["remaining"].items()}
        oms.status = dict(state["status"])
        oms.approvals = {
            k: RiskDecision.model_validate_json(json.dumps(v))
            for k, v in state["approvals"].items()
        }
        oms.fills = [Fill.model_validate_json(json.dumps(f)) for f in state["fills"]]
        oms.observations = dict(state["observations"])
        if (
            set(oms.orders) != set(oms.remaining)
            or set(oms.orders) != set(oms.status)
            or set(oms.orders) != set(oms.approvals)
        ):
            raise ValueError("incomplete OMS checkpoint")
        for key, order in oms.orders.items():
            filled = sum(
                (f.quantity_base for f in oms.fills if f.intent_id == key), Decimal("0")
            )
            if (
                not oms.remaining[key].is_finite()
                or not 0 <= oms.remaining[key] <= order.quantity_base - filled
            ):
                raise ValueError("invalid restored order quantities")
        if any(f.fill_id not in oms.ledger.seen for f in oms.fills):
            raise ValueError("fill/ledger mismatch")
        oms.active = {key for key, value in oms.remaining.items() if value > 0}
        return oms
