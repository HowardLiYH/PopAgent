"""Complete synthetic N-account acceptance replay, no live/provider calls."""

from decimal import Decimal

from ..panel import HOUR, DELAY
from .allocation import ResearchEngine

D = Decimal


def synthetic_replay(n, mode="native_trade_proxy", cash=False):
    symbols = [f"SYNTHETIC{i:02d}" for i in range(n)]
    engine = ResearchEngine(symbols, mode)
    states = []

    def call(event):
        result = engine.act(event)
        states.append(
            {
                "action": event["id"],
                "state": engine.account.state(),
                "error": str(engine.account.reconcile()),
            }
        )
        return result

    def mark(h, price):
        call(
            {
                "id": f"valuation{h}",
                "kind": "valuation",
                "schema": mode,
                "known_ms": h * HOUR + DELAY,
                "boundary_ms": h * HOUR,
                "prices": {s: str(price + i) for i, s in enumerate(symbols)},
            }
        )

    def proposal(h, reverse=False):
        weights = {
            s: (
                0.0
                if cash
                else (0.02 if i % 2 == 0 else -0.02) * (-1 if reverse else 1)
            )
            for i, s in enumerate(symbols)
        }
        result = engine.propose_weights(f"proposal{h}", h * HOUR, weights)
        states.append(
            {
                "action": f"proposal{h}",
                "state": engine.account.state(),
                "error": str(engine.account.reconcile()),
            }
        )
        return result

    def print_orders(h, partial):
        for i, (oid, o) in enumerate(list(engine.pending.items())):
            call(
                {
                    "id": f"fill{h}-{i}",
                    "kind": "print",
                    "known_ms": h * HOUR,
                    "order_id": oid,
                    "price": str(101 + i),
                    "available_quantity": str(
                        abs(o["remaining"]) / (2 if partial and i == 0 else 1)
                    ),
                }
            )

    def funding(effective, rate, label):
        e = {
            "id": label,
            "schema": mode,
            "kind": "proxy_settlement"
            if mode == "native_trade_proxy"
            else "verified_settlement",
            "known_ms": effective + DELAY,
            "effective_ms": effective,
            "symbol": symbols[0],
            "rate": rate,
            "reference": "101",
            "source_hash": "a" * 64,
            "source_event_id": label,
            "classification": "UNKNOWN",
        }
        if mode == "native_trade_proxy":
            e.update(basis="native_trade_close_proxy", reference_boundary_ms=2 * HOUR)
        else:
            e.update(basis="observed_funding_reference", classification="Regular")
        call(e)

    mark(1, 100)
    proposal(2)
    print_orders(3, True)
    mark(3, 102)
    funding(3 * HOUR + 1000, ".0001", "ordinary-row")
    funding(3 * HOUR + 2000, "-.0002", "distinct-same-hour-row")
    call({"id": "expire4", "kind": "expiry", "known_ms": 4 * HOUR})
    checkpoint = engine.checkpoint()
    restored = ResearchEngine.restore(checkpoint)
    assert restored.checkpoint() == checkpoint
    mark(5, 103)
    proposal(6, True)
    print_orders(7, False)
    # Delayed record settles the pre-fill quantity on an exact effective-time tie.
    funding(7 * HOUR, ".0001", "tie-row")
    mark(8, 99)
    before = engine.account.quantity_at(symbols[0], 7 * HOUR)
    after = engine.account.quantity_at(symbols[0], 7 * HOUR, after_tie=True)
    final = engine.checkpoint()
    assert ResearchEngine.restore(final).checkpoint() == final
    # Replay suffix on independently restored midstream engine.
    for row in final["actions"][len(checkpoint["actions"]) :]:
        restored.act(row["command"])
    assert restored.checkpoint() == final
    return (
        engine,
        states,
        {
            "n": n,
            "mode": mode,
            "cash": cash,
            "states": len(states),
            "max_error": str(engine.account.max_error),
            "final_equity": str(engine.account.equity),
            "fees": str(engine.account.fees),
            "funding": str(engine.account.funding),
            "tie_before_quantity": str(before),
            "tie_after_quantity": str(after),
            "alternate_tie_funding_difference": str(
                -(after - before) * D("101") * D(".0001")
            ),
            "checkpoint_restore": "exact",
            "repeat_suffix": "exact",
            "final_chain": engine.actions[-1]["chain"],
            "orders": {
                status: sum(o["status"] == status for o in engine.orders.values())
                for status in ("filled", "partial", "expired")
            },
        },
    )


def independent_equity_states(engine, states):
    """Second inventory cashbook implementation, reading public event/action records."""
    initial = engine.account.initial
    quantities = {s: D("0") for s in engine.account.symbols}
    hist = {s: [] for s in quantities}
    prices = {}
    cash = initial
    equities = {}
    events = {r["event"]["id"]: r["event"] for r in engine.account.journal}
    for action in engine.actions:
        command = action["command"]
        e = events.get(command["id"])
        if e:
            kind = e["kind"]
            if kind == "valuation":
                prices.update({s: D(p) for s, p in e["prices"].items()})
            elif kind == "fill":
                s = e["symbol"]
                q = D(e["quantity"])
                quantities[s] += q
                cash -= q * D(e["price"]) + D(e["fee"])
                hist[s].append((e["effective_ms"], quantities[s]))
            else:
                s = e["symbol"]
                previous = [q for t, q in hist[s] if t < e["effective_ms"]]
                held = previous[-1] if previous else D("0")
                cash -= held * D(e["reference"]) * D(e["rate"])
        equities[command["id"]] = cash + sum(
            (q * prices[s] for s, q in quantities.items() if q), D("0")
        )
    errors = [abs(D(r["state"]["equity"]) - equities[r["action"]]) for r in states]
    if max(errors) > D("1e-18"):
        raise ValueError("external reference failed")
    return str(max(errors))
