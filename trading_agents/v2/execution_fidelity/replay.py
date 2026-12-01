"""Frozen weights, separate mark valuation/trade fills, and independent cashbook."""

from decimal import Decimal, localcontext, ROUND_CEILING, ROUND_FLOOR
import gzip
import time

import numpy as np
import pandas as pd

from ..provenance import canonical, digest
from .engine import MODE, MarkEngine, InventoryCashbook
from .marks import HOUR, DELAY

D = Decimal
DAY = 24 * HOUR


def daily_statistics(frame, equity_column="equity"):
    daily = frame[frame.boundary_ms.mod(DAY).eq(0)].copy()
    daily["equity"] = daily[equity_column].map(float)
    daily["return"] = daily.equity.pct_change()
    daily["origin"] = daily.boundary_ms.astype("int64") - DAY
    daily = daily[daily["return"].notna()]
    values = frame[equity_column].map(float).to_numpy()
    return daily, dict(
        final_equity=float(values[-1]),
        return_pct=100 * (values[-1] / 10000 - 1),
        max_hourly_drawdown_pct=100
        * float(np.min(values / np.maximum.accumulate(values) - 1)),
        annualized_daily_vol=float(daily["return"].std(ddof=1) * np.sqrt(365))
        if len(daily) > 1
        else None,
        days=len(daily),
    )


def run_case(case, cfg, inputs, output, deadline):
    """The function accepts synthetic inputs for tests; CLI pins actual inputs."""
    with localcontext() as ctx:
        ctx.prec = 40
        return _run_case(case, cfg, inputs, output, deadline)


def _run_case(case, cfg, inputs, output, deadline):
    marks, trades, funding, tape = inputs
    rid = case["run_id"].replace("verified_funding_trade_valuation", MODE)
    engine = MarkEngine(cfg["symbols"], cost_multiplier=case["cost_multiplier"])
    book = InventoryCashbook(cfg["symbols"])
    start, end = cfg["start_ms"], cfg["end_ms"]
    events = [
        (t + DELAY, 1, "valuation", t) for t in range(start - HOUR, end + HOUR, HOUR)
    ]
    events += [(int(r["effective_ms"]) + DELAY, 0, "funding", r) for r in funding]
    for t in range(start, end, DAY):
        events += [
            (t, 2, "decision", t),
            (t + HOUR, 3, "fill", t),
            (t + 2 * HOUR, 4, "expiry", t),
        ]
    events.sort(
        key=lambda e: (
            e[0],
            e[1],
            str(e[3].get("source_event_id", ""))
            if isinstance(e[3], dict)
            else str(e[3]),
        )
    )
    tape_by_time = {int(r["origin"]): r for r in tape}
    opens = {(r["symbol"], int(r["open_ms"])): r for r in trades if r["valid_open"]}
    native_closes = {
        (r["symbol"], int(r["boundary_ms"])): r["close"] for r in trades if r["valid"]
    }
    states, decisions, fills, settlements, attempts, hourly = [], [], [], [], [], []
    max_error = D(0)
    slip = D(0)
    fixed_extra_cost = D(0)

    def record(identity, kind, known, boundary=None):
        nonlocal max_error
        a = engine.account
        error = abs(a.equity - book.equity(a.prices))
        max_error = max(max_error, error)
        if error > D("1e-18"):
            raise ValueError("independent inventory cashbook mismatch")
        unrealized = sum(
            (
                p["q"] * (a.prices[s] - p["entry"])
                for s, p in a.positions.items()
                if p["q"]
            ),
            D(0),
        )
        row = dict(
            action=identity,
            kind=kind,
            known_ms=known,
            boundary_ms=boundary,
            equity=str(a.equity),
            cash=str(a.cash),
            realized=str(a.realized),
            unrealized=str(unrealized),
            fees=str(a.fees),
            funding=str(a.funding),
            slippage_cost=str(slip),
            gross=float(
                sum(
                    (
                        abs(p["q"] * a.prices[s])
                        for s, p in a.positions.items()
                        if p["q"]
                    ),
                    D(0),
                )
                / a.equity
            ),
            net=float(
                sum(
                    (p["q"] * a.prices[s] for s, p in a.positions.items() if p["q"]),
                    D(0),
                )
                / a.equity
            ),
            pending=len(engine.pending),
        )
        states.append(row)
        if kind == "valuation":
            hourly.append(row)

    for k, (known, _, kind, payload) in enumerate(events):
        if k % 500 == 0 and time.monotonic() > deadline:
            raise TimeoutError("phase deadline")
        if kind == "valuation":
            rows = {s: marks.at(s, payload, known) for s in cfg["symbols"]}
            if any((s, payload) not in native_closes for s in cfg["symbols"]):
                raise ValueError("unmatched trade/mark valuation")
            c = dict(
                id=f"valuation-{payload}",
                kind="valuation",
                schema=MODE,
                known_ms=known,
                boundary_ms=payload,
                prices={s: r["close"] for s, r in rows.items()},
                basis="binance_native_mark_close",
                availability_basis="retrospective_boundary_plus5min_assumption",
                source_hashes={s: r["source_sha256"] for s, r in rows.items()},
            )
            engine.act(c)
            record(c["id"], kind, known, payload)
        elif kind == "funding":
            r = payload
            held = engine.account.quantity_at(r["symbol"], int(r["effective_ms"]))
            c = dict(
                id=r["source_event_id"],
                kind="verified_settlement",
                schema=MODE,
                known_ms=known,
                effective_ms=int(r["effective_ms"]),
                symbol=r["symbol"],
                reference=r["reference"],
                rate=r["rate"],
                basis="observed_funding_reference",
                classification=r["classification"],
                source_hash=r["source_hash"],
                source_event_id=r["source_event_id"],
                held_quantity=str(held),
            )
            engine.act(c)
            q, flow = book.settle(
                r["symbol"], int(r["effective_ms"]), r["reference"], r["rate"]
            )
            if q != held:
                raise ValueError("effective quantity mismatch")
            settlements.append(dict(c, cashflow=str(flow)))
            record(c["id"], kind, known)
        elif kind == "decision":
            r = tape_by_time.get(payload)
            if r is None:
                raise ValueError("missing frozen decision")
            if case["policy"] == "P0" or not isinstance(
                r.get("weights"), (list, np.ndarray)
            ):
                decisions.append(
                    dict(
                        origin=payload,
                        reason="frozen_" + str(r.get("reason")),
                        weight_hash=None,
                        orders=[],
                    )
                )
                continue
            symbols = list(r["symbols"])
            weights = [float(w) for w in r["weights"]]
            if set(symbols) - set(cfg["symbols"]) or len(symbols) != len(weights):
                raise ValueError("invalid weight tape")
            if {s for s, p in engine.account.positions.items() if p["q"]} - set(
                symbols
            ):
                decisions.append(
                    dict(
                        origin=payload,
                        reason="held_asset_ineligible_hold_whole_book",
                        weight_hash=None,
                        orders=[],
                    )
                )
                continue
            identity = f"decision-{payload}"
            result = engine.propose_weights(
                identity, payload, dict(zip(symbols, weights))
            )
            decisions.append(
                dict(
                    origin=payload,
                    reason=";".join(result["reasons"]) or "admitted",
                    symbols=symbols,
                    weights=weights,
                    weight_hash=digest(
                        dict(origin=payload, symbols=symbols, weights=weights)
                    ),
                    orders=result["orders"],
                )
            )
            record(identity, kind, known)
        elif kind == "fill":
            pending = sorted(
                list(engine.pending.values()),
                key=lambda o: (
                    abs(engine.account.positions[o["symbol"]]["q"] + o["remaining"])
                    >= abs(engine.account.positions[o["symbol"]]["q"]),
                    o["symbol"],
                ),
            )
            for order in pending:
                row = opens.get((order["symbol"], known))
                if row is None:
                    attempts.append(
                        dict(
                            order_id=order["id"],
                            known_ms=known,
                            fill=False,
                            reason="no_eligible_native_open",
                        )
                    )
                    continue
                c = dict(
                    id="print-" + order["id"],
                    kind="print",
                    known_ms=known,
                    order_id=order["id"],
                    price=row["open"],
                    available_quantity=str(abs(order["remaining"])),
                    basis="native_trade_first_print",
                    source_symbol=order["symbol"],
                    source_hash=row["source_hash"],
                    event_open_ms=known,
                )
                result = engine.act(c)
                attempts.append(dict(order_id=order["id"], known_ms=known, **result))
                if result.get("fill"):
                    book.fill(
                        order["symbol"],
                        known,
                        result["quantity"],
                        result["price"],
                        result["fee"],
                    )
                    slip += D(result["slippage_cost"])
                    q, raw = D(result["quantity"]), D(row["open"])
                    if case["cost_multiplier"] == 1:
                        twice = (
                            raw * (1 + D(".0002") * (1 if q > 0 else -1))
                        ).quantize(
                            D(".00000001"),
                            rounding=ROUND_CEILING if q > 0 else ROUND_FLOOR,
                        )
                        fixed_extra_cost += (
                            q * (twice - D(result["price"]))
                            + abs(q * twice) * D(".001")
                            - D(result["fee"])
                        )
                    fills.append(
                        dict(
                            order_id=order["id"],
                            created_ms=order["created_ms"],
                            effective_ms=known,
                            symbol=order["symbol"],
                            raw_trade_open=row["open"],
                            valuation_mark=str(engine.account.prices[order["symbol"]]),
                            mark_boundary_ms=engine.account.price_clocks[
                                order["symbol"]
                            ],
                            quantity=result["quantity"],
                            price=result["price"],
                            fee=result["fee"],
                            slippage_cost=result["slippage_cost"],
                            source_hash=row["source_hash"],
                            liquidity_basis="assumed_full_quantity_at_hourly_open_plus_slippage",
                        )
                    )
                record(c["id"], "print", known)
        else:
            c = dict(id=f"expiry-{known}", kind="expiry", known_ms=known)
            engine.act(c)
            record(c["id"], kind, known)
    checkpoint = engine.checkpoint()
    if MarkEngine.restore(checkpoint).checkpoint() != checkpoint:
        raise ValueError("nonexact engine replay")
    bundle = dict(
        init=dict(
            symbols=cfg["symbols"],
            mode=MODE,
            initial="10000",
            cost_multiplier=case["cost_multiplier"],
        ),
        actions=engine.actions,
        final_account_state=engine.account.state(),
        orders=engine.orders,
        final_chain=engine.actions[-1]["chain"],
    )
    with gzip.open(output / (rid + ".json.gz"), "wt") as f:
        f.write(canonical(bundle) + "\n")
    for name, rows in [
        ("states", states),
        ("decisions", decisions),
        ("fills", fills),
        ("funding", settlements),
        ("attempts", attempts),
    ]:
        pd.DataFrame(rows).to_parquet(
            output / (rid + "-" + name + ".parquet"), index=False
        )
    pd.DataFrame(fills).to_csv(output / (rid + "-fills.csv"), index=False)
    h = pd.DataFrame(hourly)
    h = h[h.boundary_ms >= start].copy()
    daily, stats = daily_statistics(h)
    daily[["origin", "equity", "return"]].to_parquet(
        output / (rid + "-daily.parquet"), index=False
    )
    a = engine.account
    pnl = a.equity - D("10000") + a.fees - a.funding
    bridge = D("10000") + (pnl + slip) - slip - a.fees + a.funding
    if abs(bridge - a.equity) > D("1e-18"):
        raise ValueError("component bridge")
    if case["policy"] == "P0" and (fills or a.equity != 10000):
        raise ValueError("cash control failed")
    stats.update(
        run_id=rid,
        original_run_id=case["run_id"],
        policy=case["policy"],
        risk_policy=case["risk_policy"],
        cost_multiplier=case["cost_multiplier"],
        states=len(states),
        fills=len(fills),
        funding_events=len(settlements),
        fees=str(a.fees),
        slippage_cost=str(slip),
        funding=str(a.funding),
        gross_reference_price_pnl=str(pnl + slip),
        net_execution_price_pnl=str(pnl),
        realized=str(a.realized),
        unrealized=str(a.equity - a.cash),
        max_external_error=str(max_error),
        max_internal_error=str(a.max_error),
        restore="exact",
        max_gross=float(h.gross.max()),
        mean_gross=float(h.gross.mean()),
        mean_net=float(h.net.mean()),
        turnover=str(a.turnover),
        rejected_proposals=sum(
            r["reason"] not in ("admitted", "frozen_cash_control") for r in decisions
        ),
        rejected_prints=sum(not r.get("fill", False) for r in attempts),
        expired_orders=sum(o["status"] == "expired" for o in engine.orders.values()),
        fixed_intent_double_cost_equity=str(a.equity - fixed_extra_cost)
        if case["cost_multiplier"] == 1
        else None,
        final_positions=a.state()["positions"],
        final_chain=engine.actions[-1]["chain"],
        terminal_inventory="unliquidated native mark valuation",
        frozen_weight_sequence_hash=digest([r.get("weight_hash") for r in decisions]),
    )
    return stats


def fixed_fill_revaluation(bundle, marks, cfg):
    """Revalue original observed-in-simulation quantities; do not re-admit orders."""
    with localcontext() as ctx:
        ctx.prec = 40
        book = InventoryCashbook(cfg["symbols"])
        trade = {}
        out = []
        max_identity_error = D(0)
        for action in bundle["actions"]:
            c, r = action["command"], action["result"]
            if c["kind"] == "valuation":
                trade.update(c["prices"])
                t = c["boundary_ms"]
                mark = {
                    s: marks.at(s, t, c["known_ms"])["close"] for s in cfg["symbols"]
                }
                trade_eq, mark_eq = book.equity(trade), book.equity(mark)
                identity = sum(
                    (
                        q * (D(mark[s]) - D(trade[s]))
                        for s, q in book.quantities.items()
                    ),
                    D(0),
                )
                max_identity_error = max(
                    max_identity_error, abs((mark_eq - trade_eq) - identity)
                )
                out.append(
                    dict(
                        boundary_ms=t,
                        trade_equity=str(trade_eq),
                        mark_equity=str(mark_eq),
                        difference=str(mark_eq - trade_eq),
                    )
                )
            elif c["kind"] == "print" and r.get("fill"):
                symbol = bundle["orders"][c["order_id"]]["symbol"]
                book.fill(symbol, c["known_ms"], r["quantity"], r["price"], r["fee"])
            elif c["kind"] == "verified_settlement":
                held, _ = book.settle(
                    c["symbol"], c["effective_ms"], c["reference"], c["rate"]
                )
                if held != D(c["held_quantity"]):
                    raise ValueError("old funding quantity mismatch")
        old_error = abs(book.equity(trade) - D(bundle["final_account_state"]["equity"]))
        if max(old_error, max_identity_error) > D("1e-18"):
            raise ValueError("fixed-fill identity/reconciliation failure")
        frame = pd.DataFrame(out)
        frame = frame[frame.boundary_ms >= cfg["start_ms"]].copy()
        daily, stats = daily_statistics(frame, "mark_equity")
        stats.update(
            max_identity_error=str(max_identity_error),
            old_final_equity_error=str(old_error),
            max_abs_hourly_valuation_difference=float(
                frame.difference.map(Decimal).map(abs).max()
            ),
            final_valuation_difference=frame.difference.iloc[-1],
        )
        return frame, daily, stats
