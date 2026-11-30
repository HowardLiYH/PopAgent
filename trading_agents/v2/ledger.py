"""Deterministic linear-perpetual ledger, independent of trading policy."""

from copy import deepcopy
from decimal import Decimal, localcontext
from .contracts import (
    AccountState,
    Fill,
    FundingEvent,
    InstrumentKey,
    PositionState,
    exact_decimal,
)
from .provenance import digest

ZERO = Decimal("0")


class Ledger:
    def __init__(self, initial_collateral="10000", currency="USD"):
        self.initial = exact_decimal(initial_collateral)
        if self.initial <= 0:
            raise ValueError("positive initial collateral required")
        self.currency = currency
        self.cash = self.initial
        self.fees = self.funding = self.flows = self.mark_pnl = ZERO
        self.positions = {}
        self.marks = {}
        self.last_ms = 0
        self.journal = []
        self.seen = {}

    def _position(self, instrument):
        if (
            instrument.market != "linear_perpetual"
            or instrument.settlement_currency != self.currency
        ):
            raise ValueError("only same-settlement linear perpetuals supported")
        return self.positions.setdefault(
            instrument, {"quantity": ZERO, "entry": ZERO, "realized": ZERO}
        )

    def _record(self, event_id, kind, time_ms, payload):
        if type(time_ms) is not int or time_ms < 0:
            raise ValueError("UTC milliseconds required")
        content = {"id": event_id, "kind": kind, "time_ms": time_ms, "payload": payload}
        identity = digest(content)
        if event_id in self.seen:
            if self.seen[event_id] != identity:
                raise ValueError("conflicting ledger event")
            return False
        if time_ms < self.last_ms:
            raise ValueError(
                "late accounting event requires historical exposure reconstruction"
            )
        # Accounting rollback copies only mutable account state. Journals and
        # deduplication indices are appended only after successful reconciliation.
        names = (
            "cash",
            "fees",
            "funding",
            "flows",
            "mark_pnl",
            "positions",
            "marks",
            "last_ms",
        )
        backup = {name: deepcopy(getattr(self, name)) for name in names}
        try:
            with localcontext() as ctx:
                ctx.prec = 40
                self._apply(kind, payload)
                self.last_ms = time_ms
                self.reconcile()
            previous = self.journal[-1]["hash"] if self.journal else "0" * 64
            self.journal.append(
                content | {"previous": previous, "hash": digest((previous, content))}
            )
            self.seen[event_id] = identity
        except BaseException:
            self.__dict__.update(backup)
            raise
        return True

    def _apply(self, kind, payload):
        if kind == "cash":
            value = exact_decimal(payload["amount"])
            self.cash += value
            self.flows += value
            return
        instrument = InstrumentKey.model_validate_json(payload["instrument"])
        position = self._position(instrument)
        quantity = position["quantity"]
        if kind == "mark":
            price = exact_decimal(payload["price"])
            if price <= 0:
                raise ValueError("positive mark required")
            if instrument in self.marks:
                self.mark_pnl += quantity * (price - self.marks[instrument])
            self.marks[instrument] = price
        elif kind == "fill":
            fill = Fill.model_validate_json(payload["fill"])
            if fill.instrument != instrument or instrument not in self.marks:
                raise ValueError("fill instrument or mark missing")
            change = fill.quantity_base * (1 if fill.side == "BUY" else -1)
            resulting = quantity + change
            self.mark_pnl += change * (self.marks[instrument] - fill.price)
            if quantity == 0 or quantity * change > 0:
                position["entry"] = (
                    abs(quantity) * position["entry"] + abs(change) * fill.price
                ) / abs(resulting)
            else:
                closed = min(abs(quantity), abs(change))
                realized = (
                    closed
                    * (1 if quantity > 0 else -1)
                    * (fill.price - position["entry"])
                )
                position["realized"] += realized
                self.cash += realized
                if resulting == 0:
                    position["entry"] = ZERO
                elif resulting * quantity < 0:
                    position["entry"] = fill.price
            position["quantity"] = resulting
            self.cash -= fill.fee_settlement
            self.fees += fill.fee_settlement
        elif kind == "funding":
            funding = FundingEvent.model_validate_json(payload["funding"])
            if instrument.venue == "hyperliquid" and funding.reference_kind != "oracle":
                raise ValueError(
                    "Hyperliquid funding requires verified oracle reference"
                )
            payment = -quantity * funding.reference_price * funding.rate
            self.cash += payment
            self.funding += payment
        else:
            raise ValueError("unknown ledger event")

    def mark(self, instrument, price, time_ms, event_id):
        return self._record(
            event_id,
            "mark",
            time_ms,
            {
                "instrument": instrument.model_dump_json(),
                "price": str(exact_decimal(price)),
            },
        )

    def fill(self, fill):
        fill = Fill.model_validate(fill)
        return self._record(
            fill.fill_id,
            "fill",
            fill.time_ms,
            {
                "instrument": fill.instrument.model_dump_json(),
                "fill": fill.model_dump_json(),
            },
        )

    def settle(self, instrument, funding, time_ms):
        funding = FundingEvent.model_validate(funding)
        return self._record(
            "funding:" + digest((instrument, funding.settlement_id)),
            "funding",
            time_ms,
            {
                "instrument": instrument.model_dump_json(),
                "funding": funding.model_dump_json(),
            },
        )

    def external_cash(self, amount, time_ms, event_id):
        return self._record(
            event_id, "cash", time_ms, {"amount": str(exact_decimal(amount))}
        )

    def reconcile(self):
        unrealized = sum(
            (
                p["quantity"] * (self.marks.get(i, p["entry"]) - p["entry"])
                for i, p in self.positions.items()
            ),
            ZERO,
        )
        equity = self.cash + unrealized
        bridge = self.initial + self.flows + self.mark_pnl - self.fees + self.funding
        discrepancy = equity - bridge
        if abs(discrepancy) > Decimal("1e-18"):
            raise ArithmeticError(
                "equity reconciliation discrepancy: " + str(discrepancy)
            )
        return equity

    def snapshot(self, leverage=1):
        if type(leverage) is not int or leverage < 1:
            raise ValueError("positive integer leverage required")
        with localcontext() as ctx:
            ctx.prec = 40
            positions = tuple(
                PositionState(
                    instrument=i,
                    quantity_base=p["quantity"],
                    entry_price=p["entry"],
                    realized_pnl=p["realized"],
                    unrealized_pnl=p["quantity"]
                    * (self.marks.get(i, p["entry"]) - p["entry"]),
                    margin_reserved=abs(p["quantity"])
                    * self.marks.get(i, p["entry"])
                    / leverage,
                )
                for i, p in sorted(
                    self.positions.items(), key=lambda item: digest(item[0])
                )
            )
            return AccountState(
                snapshot_id=self.journal[-1]["hash"]
                if self.journal
                else digest(("initial", str(self.initial), self.currency)),
                asof_ms=self.last_ms,
                settlement_currency=self.currency,
                collateral=self.cash,
                equity=self.reconcile(),
                fees_paid=self.fees,
                funding_pnl=self.funding,
                external_flows=self.flows,
                positions=positions,
            )

    def checkpoint(self):
        return {
            "initial": str(self.initial),
            "currency": self.currency,
            "journal": deepcopy(self.journal),
            "state_hash": digest(self.snapshot()),
        }

    def bridge(self):
        return {
            "initial": str(self.initial),
            "external_flows": str(self.flows),
            "mark_and_execution_pnl": str(self.mark_pnl),
            "fees": str(self.fees),
            "funding_pnl": str(self.funding),
            "final_equity": str(self.reconcile()),
        }

    @classmethod
    def restore(cls, checkpoint):
        ledger = cls(checkpoint["initial"], checkpoint["currency"])
        previous = "0" * 64
        for row in checkpoint["journal"]:
            content = {k: row[k] for k in ("id", "kind", "time_ms", "payload")}
            if row["previous"] != previous or row["hash"] != digest(
                (previous, content)
            ):
                raise ValueError("corrupt journal chain")
            if not ledger._record(
                row["id"], row["kind"], row["time_ms"], row["payload"]
            ):
                raise ValueError("duplicate checkpoint row")
            previous = row["hash"]
        if digest(ledger.snapshot()) != checkpoint["state_hash"]:
            raise ValueError("checkpoint state mismatch")
        return ledger
