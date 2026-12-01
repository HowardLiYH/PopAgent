"""Decimal research ledger with explicitly separate proxy and verified-funding modes.

This is a linear inventory/accounting approximation, not a venue margin model.
The old real-mark/oracle ledger remains unchanged.
"""

from bisect import bisect_left
from copy import deepcopy
from decimal import Decimal, localcontext

from ...contracts import exact_decimal
from ...provenance import digest

D = Decimal
ZERO = D("0")
MODES = ("native_trade_proxy", "verified_funding_trade_valuation")


def number(value, positive=False):
    x = exact_decimal(value)
    if positive and x <= 0:
        raise ValueError("positive price required")
    return x


class ResearchAccount:
    def __init__(self, symbols, mode="native_trade_proxy", initial="10000"):
        if mode not in MODES or not symbols or len(set(symbols)) != len(symbols):
            raise ValueError("invalid account universe/mode")
        self.symbols, self.mode = tuple(symbols), mode
        self.initial = number(initial, True)
        self.cash = self.reference_cash = self.initial
        self.fees = self.funding = self.realized = self.turnover = ZERO
        self.positions = {s: {"q": ZERO, "entry": ZERO} for s in self.symbols}
        self.prices, self.price_clocks = {}, {}
        self.history = {s: [] for s in self.symbols}
        self.last_ms = -1
        self.max_error = ZERO
        self.halted = False
        self.journal, self.ids = [], {}

    @property
    def equity(self):
        return self.cash + sum(
            (
                p["q"] * (self.prices[s] - p["entry"])
                for s, p in self.positions.items()
                if p["q"]
            ),
            ZERO,
        )

    def quantity_at(self, symbol, effective_ms, *, after_tie=False):
        history = self.history[symbol]
        k = bisect_left([x[0] for x in history], effective_ms + int(after_tie)) - 1
        return history[k][1] if k >= 0 else ZERO

    def reconcile(self):
        with localcontext() as context:
            context.prec = 40
            independent = self.reference_cash + sum(
                (p["q"] * self.prices[s] for s, p in self.positions.items() if p["q"]),
                ZERO,
            )
            bridge = (
                self.initial
                + self.realized
                - self.fees
                + self.funding
                + sum(
                    (
                        p["q"] * (self.prices[s] - p["entry"])
                        for s, p in self.positions.items()
                        if p["q"]
                    ),
                    ZERO,
                )
            )
            error = max(abs(self.equity - independent), abs(self.equity - bridge))
            self.max_error = max(self.max_error, error)
            if error > D("1e-18"):
                self.halted = True
                raise ValueError("independent cashflow reconciliation failed")
            return error

    def state(self):
        return {
            "mode": self.mode,
            "cash": str(self.cash),
            "equity": str(self.equity),
            "fees": str(self.fees),
            "funding": str(self.funding),
            "realized": str(self.realized),
            "turnover": str(self.turnover),
            "positions": {
                s: {k: str(v) for k, v in p.items()} for s, p in self.positions.items()
            },
            "prices": {s: str(p) for s, p in self.prices.items()},
            "halted": self.halted,
            "last_ms": self.last_ms,
        }

    def apply(self, event):
        event = deepcopy(event)
        identity, fingerprint = event.get("id"), digest(event)
        if identity in self.ids:
            if self.ids[identity] != fingerprint:
                self.halted = True
                raise ValueError("conflicting event identity")
            return False
        if self.halted:
            raise ValueError("unknown account state halted")
        # Copy O(N) current state; preserve history prefixes without copying all past fills.
        saved = {
            k: v
            for k, v in self.__dict__.items()
            if k not in ("journal", "ids", "history")
        }
        for key in ("positions", "prices", "price_clocks"):
            saved[key] = dict(saved[key])
        history_sizes = {s: len(rows) for s, rows in self.history.items()}
        try:
            with localcontext() as context:
                context.prec = 40
                self._apply(event)
                self.reconcile()
        except Exception:
            self.__dict__.update(saved)
            for symbol, length in history_sizes.items():
                del self.history[symbol][length:]
            self.halted = True
            raise
        self.ids[identity] = fingerprint
        previous = self.journal[-1]["chain"] if self.journal else "0" * 64
        record = {
            "event": event,
            "state_hash": digest(self.state()),
            "previous": previous,
        }
        record["chain"] = digest(record)
        self.journal.append(record)
        return True

    def _apply(self, e):
        t = e.get("known_ms")
        if not e.get("id") or type(t) is not int or t < self.last_ms:
            raise ValueError("invalid identity or late feedback")
        if e.get("schema") != self.mode:
            raise ValueError("accounting schema mismatch")
        kind = e.get("kind")
        if kind == "valuation":
            boundary = e["boundary_ms"]
            if boundary + 300000 > t or boundary < 0:
                raise ValueError("ineligible native valuation clock")
            prices = {s: number(p, True) for s, p in e["prices"].items()}
            if not prices or set(prices) - set(self.symbols):
                raise ValueError("unknown valuation instrument")
            for s in prices:
                if s in self.price_clocks and boundary <= self.price_clocks[s]:
                    raise ValueError("stale valuation version")
            self.prices.update(prices)
            self.price_clocks.update({s: boundary for s in prices})
        elif kind == "fill":
            s = e["symbol"]
            q = number(e["quantity"])
            price = number(e["price"], True)
            fee = number(e["fee"])
            effective = e["effective_ms"]
            if (
                s not in self.positions
                or s not in self.prices
                or q == 0
                or fee < 0
                or effective != t
            ):
                raise ValueError("invalid signed fill")
            if not e.get("order_id") or effective < e["created_ms"] + 3600000:
                raise ValueError("fill precedes next hourly open")
            if effective >= e["expires_ms"]:
                raise ValueError("expired fill")
            p = self.positions[s]
            old, entry = p["q"], p["entry"]
            new = old + q
            realized = ZERO
            if old * q >= 0:
                new_entry = (abs(old) * entry + abs(q) * price) / abs(new)
            else:
                closed = min(abs(old), abs(q))
                realized = closed * (price - entry) * (1 if old > 0 else -1)
                new_entry = price if old * new < 0 else entry if new else ZERO
            self.cash += realized - fee
            self.reference_cash -= q * price + fee
            self.realized += realized
            self.fees += fee
            self.turnover += abs(q * price)
            self.positions[s] = {"q": new, "entry": new_entry}
            self.history[s].append((effective, new))
        elif kind in ("proxy_settlement", "verified_settlement"):
            expected = (
                "proxy_settlement"
                if self.mode == "native_trade_proxy"
                else "verified_settlement"
            )
            if kind != expected:
                raise ValueError("mixed funding accounting modes")
            s = e["symbol"]
            effective = e["effective_ms"]
            rate = number(e["rate"])
            price = number(e["reference"], True)
            if (
                s not in self.positions
                or type(effective) is not int
                or effective < 0
                or t < effective + 300000
            ):
                raise ValueError("invalid settlement chronology")
            if not e.get("source_hash") or not e.get("source_event_id"):
                raise ValueError("funding source identity required")
            if kind == "proxy_settlement":
                if (
                    e.get("basis") != "native_trade_close_proxy"
                    or e["reference_boundary_ms"] + 300000 >= effective
                ):
                    raise ValueError("future/tied proxy price")
            elif (
                e.get("basis") != "observed_funding_reference"
                or e.get("classification") != "Regular"
            ):
                raise ValueError("unverified settlement semantics")
            held = self.quantity_at(s, effective)
            flow = -held * price * rate
            if "held_quantity" in e and number(e["held_quantity"]) != held:
                raise ValueError("incorrect effective settlement quantity")
            self.cash += flow
            self.reference_cash += flow
            self.funding += flow
        else:
            raise ValueError("unknown event kind")
        self.last_ms = t

    def checkpoint(self):
        return {
            "symbols": list(self.symbols),
            "mode": self.mode,
            "initial": str(self.initial),
            "journal": deepcopy(self.journal),
            "state": self.state(),
            "max_error": str(self.max_error),
        }

    @classmethod
    def restore(cls, checkpoint):
        account = cls(checkpoint["symbols"], checkpoint["mode"], checkpoint["initial"])
        for row in checkpoint["journal"]:
            account.apply(row["event"])
            if account.journal[-1] != row:
                raise ValueError("tampered account journal")
        # A halt is durable and cannot be cleared by restoring the last valid economic event.
        account.halted = checkpoint["state"]["halted"]
        if (
            account.state() != checkpoint["state"]
            or str(account.max_error) != checkpoint["max_error"]
        ):
            raise ValueError("checkpoint state mismatch")
        return account
