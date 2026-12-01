"""Complete order-admission and per-asset diagnostics, derived from journals."""

from collections import Counter
from decimal import Decimal as D


def summarize_adapter(engine, decisions, fills, settlements):
    proposals = {
        a["command"]["known_ms"]: a
        for a in engine.actions
        if a["command"]["kind"] == "proposal"
    }
    quantities = {s: D(0) for s in engine.account.symbols}
    rows, reasons = [], Counter()
    # Every decision has an expiry at +2h and the next decision is +24h.
    for decision in decisions:
        action = proposals.get(decision["origin"])
        if action is None:
            continue
        command, result = action["command"], action["result"]
        for entry in command["adapter"]:
            row = dict(entry, decision_ms=decision["origin"])
            order_ids = [
                oid
                for oid in result["orders"]
                if engine.orders[oid]["symbol"] == entry["symbol"]
            ]
            related = [f for f in fills if f["order_id"] in order_ids]
            q = sum((D(f["quantity"]) for f in related), D(0))
            actual = D(entry["held_quantity"]) + q
            row.update(
                order_ids=order_ids,
                filled_delta=str(q),
                actual_quantity_after_expiry=str(actual),
                admitted_delta=entry["admitted_delta"] if result["approved"] else "0",
                risk_reasons=result["reasons"],
                expired=any(
                    engine.orders[oid]["status"] == "expired" for oid in order_ids
                ),
            )
            if entry["desired_quantity"] is not None:
                residual = D(entry["desired_quantity"]) - actual
                row.update(
                    residual_quantity=str(residual),
                    absolute_residual_notional=str(abs(residual) * D(entry["mark"])),
                )
            else:
                row.update(residual_quantity=None, absolute_residual_notional=None)
            row["status"] = (
                "filled"
                if related
                else "expired"
                if row["expired"]
                else "risk_rejected"
                if result["reasons"]
                else "no_op"
                if entry["reasons"] == ["zero_delta"]
                else "rule_rejected"
            )
            reasons.update(entry["reasons"])
            reasons.update("risk:" + r for r in result["reasons"])
            rows.append(row)
    per_asset = {}
    for symbol in quantities:
        fs = [r for r in fills if r["symbol"] == symbol]
        quantity = sum((D(r["quantity"]) for r in fs), D(0))
        fees = sum((D(r["fee"]) for r in fs), D(0))
        slip = sum((D(r["slippage_cost"]) for r in fs), D(0))
        funding = sum(
            (D(r["cashflow"]) for r in settlements if r["symbol"] == symbol), D(0)
        )
        inventory_cash = -sum((D(r["quantity"]) * D(r["price"]) for r in fs), D(0))
        pnl = inventory_cash + quantity * engine.account.prices[symbol] - fees + funding
        per_asset[symbol] = dict(
            net_pnl=str(pnl),
            fees=str(fees),
            slippage=str(slip),
            funding=str(funding),
            final_quantity=str(quantity),
            fills=len(fs),
        )
    if abs(
        sum((D(r["net_pnl"]) for r in per_asset.values()), D(0))
        - (engine.account.equity - D("10000"))
    ) > D("1e-18"):
        raise ValueError("per-asset component mismatch")
    errors = [
        D(r["absolute_residual_notional"])
        for r in rows
        if r["absolute_residual_notional"] is not None
    ]
    counts = Counter(r["status"] for r in rows)
    return rows, dict(
        order_attempts=sum(
            r["raw_delta"] is not None and D(r["raw_delta"]) != 0 for r in rows
        ),
        rounded_attempts=sum(r.get("was_rounded", False) for r in rows),
        order_status_counts=dict(counts),
        rejection_reasons=dict(reasons),
        admitted_orders=len(engine.orders),
        mean_absolute_tracking_notional=str(sum(errors, D(0)) / len(errors))
        if errors
        else "0",
        max_absolute_tracking_notional=str(max(errors, default=D(0))),
        tracking_basis="per asset at each daily decision; original decision mark; actual after expiry",
        per_asset=per_asset,
    )
