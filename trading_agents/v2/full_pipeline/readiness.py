"""Independent coverage diagnostics; unknown settlement is never imputed to zero."""

from collections import defaultdict
from decimal import Decimal

HOUR = 3600000


def audit_settlements(records):
    identities, symbols = {}, defaultdict(list)
    for row in records:
        key = (row["symbol"], row["source_hash"], row["source_event_id"])
        if key in identities:
            if identities[key] != row:
                raise ValueError("conflicting settlement identity")
            continue
        if not Decimal(row["rate"]).is_finite():
            raise ValueError("invalid rate")
        identities[key] = row
        symbols[row["symbol"]].append(row)
    output = {}
    for symbol, values in sorted(symbols.items()):
        values.sort(key=lambda r: (r["effective_ms"], r["source_event_id"]))
        grouped = defaultdict(list)
        for row in values:
            grouped[row["effective_ms"] // HOUR].append(row)
        gaps = set()
        for left, right in zip(values, values[1:]):
            interval = left["interval_hours"]
            if interval and interval == right["interval_hours"]:
                a, b = left["effective_ms"] // HOUR, right["effective_ms"] // HOUR
                gaps.update(
                    t * HOUR for t in range(a + int(interval), b, int(interval))
                )
        output[symbol] = {
            "rows": len(values),
            "distinct_effective_instants": len({r["effective_ms"] for r in values}),
            "gap_slots_between_equal_documented_intervals": sorted(gaps),
            "same_hour_pairs": [
                [
                    {
                        "effective_ms": r["effective_ms"],
                        "source_event_id": r["source_event_id"],
                        "source_hash": r["source_hash"],
                        "receipt_ms": r["receipt_ms"],
                        "availability_basis": r["availability_basis"],
                        "classification": r["classification"],
                    }
                    for r in group
                ]
                for group in grouped.values()
                if len(group) > 1
            ],
            "missing_references": sum(r["reference"] is None for r in values),
            "unknown_types": sum(
                r["classification"] not in {"Regular", "Special"} for r in values
            ),
            "exceptional_completeness": "unverified; nominal grid is not an event inventory",
            "forecast_information_set": "actual retrospective receipt, not historical live arrival",
        }
    return output


def exact_accounting_blockers(*, coverage, rights, dated_rules, exceptional_inventory):
    blockers = []
    if not rights:
        blockers.append("use-specific settlement-reference permission unresolved")
    if coverage["missing_references"]:
        blockers.append("missing actual event settlement reference")
    if coverage["unknown_types"]:
        blockers.append("unknown ordinary/special event classification")
    if coverage["gap_slots_between_equal_documented_intervals"]:
        blockers.append("missing nominal funding slots; no zero imputation")
    if not dated_rules:
        blockers.append("dated instrument/account/fee/margin/session rules incomplete")
    if not exceptional_inventory:
        blockers.append("exceptional event inventory incomplete")
    return blockers
