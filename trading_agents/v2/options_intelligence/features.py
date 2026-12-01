"""Unit-aware descriptive features; inventory signs are hypotheses, not observations."""

import math

import numpy as np


def interpolate(points, target):
    pairs = sorted(points)
    if len(pairs) < 2 or len({p[0] for p in pairs}) != len(pairs):
        raise ValueError("distinct bracketing points required")
    if not all(math.isfinite(x) and math.isfinite(y) for x, y in pairs):
        raise ValueError("nonfinite curve")
    if not pairs[0][0] <= target <= pairs[-1][0]:
        raise ValueError("extrapolation prohibited")
    return float(np.interp(target, [p[0] for p in pairs], [p[1] for p in pairs]))


def constant_tenor_iv(day_iv, target_days, year_days=365):
    if target_days <= 0 or year_days <= 0 or any(d <= 0 or v < 0 for d, v in day_iv):
        raise ValueError("invalid tenor/IV convention")
    total = interpolate([(d, v * v * d / year_days) for d, v in day_iv], target_days)
    return math.sqrt(total / (target_days / year_days))


def skew_25delta(call_curve, put_curve):
    if any(d <= 0 for d, _ in call_curve) or any(d >= 0 for d, _ in put_curve):
        raise ValueError(
            "explicit call-positive/put-negative delta convention required"
        )
    call = interpolate(call_curve, 0.25)
    put = interpolate(put_curve, -0.25)
    return {"put_minus_call_iv": put - call, "call_minus_put_risk_reversal": call - put}


def put_call_ratio(puts, calls, same_unit):
    if not same_unit or puts is None or calls is None or calls <= 0:
        return None
    if not math.isfinite(puts) or not math.isfinite(calls) or puts < 0:
        raise ValueError("invalid comparable quantities")
    return puts / calls


def exposure(
    quote, oi, hypothetical_inventory_sign, decision_ms, max_age_ms, mode="observed"
):
    if hypothetical_inventory_sign not in {-1, 0, 1}:
        raise ValueError("explicit inventory sign scenario required")
    meta = quote.instrument
    if not quote.clock.eligible(decision_ms, max_age_ms, mode) or not oi.clock.eligible(
        decision_ms, max_age_ms, mode
    ):
        raise ValueError("unavailable or stale quote/OI")
    if decision_ms >= meta.expiry_ms:
        raise ValueError("expired instrument")
    if (
        not meta.linear_greeks_verified
        or quote.greek_basis != "d_underlying_delta/d_quote_price"
        or meta.settlement == "inverse"
    ):
        raise ValueError("unverified or inverse Greek conversion")
    if (
        oi.quantity is None
        or oi.unit == "unknown"
        or quote.underlying_price is None
        or quote.gamma is None
        or quote.delta is None
    ):
        raise ValueError("incomplete exposure inputs")
    if oi.unit == "contracts":
        if meta.multiplier is None:
            raise ValueError("unknown historical multiplier")
        quantity = oi.quantity * meta.multiplier
    else:
        quantity = oi.quantity
    gross = quantity * quote.gamma * quote.underlying_price**2 * 0.01
    return {
        "gross_gamma_quote_per_1pct": gross,
        "scenario_signed_gamma": hypothetical_inventory_sign * gross,
        "scenario_signed_delta_quote": hypothetical_inventory_sign
        * quantity
        * quote.delta
        * quote.underlying_price,
        "dealer_inventory_observed": False,
        "chain_complete": quote.chain_complete,
    }


def concentration(strikes, exposures, spot, distance=0.05):
    if spot <= 0 or len(strikes) != len(exposures) or any(e < 0 for e in exposures):
        raise ValueError("invalid gross exposure inputs")
    total = sum(exposures)
    if total <= 0:
        return None
    return (
        sum(e for k, e in zip(strikes, exposures) if abs(k / spot - 1) <= distance)
        / total
    )
