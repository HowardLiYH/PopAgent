"""Quantity, fee and volume diagnostics; never certify missing execution history."""

from decimal import Decimal

D = Decimal
HOUR = 3600000
DELAY = 300000


def positive(value):
    x = D(str(value))
    if not x.is_finite() or x <= 0:
        raise ValueError("positive finite value required")
    return x


def quantity_flags(quantity, minimum, maximum, step):
    q = positive(abs(D(str(quantity))))
    values = [None if v is None else D(str(v)) for v in (minimum, maximum, step)]
    if any(v is not None and (not v.is_finite() or v < 0) for v in values):
        raise ValueError("invalid quantity filter")
    lo, hi, increment = values
    return dict(
        below_minimum=None if lo is None else q < lo,
        above_maximum=None if hi is None else q > hi,
        off_step=None
        if increment is None or lo is None
        else False
        if increment == 0
        else (q - lo) % increment != 0,
    )


def reduction_compatible(quantity, position):
    q, p = D(str(quantity)), D(str(position))
    if not q.is_finite() or not p.is_finite():
        raise ValueError("finite signed inventory required")
    return q * p < 0 and abs(q) <= abs(p)


def notional_flag(quantity, mark, minimum, *, reduce_only=False, position=None):
    q, m = positive(abs(D(str(quantity)))), positive(mark)
    if reduce_only:
        if position is None or not reduction_compatible(quantity, position):
            raise ValueError("reduce-only cannot open or reverse inventory")
        return False
    return None if minimum is None else q * m < positive(minimum)


def fee_charge(quantity, price, rate):
    r = D(str(rate))
    if not r.is_finite() or r < 0:
        raise ValueError("invalid assumed fee rate")
    return positive(abs(D(str(quantity)))) * positive(price) * r


def scheduled_minimum(when, scenario):
    """A labelled schedule scenario, not a claim of actual historical activation."""
    return (
        scenario["before"]
        if when < scenario["scheduled_change_ms"]
        else scenario["after"]
    )


def latest_available_hour(symbol, known_ms, bars):
    boundary = ((known_ms - DELAY - 1) // HOUR) * HOUR
    row = bars.get((symbol, boundary - HOUR))
    if row is None:
        return None
    if row["boundary_ms"] + DELAY >= known_ms:
        raise ValueError("future or tied hourly availability")
    return row


def volume_ratio(quantity, row):
    if row is None:
        return None
    v = D(row["volume"])
    if not v.is_finite() or v < 0:
        raise ValueError("invalid native volume")
    if v == 0:
        return None
    return float(abs(D(str(quantity))) / v)
