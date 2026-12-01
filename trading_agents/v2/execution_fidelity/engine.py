"""Additive mark-valued research mode; frozen XP account/OMS rules are reused.

Trade-return forecasts and supplied execution/margin assumptions are unchanged.
No historical exchange-filter or liquidation fidelity is implied.
"""

from decimal import Decimal

from ..cross_asset.xpr.account import ResearchAccount
from ..cross_asset.xpr.allocation import ResearchEngine
from .marks import HOUR, DELAY, SYMBOLS

MODE = "crypto_mark_research_v1"


def valid_hash(value):
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(c in "0123456789abcdef" for c in value)
    )


class MarkAccount(ResearchAccount):
    def __init__(self, symbols, mode=MODE, initial="10000"):
        if mode != MODE or not set(symbols) <= set(SYMBOLS):
            raise ValueError("only frozen native crypto mark research mode")
        super().__init__(symbols, "verified_funding_trade_valuation", initial)
        self.mode = MODE

    def _apply(self, event):
        if event["kind"] == "valuation":
            if (
                event.get("basis") != "binance_native_mark_close"
                or event.get("availability_basis")
                != "retrospective_boundary_plus5min_assumption"
                or set(event.get("source_hashes", {})) != set(event["prices"])
                or not all(
                    valid_hash(h) for h in event.get("source_hashes", {}).values()
                )
                or event["boundary_ms"] % HOUR
                or event["known_ms"] != event["boundary_ms"] + DELAY
            ):
                raise ValueError("explicit hourly mark provenance/clock required")
        if event["kind"] == "verified_settlement" and not valid_hash(
            event.get("source_hash")
        ):
            raise ValueError("funding source hash required")
        super()._apply(event)


class MarkEngine(ResearchEngine):
    def __init__(self, symbols, mode=MODE, initial="10000", cost_multiplier=1):
        super().__init__(
            symbols, "verified_funding_trade_valuation", initial, cost_multiplier
        )
        self.account = MarkAccount(symbols, mode, initial)

    def act(self, command):
        if command.get("id") in self.action_ids:
            return super().act(command)
        if command.get("kind") == "print":
            order = self.orders.get(command.get("order_id"))
            if (
                order is None
                or command.get("basis") != "native_trade_first_print"
                or command.get("source_symbol") != order["symbol"]
                or not valid_hash(command.get("source_hash"))
                or command.get("event_open_ms") != command.get("known_ms")
            ):
                self.account.halted = True
                raise ValueError(
                    "trade execution provenance required; marks are not fills"
                )
            for s, p in self.account.positions.items():
                if p["q"] or s == order["symbol"]:
                    boundary = self.account.price_clocks.get(s)
                    if (
                        boundary is None
                        or command["known_ms"] - boundary > 2 * HOUR
                        or boundary + DELAY >= command["known_ms"]
                    ):
                        self.account.halted = True
                        raise ValueError("stale or unavailable mark at execution")
        return super().act(command)


class InventoryCashbook:
    """Independent signed-inventory reference, no average-entry ledger reuse."""

    def __init__(self, symbols, initial="10000"):
        self.cash = Decimal(initial)
        self.quantities = {s: Decimal(0) for s in symbols}
        self.history = {s: [] for s in symbols}
        self.fees = self.funding = Decimal(0)

    def fill(self, symbol, when, quantity, price, fee):
        q, p, f = map(Decimal, (quantity, price, fee))
        self.cash -= q * p + f
        self.fees += f
        self.quantities[symbol] += q
        self.history[symbol].append((when, self.quantities[symbol]))

    def settle(self, symbol, effective, reference, rate):
        previous = [q for t, q in self.history[symbol] if t < effective]
        held = previous[-1] if previous else Decimal(0)
        flow = -held * Decimal(reference) * Decimal(rate)
        self.cash += flow
        self.funding += flow
        return held, flow

    def equity(self, prices):
        return self.cash + sum(
            (q * Decimal(prices[s]) for s, q in self.quantities.items() if q),
            Decimal(0),
        )
