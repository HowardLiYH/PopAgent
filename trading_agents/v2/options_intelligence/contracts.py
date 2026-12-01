"""Explicit option identity, units and independently observed availability clocks."""

from dataclasses import dataclass
import math


def timestamp_ms(value, unit):
    if unit not in {"s", "ms"} or not math.isfinite(float(value)):
        raise ValueError("explicit finite timestamp unit required")
    result = float(value) * (1000 if unit == "s" else 1)
    if result != int(result) or result <= 0:
        raise ValueError("invalid timestamp precision")
    return int(result)


def iv_decimal(value, unit):
    if unit not in {"percent", "decimal"}:
        raise ValueError("index points are not a verified IV convention")
    result = float(value) / (100 if unit == "percent" else 1)
    if not math.isfinite(result) or result < 0:
        raise ValueError("invalid implied volatility")
    return result


@dataclass(frozen=True)
class InformationClock:
    event_ms: int
    published_ms: int | None
    received_ms: int
    processed_ms: int
    modeled_available_ms: int | None = None
    rule_version: str = "unknown"

    def __post_init__(self):
        if (
            self.event_ms <= 0
            or self.received_ms < self.event_ms
            or self.processed_ms < self.received_ms
        ):
            raise ValueError("invalid event/receipt/processing chronology")
        if (
            self.published_ms is not None
            and not self.event_ms <= self.published_ms <= self.received_ms
        ):
            raise ValueError("invalid publication chronology")
        if (
            self.modeled_available_ms is not None
            and self.modeled_available_ms < self.event_ms
        ):
            raise ValueError("modeled availability precedes economic event")

    def available(self, mode="observed"):
        if mode == "observed":
            return max(self.received_ms, self.processed_ms, self.published_ms or 0)
        if mode != "retrospective_modeled" or self.modeled_available_ms is None:
            raise ValueError("explicit modeled clock required")
        return self.modeled_available_ms

    def eligible(self, decision_ms, max_age_ms, mode="observed"):
        return (
            self.available(mode) < decision_ms
            and 0 <= decision_ms - self.event_ms <= max_age_ms
        )


@dataclass(frozen=True)
class OptionInstrument:
    venue: str
    namespace: str
    native_id: str
    underlying: str
    side: str
    expiry_ms: int
    strike: float
    exercise: str
    settlement: str
    premium_currency: str
    quote_currency: str
    premium_unit: str
    multiplier: float | None
    linear_greeks_verified: bool
    source_hash: str
    metadata_version: str

    def __post_init__(self):
        if not all(
            [
                self.venue,
                self.namespace,
                self.native_id,
                self.underlying,
                self.metadata_version,
            ]
        ):
            raise ValueError("namespaced identity/version required")
        if (
            self.side not in {"call", "put"}
            or self.expiry_ms <= 0
            or not math.isfinite(self.strike)
            or self.strike <= 0
        ):
            raise ValueError("invalid option identity")
        if self.exercise not in {
            "European",
            "American",
            "unknown",
        } or self.settlement not in {"cash", "physical", "inverse", "unknown"}:
            raise ValueError("unsupported contract convention")
        if self.premium_unit not in {"quote", "underlying"}:
            raise ValueError("unknown premium unit")
        if self.multiplier is not None and (
            not math.isfinite(self.multiplier) or self.multiplier <= 0
        ):
            raise ValueError("invalid multiplier")
        if len(self.source_hash) != 64 or any(
            c not in "0123456789abcdef" for c in self.source_hash
        ):
            raise ValueError("source hash required")

    @property
    def key(self):
        return self.venue, self.namespace, self.native_id, self.metadata_version


@dataclass(frozen=True)
class OptionQuote:
    instrument: OptionInstrument
    clock: InformationClock
    bid: float | None
    ask: float | None
    mark: float | None
    implied_vol: float | None
    delta: float | None
    gamma: float | None
    underlying_price: float | None
    underlying_source: str
    greek_basis: str
    revision: str
    chain_complete: bool = False

    def __post_init__(self):
        values = [self.bid, self.ask, self.mark, self.implied_vol, self.gamma]
        if any(x is not None and (not math.isfinite(x) or x < 0) for x in values):
            raise ValueError("invalid quote or long-option gamma")
        if self.bid is not None and self.ask is not None and self.bid > self.ask:
            raise ValueError("crossed bid/ask")
        if self.clock.event_ms >= self.instrument.expiry_ms:
            raise ValueError("expired quote")
        if self.delta is not None and (
            not math.isfinite(self.delta) or not -1 <= self.delta <= 1
        ):
            raise ValueError("invalid normalized delta")
        if self.underlying_price is not None and (
            not math.isfinite(self.underlying_price) or self.underlying_price <= 0
        ):
            raise ValueError("invalid underlying reference")

    def premium_in_quote(self, value):
        if not math.isfinite(value) or value < 0:
            raise ValueError("invalid premium")
        if self.instrument.premium_unit == "quote":
            return value
        if self.underlying_price is None or not self.underlying_source:
            raise ValueError("contemporaneous conversion reference missing")
        return value * self.underlying_price


@dataclass(frozen=True)
class OpenInterest:
    quantity: float | None
    unit: str
    clock: InformationClock
    revision: str

    def __post_init__(self):
        if self.unit not in {"contracts", "underlying", "unknown"}:
            raise ValueError("invalid OI unit")
        if self.quantity is not None and (
            not math.isfinite(self.quantity) or self.quantity < 0
        ):
            raise ValueError("invalid OI; missing is not zero")


class RevisionStore:
    """Never overwrite an old disclosure or resolve conflicting revisions by arrival order."""

    def __init__(self):
        self.records = {}

    def append(self, key, revision, record):
        identity = (key, revision)
        if identity in self.records:
            if self.records[identity] != record:
                raise ValueError("conflicting source revision")
            return False
        self.records[identity] = record
        return True
