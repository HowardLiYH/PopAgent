"""Resolve individual metadata facts without backdating current specifications."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Fact:
    field: str
    value: object
    assets: tuple[str, ...]
    family: str
    effective_from_ms: int
    effective_to_ms: int | None
    published_ms: int | None
    received_ms: int
    source_hash: str
    source_url: str
    support: str = "primary_dated"

    def __post_init__(self):
        if (
            not self.field
            or not self.assets
            or self.family not in {"all", "daily", "quarterly", "unknown"}
        ):
            raise ValueError("explicit fact scope required")
        if type(self.effective_from_ms) is not int or type(self.received_ms) is not int:
            raise ValueError("integer clocks required")
        if (
            self.effective_to_ms is not None
            and self.effective_to_ms <= self.effective_from_ms
        ):
            raise ValueError("empty rule interval")
        if self.published_ms is not None and self.published_ms > self.received_ms:
            raise ValueError("publication after receipt")
        if (
            len(self.source_hash) != 64
            or any(c not in "0123456789abcdef" for c in self.source_hash)
            or not self.source_url.startswith("https://")
        ):
            raise ValueError("primary source provenance required")
        if self.support not in {"primary_dated", "current_example", "unverified"}:
            raise ValueError("unknown evidence support")


def resolve(facts, field, asset, family, economic_ms, decision_ms, *, mode):
    if mode not in {"observed", "retrospective_documented"}:
        raise ValueError("explicit chronology mode required")
    selected = []
    for fact in facts:
        if (
            fact.field != field
            or asset not in fact.assets
            or fact.family not in {"all", family}
        ):
            continue
        if fact.support != "primary_dated" or fact.published_ms is None:
            continue
        if not fact.effective_from_ms <= economic_ms or (
            fact.effective_to_ms is not None and economic_ms >= fact.effective_to_ms
        ):
            continue
        # Retrospective mode still requires a document published by the economic event.
        available = (
            max(fact.published_ms, fact.received_ms)
            if mode == "observed"
            else fact.published_ms
        )
        if available >= decision_ms or fact.published_ms > economic_ms:
            continue
        selected.append(fact)
    if not selected:
        return {"status": "unresolved", "value": None, "sources": []}
    if any(f.value != selected[0].value for f in selected[1:]):
        return {
            "status": "conflict",
            "value": None,
            "sources": sorted({f.source_hash for f in selected}),
        }
    return {
        "status": "documented_retrospective"
        if mode == "retrospective_documented"
        else "observed_available",
        "value": selected[0].value,
        "sources": sorted({f.source_hash for f in selected}),
    }


def quote_quality(row):
    """Arithmetic quality only; not a financial/model/source eligibility pass."""
    flags = []

    def finite(name):
        x = row.get(name)
        return x is not None and isinstance(x, (int, float)) and math.isfinite(x)

    for field in (
        "best_bid_price",
        "best_ask_price",
        "mark_price",
        "mark_iv",
        "gamma",
        "openinterest_contracts",
    ):
        if not finite(field):
            flags.append("missing_or_nonfinite:" + field)
        elif row[field] < 0:
            flags.append("negative:" + field)
    if (
        finite("best_bid_price")
        and finite("best_ask_price")
        and row["best_bid_price"] > row["best_ask_price"]
    ):
        flags.append("crossed_quote")
    delta = row.get("delta")
    if not finite("delta") or not -1 <= delta <= 1:
        flags.append("invalid_delta")
    elif (row["side"] == "call" and delta < 0) or (row["side"] == "put" and delta > 0):
        flags.append("delta_side_mismatch")
    return sorted(flags)
