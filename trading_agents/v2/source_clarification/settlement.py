"""Source comparison and conditional linear settlement audit; no venue activation.

Neither source expression is selected as a historical rule. An observed event
must independently establish rate semantics, reference, timing, rights and rules.
"""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo


def number(value):
    out = Decimal(str(value))
    if not out.is_finite():
        raise ValueError("finite value required")
    return out


def published_expressions(source, kind, mark, dividend=0, ratio=0):
    """Raw expressions, NOT interchangeable rates or executable source selection."""
    m, d, r = map(number, (mark, dividend, ratio))
    if m <= 0 or d < 0 or r < 0:
        raise ValueError("positive mark and nonnegative dividend/ratio required")
    if kind not in ("cash", "stock", "combined"):
        raise ValueError("unknown dividend kind")
    if source == "faq_20261001":
        return {
            "cash": -d / m,
            "stock": -r / (1 + r),
            "combined": -(d / m + r) / (1 + r),
        }[kind]
    if source == "clearing_73A_observed_20261201":
        if m <= d:
            raise ValueError("clearing denominator requires mark > dividend")
        return {"cash": d / (m - d), "stock": -r, "combined": d / (m - d) * r}[kind]
    raise ValueError("explicit documented source required; no default")


def us_schedule(source, ex_date):
    """Illustrative source schedules, not proof of a historical event's rules."""
    day = date.fromisoformat(ex_date)
    prev = day - timedelta(days=1)
    if source == "faq_20261001":
        clocks = {
            "hourly_notice": (prev, "15:30"),
            "hourly_effective": (prev, "16:00"),
            "reduce_only": (prev, "19:30"),
            "special_after_regular": (prev, "20:00"),
            "restore_interval": (prev, "20:01"),
        }
    elif source == "clearing_73A_observed_20261201":
        clocks = {
            "hourly_notice": (prev, "09:30"),
            "hourly_effective": (prev, "10:00"),
            "reduce_only": (prev, "16:00"),
            "special_after_regular": (prev, "20:00"),
            "restore_interval": (day, "10:00"),
        }
    else:
        raise ValueError("explicit documented source required")
    return {
        key: datetime.combine(d, time.fromisoformat(t), ZoneInfo("America/New_York"))
        .astimezone(ZoneInfo("UTC"))
        .isoformat()
        for key, (d, t) in clocks.items()
    }


@dataclass(frozen=True)
class Event:
    event_id: str
    symbol: str
    actual_ms: int
    kind: str
    rate: str
    reference: str | None
    reference_kind: str
    rate_convention: str
    quantity_unit: str
    currency: str
    rights_verified: bool
    rules_resolved: bool
    rule_from_ms: int
    rule_to_ms: int
    source_sha256: str
    timing_exact: bool = True


def conditional_cashflows(events, positions):
    """Return cashflows only with explicit evidence and pre-event quantities.

    positions maps symbol -> [(actual_ms, signed UNDERLYING quantity)]. Exact
    same-time changes are ambiguous without a sequence and therefore rejected.
    This diagnostic does not connect to or relax the existing XP ledger.
    """
    unique = {}
    for event in events:
        key = (event.symbol, event.event_id)
        if key in unique and unique[key] != event:
            raise ValueError("conflicting event identity")
        unique[key] = event
    result = []
    for e in sorted(unique.values(), key=lambda x: (x.actual_ms, x.symbol, x.event_id)):
        if (
            not e.event_id
            or e.kind not in ("Regular", "Special")
            or e.reference is None
            or e.reference_kind != "actual_event_mark"
            or e.rate_convention != "positive_long_pays"
            or e.quantity_unit != "underlying"
            or not e.currency
            or not e.rights_verified
            or not e.rules_resolved
            or not e.timing_exact
            or not e.rule_from_ms <= e.actual_ms < e.rule_to_ms
            or len(e.source_sha256) != 64
            or any(c not in "0123456789abcdef" for c in e.source_sha256)
        ):
            raise ValueError("unresolved settlement evidence")
        mark, rate = number(e.reference), number(e.rate)
        if mark <= 0:
            raise ValueError("positive actual reference required")
        history = positions.get(e.symbol, [])
        if any(t == e.actual_ms for t, _ in history):
            raise ValueError("same-time position sequence is unknown")
        before = [(t, number(q)) for t, q in history if t < e.actual_ms]
        if not before:
            raise ValueError("missing pre-event position is not zero")
        time_seen = {}
        for t, q in before:
            if t in time_seen and time_seen[t] != q:
                raise ValueError("conflicting position history")
            time_seen[t] = q
        quantity = max(before, key=lambda row: row[0])[1]
        result.append(
            {
                "event_id": e.event_id,
                "symbol": e.symbol,
                "kind": e.kind,
                "currency": e.currency,
                "quantity": str(quantity),
                "cashflow": str(-quantity * mark * rate),
            }
        )
    return result
