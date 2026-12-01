"""Single-process authoritative joint paper account with atomic batch admission."""

from dataclasses import asdict
from copy import deepcopy
from decimal import Decimal, ROUND_DOWN
from threading import RLock
from .contracts import PortfolioTarget, RiskDecision, InstrumentMetadata
from .execution import SimulatedOMS, target_to_intent
from .ledger import Ledger
from .portfolio import PortfolioLimits
from .provenance import digest

D = Decimal


class JointPaperEngine:
    def __init__(
        self,
        metadata,
        initial="10000",
        currency="USDT",
        limits=None,
        fee_buffer="0.002",
        max_age_ms=360000,
        **execution,
    ):
        self.metadata = {
            m.instrument: InstrumentMetadata.model_validate(m) for m in metadata
        }
        if len(self.metadata) != 3 or len(metadata) != 3:
            raise ValueError("exactly three distinct instruments required")
        if any(
            i.market != "linear_perpetual"
            or i.settlement_currency != currency
            or i.quote_currency != currency
            for i in self.metadata
        ):
            raise ValueError(
                "currency conversion and non-linear instruments unsupported"
            )
        self.ledger = Ledger(initial, currency)
        self.limits = limits or PortfolioLimits()
        self.fee_buffer = D(fee_buffer)
        self.max_age_ms = max_age_ms
        if (
            not self.fee_buffer.is_finite()
            or self.fee_buffer < 0
            or type(max_age_ms) is not int
            or max_age_ms <= 0
        ):
            raise ValueError("invalid reserve/staleness limits")
        self.oms = {
            i: SimulatedOMS(self.ledger, (m,), **execution)
            for i, m in self.metadata.items()
        }
        if any(o.fee + o.slippage > self.fee_buffer for o in self.oms.values()):
            raise ValueError("fee reserve must cover declared fees and slippage")
        self.mark_clocks = {}
        self.batches = {}
        self.batch_fingerprints = {}
        self.events = {}
        self.unknown = False
        self.sequence = 0
        self.last_event_ms = 0
        self.lock = RLock()

    def _pending(self):
        return any(
            any(oms.remaining[key] > 0 for key in oms.active)
            for oms in self.oms.values()
        )

    def _version(self):
        return digest((self.ledger.snapshot().snapshot_id, self.sequence, self.unknown))

    def snapshot(self):
        with self.lock:
            return {
                "version": self._version(),
                "account": self.ledger.snapshot(),
                "pending": self._pending(),
                "unknown": self.unknown,
                "reserved_envelope": self._envelope()[0]
                if self.ledger.marks
                else D("0"),
            }

    def stress(self, shocks=None, fee_cost="0", funding_cost="0"):
        """Exact supplied-rule cross margin under explicit joint mark shocks."""
        with self.lock:
            shocks = {} if shocks is None else shocks
            if set(shocks) - set(self.metadata):
                raise ValueError("unknown stress instrument")
            fees, funding = D(fee_cost), D(funding_cost)
            if not fees.is_finite() or not funding.is_finite() or fees < 0:
                raise ValueError("invalid stress costs")
            equity = self.ledger.snapshot().equity - fees - funding
            initial, maintenance = D("0"), D("0")
            for i, metadata in self.metadata.items():
                shock = D(shocks.get(i, "0"))
                if not shock.is_finite() or shock <= -1:
                    raise ValueError("stress must preserve positive marks")
                mark = self.ledger.marks.get(i, D("0"))
                quantity = self.ledger.positions.get(i, {"quantity": D("0")})[
                    "quantity"
                ]
                equity += quantity * mark * shock
                notional = abs(quantity) * mark * (1 + shock)
                initial += notional
                maintenance += notional * D(str(metadata.maintenance_fraction))
            return {
                "equity": str(equity),
                "initial_margin_1x": str(initial),
                "maintenance_margin": str(maintenance),
                "initial_breach": equity < initial,
                "maintenance_breach": equity < maintenance,
                "venue_liquidation_claim": False,
            }

    def _envelope(self, endpoints=None, price_override=None):
        gross, low, high, turnover, max_leg = (D("0"),) * 5
        for instrument in self.metadata:
            current = self.ledger.positions.get(instrument, {"quantity": D("0")})[
                "quantity"
            ]
            if endpoints is not None:
                endpoint = endpoints[instrument]
            else:
                endpoint = current
                for key in self.oms[instrument].active:
                    oms = self.oms[instrument]
                    endpoint += oms.remaining[key] * (
                        1 if oms.orders[key].side == "BUY" else -1
                    )
            mark = (price_override or {}).get(
                instrument, self.ledger.marks.get(instrument, D("0"))
            )
            a, b = current * mark, endpoint * mark
            gross += max(abs(a), abs(b))
            max_leg = max(max_leg, abs(a), abs(b))
            low += min(a, b)
            high += max(a, b)
            turnover += abs(b - a)
        return gross, low, high, turnover, max_leg

    def admit(self, targets, expected_version, expires_ms):
        targets = tuple(PortfolioTarget.model_validate(t) for t in targets)
        targets = tuple(sorted(targets, key=lambda t: digest(t.instrument)))
        identity = digest(targets)
        batch_id = digest(tuple(t.decision_id for t in targets))
        with self.lock:
            if batch_id in self.batches:
                if self.batch_fingerprints[batch_id] != identity:
                    raise ValueError("conflicting batch retry")
                return deepcopy(self.batches[batch_id])
            account = self.ledger.snapshot()
            if self.unknown or expected_version != self._version():
                raise PermissionError("unknown or stale authoritative state")
            if self._pending():
                raise PermissionError("pending batch reserves collateral")
            if (
                len(targets) != 3
                or {t.instrument for t in targets} != set(self.metadata)
                or len({t.decision_id for t in targets}) != 3
            ):
                raise ValueError("complete unique instrument targets required")
            now = targets[0].asof_ms
            if (
                any(t.asof_ms != now for t in targets)
                or expires_ms <= now
                or account.asof_ms > now
            ):
                raise ValueError("invalid batch chronology")
            if account.equity <= 0:
                raise PermissionError("nonpositive equity")
            endpoints, intents = {}, []
            for t in targets:
                i, meta = t.instrument, self.metadata[t.instrument]
                mark = self.ledger.marks.get(i)
                clock = self.mark_clocks.get(i)
                if (
                    mark is None
                    or clock is None
                    or not clock < now
                    or now - clock > self.max_age_ms
                    or meta.available_ms >= now
                    or meta.effective_ms > now
                ):
                    raise PermissionError("missing, stale or unavailable mark/metadata")
                if (
                    t.margin_mode != "cross"
                    or t.leverage_setting != 1
                    or meta.max_leverage < 1
                ):
                    raise PermissionError(
                        "only conservative cross 1x envelope supported"
                    )
                if (
                    t.risk_snapshot_id != account.snapshot_id
                    or t.target_notional_usd != t.target_quantity_base * mark
                ):
                    raise PermissionError("target snapshot/notional mismatch")
                if (
                    abs(t.target_weight - float(t.target_notional_usd / account.equity))
                    > 1e-10
                ):
                    raise PermissionError("target allocation mismatch")
                q = (t.target_quantity_base / meta.quantity_step).to_integral_value(
                    rounding=ROUND_DOWN
                ) * meta.quantity_step
                if abs(q * mark) > account.equity * D(str(self.limits.per_asset)):
                    raise PermissionError("per-asset exposure cap")
                current = self.ledger.positions.get(i, {"quantity": D("0")})["quantity"]
                intent = target_to_intent(t, current, meta, expires_ms)
                # A below-minimum delta does not release any existing collateral.
                endpoints[i] = q if intent is not None else current
                if intent is not None:
                    intents.append((t, intent))
            gross, low, high, turnover, max_leg = self._envelope(endpoints)
            budget_equity = account.equity - turnover * self.fee_buffer
            if gross > budget_equity * D(str(self.limits.gross)):
                raise PermissionError("joint intermediate gross cap")
            if max(abs(low), abs(high)) > budget_equity * D(str(self.limits.net)):
                raise PermissionError("joint intermediate net cap")
            if max_leg > budget_equity * D(str(self.limits.per_asset)):
                raise PermissionError("per-asset cap after pending costs")
            if turnover > account.equity * D(str(self.limits.turnover)):
                raise PermissionError("joint turnover cap")
            if gross + turnover * self.fee_buffer > account.equity:
                raise PermissionError("joint collateral including pending fees")
            approved = []
            decisions = {
                target.decision_id: RiskDecision(
                    decision_id=digest((batch_id, target.decision_id)),
                    target_sha256=digest(target),
                    max_gross_fraction=self.limits.gross,
                    asof_ms=now,
                    approved=True,
                    reasons=(),
                    account_snapshot_id=account.snapshot_id,
                    target_id=target.decision_id,
                )
                for target in targets
            }
            # Validate all targets first. Each per-asset OMS then binds its target
            # and identical ledger snapshot. Submission cannot change ledger cash.
            try:
                for target, intent in intents:
                    risk = decisions[target.decision_id]
                    self.oms[target.instrument].submit(intent, risk, target)
                    approved.append((target.instrument, intent.intent_id, risk))
            except BaseException:
                for i, key, _ in approved:
                    oms = self.oms[i]
                    for mapping in (
                        oms.orders,
                        oms.remaining,
                        oms.status,
                        oms.approvals,
                    ):
                        mapping.pop(key)
                    oms.active.discard(key)
                raise
            result = {
                "batch_id": batch_id,
                "before_version": expected_version,
                "account_snapshot_id": account.snapshot_id,
                "targets": targets,
                "risk": tuple(decisions[t.decision_id] for t in targets),
                "intents": tuple(intent for _, intent in intents),
                "reserved_gross": str(gross),
                "reserved_fees": str(turnover * self.fee_buffer),
            }
            self.batches[batch_id] = deepcopy(result)
            self.batch_fingerprints[batch_id] = identity
            self.sequence += 1
            return result

    def cancel_pending(self, reason="joint cancellation"):
        with self.lock:
            changed = False
            for oms in self.oms.values():
                for key in tuple(oms.active):
                    oms.cancel(key, reason)
                    changed = True
            if changed:
                self.sequence += 1

    def set_unknown(self):
        with self.lock:
            self.unknown = True
            self.sequence += 1

    def reconcile_local(self, expected_ledger_hash):
        """Paper-only reconciliation; this is not an exchange order-status query."""
        with self.lock:
            if digest(self.ledger.checkpoint()) != expected_ledger_hash:
                raise ValueError("ledger reconciliation hash mismatch")
            self.ledger.reconcile()
            self.cancel_pending("reconciled unknown paper status")
            self.unknown = False
            self.sequence += 1

    def ingest(self, event):
        with self.lock:
            identity = digest(event)
            if event.event_id in self.events:
                if self.events[event.event_id] != identity:
                    raise ValueError("conflicting joint event")
                return ()
            if (
                event.instrument not in self.metadata
                or event.metadata_version != self.metadata[event.instrument].version
            ):
                raise ValueError("unknown instrument/metadata")
            if self.unknown:
                raise PermissionError(
                    "unknown execution state; explicit reconciliation required"
                )
            i, payload, now = event.instrument, event.payload, event.clock.known_ms
            if now < max(self.ledger.last_ms, self.last_event_ms):
                raise ValueError("late joint accounting event")
            if payload.kind == "context":
                self.ledger.mark(i, payload.mark_price, now, event.event_id)
                self.mark_clocks[i] = event.clock.event_ms
            elif payload.kind == "funding":
                self.ledger.settle(i, payload, now)
            # Expire on every clock across all instruments before computing reserve.
            for oms in self.oms.values():
                for key in tuple(oms.active):
                    if now >= oms.orders[key].expires_ms:
                        oms.cancel(key, "expired")
            if payload.kind == "trade" and self._pending():
                # Reserve the full remaining endpoints at the adverse execution
                # price. Margin released by other unfilled legs is not spendable.
                overrides = {
                    i: max(
                        self.ledger.marks.get(i, payload.price),
                        payload.price * (1 + self.oms[i].slippage),
                    )
                }
                gross, low, high, turnover, max_leg = self._envelope(
                    price_override=overrides
                )
                equity = self.ledger.snapshot().equity
                gap_loss = sum(
                    (
                        self.oms[i].remaining[key]
                        * abs(payload.price - self.ledger.marks[i])
                        for key in self.oms[i].active
                    ),
                    D("0"),
                )
                budget_equity = equity - turnover * self.fee_buffer - gap_loss
                if (
                    gross > budget_equity * D(str(self.limits.gross))
                    or max(abs(low), abs(high))
                    > budget_equity * D(str(self.limits.net))
                    or max_leg > budget_equity * D(str(self.limits.per_asset))
                    or gross > budget_equity
                ):
                    self.cancel_pending("joint fill-time reserve rejected")
                if any(
                    now - self.mark_clocks.get(asset, -self.max_age_ms)
                    > self.max_age_ms
                    for asset in self.metadata
                ):
                    self.cancel_pending("stale joint marks at fill")
            fills = self.oms[i].observe(event)
            self.events[event.event_id] = identity
            self.last_event_ms = now
            self.sequence += 1
            return fills

    def checkpoint(self):
        with self.lock:
            state = {
                "oms": [self.oms[i].checkpoint() for i in sorted(self.oms, key=digest)],
                "limits": asdict(self.limits),
                "fee_buffer": str(self.fee_buffer),
                "max_age_ms": self.max_age_ms,
                "mark_clocks": {digest(i): t for i, t in self.mark_clocks.items()},
                "batches": self.batches,
                "batch_fingerprints": self.batch_fingerprints,
                "events": self.events,
                "unknown": self.unknown,
                "sequence": self.sequence,
                "last_event_ms": self.last_event_ms,
            }
            return {"state": deepcopy(state), "sha256": digest(state)}

    @classmethod
    def restore(cls, checkpoint):
        import json
        from .provenance import canonical

        state = checkpoint["state"]
        if digest(state) != checkpoint["sha256"]:
            raise ValueError("joint checkpoint hash mismatch")
        restored = [SimulatedOMS.restore(v) for v in state["oms"]]
        if (
            len(restored) != 3
            or len({digest(o.ledger.checkpoint()) for o in restored}) != 1
        ):
            raise ValueError("inconsistent authoritative ledgers")
        metadata = tuple(m for o in restored for m in o.metadata.values())
        first = restored[0]
        obj = cls(
            metadata,
            str(first.ledger.initial),
            first.ledger.currency,
            PortfolioLimits(**state["limits"]),
            state["fee_buffer"],
            state["max_age_ms"],
            **state["oms"][0]["state"]["assumptions"],
        )
        obj.ledger = first.ledger
        obj.oms = {next(iter(o.metadata)): o for o in restored}
        for oms in obj.oms.values():
            oms.ledger = obj.ledger
        obj.mark_clocks = {
            i: state["mark_clocks"][digest(i)]
            for i in obj.metadata
            if digest(i) in state["mark_clocks"]
        }
        obj.batches = json.loads(canonical(state["batches"]))
        obj.batch_fingerprints = dict(state["batch_fingerprints"])
        obj.events = dict(state["events"])
        obj.unknown, obj.sequence = state["unknown"], state["sequence"]
        obj.last_event_ms = state["last_event_ms"]
        if (
            type(obj.sequence) is not int
            or obj.sequence < 0
            or obj.last_event_ms < obj.ledger.last_ms
        ):
            raise ValueError("invalid joint state version")
        for key, batch in obj.batches.items():
            if digest(batch["targets"]) != obj.batch_fingerprints[key]:
                raise ValueError("batch fingerprint mismatch")
        return obj
