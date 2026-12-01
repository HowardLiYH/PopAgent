"""One fixed weekend reversal diagnostic; no threshold/horizon search."""

from datetime import datetime, timedelta
from decimal import Decimal, ROUND_DOWN, ROUND_CEILING, ROUND_FLOOR
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

D = Decimal


def local_ms(day, hour):
    value = datetime.combine(
        day, datetime.min.time(), tzinfo=ZoneInfo("America/New_York")
    ) + timedelta(hours=hour)
    return int(value.timestamp() * 1000)


def weekend_schedule(config):
    low, high = [datetime.fromisoformat(x).date() for x in config["samples"]["cross"]]
    closed = set(config["weekend"]["closed_2026"] + config["weekend"]["early_2026"])
    rows = []
    day = low
    while day <= high:
        if day.weekday() == 4:
            monday = day + timedelta(days=3)
            sunday = day + timedelta(days=2)
            reason = (
                "outside_endpoint_window"
                if monday > high
                else "holiday_adjacent_or_early"
                if day.isoformat() in closed or monday.isoformat() in closed
                else None
            )
            rows.append(
                {
                    "weekend": day.isoformat(),
                    "friday": local_ms(day, 20),
                    "sunday": local_ms(sunday, 20),
                    "entry": local_ms(sunday, 21),
                    "mon10": local_ms(monday, 10),
                    "mon16": local_ms(monday, 16),
                    "reason": reason,
                }
            )
        day += timedelta(days=1)
    return rows


def trade_return(
    sign,
    signal_close,
    entry_open,
    exit_open,
    cost,
    funding_rows,
    prices,
    entry_ms,
    exit_ms,
):
    """Order quantity fixed from signal close; returns normalize actual entry notional."""
    if sign == 0:
        return {
            "traded": False,
            "price_after_cost_return": 0.0,
            "proxy_accounted_return": 0.0,
            "funding_excluded": False,
            "fee_per_notional": 0.0,
            "funding_per_notional": 0.0,
            "unknown_events": 0,
            "roundtrip_turnover": 0.0,
            "quantity": "0",
        }
    q = (
        D(str(sign)) * D("10000") / (D("1.02") + D(".0006") * cost) / D(signal_close)
    ).quantize(D(".000001"), rounding=ROUND_DOWN)

    def fill(raw, side):
        return (D(raw) * (1 + D(".0001") * cost * side)).quantize(
            D(".00000001"), rounding=ROUND_CEILING if side > 0 else ROUND_FLOOR
        )

    entry = fill(entry_open, sign)
    exit = fill(exit_open, -sign)
    initial = abs(q) * entry
    if initial * (1 + D(".0005") * cost) > 10000:
        result = trade_return(
            0, signal_close, entry_open, exit_open, cost, [], prices, entry_ms, exit_ms
        )
        result["rejection"] = "entry_margin_gap"
        return result
    fees = abs(q) * (entry + exit) * D(".0005") * cost
    price_pnl = q * (exit - entry)
    funding = D("0")
    unknown = 0
    missing = False
    for r in funding_rows:
        if entry_ms < r.effective_ms <= exit_ms:
            ref = prices.funding_proxy(r.symbol, r.effective_ms)
            if ref is None:
                missing = True
                continue
            funding -= q * D(ref[1]) * D(r.rate)
            unknown += r.classification == "UNKNOWN"
    return {
        "traded": True,
        "quantity": str(q),
        "entry_fill": str(entry),
        "exit_fill": str(exit),
        "initial_notional": str(initial),
        "price_pnl": str(price_pnl),
        "fees": str(fees),
        "funding_cashflow": str(funding),
        "price_after_cost_return": float((price_pnl - fees) / initial),
        "proxy_accounted_return": None
        if missing
        else float((price_pnl - fees + funding) / initial),
        "funding_excluded": missing,
        "fee_per_notional": float(fees / initial),
        "funding_per_notional": None if missing else float(funding / initial),
        "unknown_events": unknown,
        "roundtrip_turnover": float(abs(q) * (entry + exit) / initial),
    }


def slope(frame, target, asset_effects=False):
    columns = [np.ones(len(frame)), frame.W.to_numpy()]
    if asset_effects:
        columns.extend(
            (frame.symbol == s).to_numpy().astype(float)
            for s in sorted(frame.symbol.unique())[1:]
        )
    design = np.column_stack(columns)
    if len(frame) <= design.shape[1] or np.linalg.matrix_rank(design) < design.shape[1]:
        return None
    return float(np.linalg.lstsq(design, frame[target].to_numpy(), rcond=None)[0][1])


def clustered(frame, statistic, block, draws=2000):
    weekends = sorted(frame.weekend.unique())
    n = len(weekends)
    info = {"weekends": n, "blocks": n // block, "interval": None}
    if n // block < 4 or n < 8:
        return info
    rng = np.random.default_rng(20261201)
    groups = [frame[frame.weekend == w] for w in weekends]
    results = []
    for _ in range(draws):
        starts = rng.integers(0, n, size=int(np.ceil(n / block)))
        indices = ((starts[:, None] + np.arange(block)) % n).ravel()[:n]
        value = statistic(pd.concat([groups[i] for i in indices], ignore_index=True))
        if value is not None and np.isfinite(value):
            results.append(value)
    info["valid_draws"] = len(results)
    if len(results) == draws:
        info["interval"] = np.quantile(results, [0.025, 0.975]).tolist()
    return info
