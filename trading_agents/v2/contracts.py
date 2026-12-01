"""Immutable boundary contracts; all timestamps are UTC Unix milliseconds.

Decimal fields accept exchange strings or Decimal, never binary floats. Nested
models and tuples avoid the mutable-dictionary loophole in frozen models.
"""

from decimal import Decimal, InvalidOperation
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator


def exact_decimal(value):
    if not isinstance(value, (str, Decimal)):
        raise ValueError("exact decimal string or Decimal required")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("invalid decimal") from exc
    if not number.is_finite():
        raise ValueError("finite decimal required")
    return number


Exact = Annotated[Decimal, BeforeValidator(exact_decimal)]
Positive = Annotated[Exact, Field(gt=0)]
Nonnegative = Annotated[Exact, Field(ge=0)]
Millis = Annotated[int, Field(strict=True, ge=0)]
Name = Annotated[str, Field(min_length=1, max_length=200)]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Finite = Annotated[float, Field(allow_inf_nan=False)]
Probability = Annotated[Finite, Field(ge=0, le=1)]


class Contract(BaseModel):
    model_config = ConfigDict(
        frozen=True,
        strict=True,
        extra="forbid",
        validate_default=True,
        revalidate_instances="always",
        allow_inf_nan=False,
    )


class InstrumentKey(Contract):
    venue: Name
    market: Literal["linear_perpetual", "option", "synthetic"]
    instrument_id: Name
    underlying: Name
    quote_currency: Name
    settlement_currency: Name


class InstrumentMetadata(Contract):
    instrument: InstrumentKey
    version: Name
    effective_ms: Millis
    available_ms: Millis
    tick_size: Positive
    quantity_step: Positive
    min_quantity: Positive
    min_notional: Nonnegative
    max_leverage: Annotated[int, Field(ge=1, strict=True)]
    maintenance_fraction: Probability
    provenance: Name


class EventClock(Contract):
    event_ms: Millis
    available_ms: Millis
    received_ms: Millis
    availability_basis: Literal["observed", "estimated", "synthetic"]

    @model_validator(mode="after")
    def chronological(self):
        if self.available_ms < self.event_ms or self.received_ms < self.available_ms:
            raise ValueError("require event <= availability <= receipt")
        return self

    @property
    def known_ms(self):
        return self.received_ms


class BookLevel(Contract):
    price: Positive
    quantity_base: Positive


class BookSnapshot(Contract):
    kind: Literal["book"] = "book"
    bids: tuple[BookLevel, ...]
    asks: tuple[BookLevel, ...]

    @model_validator(mode="after")
    def valid_book(self):
        bids, asks = [x.price for x in self.bids], [x.price for x in self.asks]
        if not bids or not asks or bids != sorted(set(bids), reverse=True):
            raise ValueError("nonempty strictly descending bids required")
        if asks != sorted(set(asks)) or bids[0] >= asks[0]:
            raise ValueError("ordered, uncrossed book required")
        return self


class Trade(Contract):
    kind: Literal["trade"] = "trade"
    trade_id: Name
    side: Literal["BUY", "SELL"]
    price: Positive
    quantity_base: Positive


class PerpContext(Contract):
    kind: Literal["context"] = "context"
    mark_price: Positive
    oracle_price: Positive | None = None
    open_interest_base: Nonnegative | None = None
    predicted_funding_rate: Exact | None = None


class PositionSnapshot(Contract):
    kind: Literal["position_snapshot"] = "position_snapshot"
    aggregate_long_base: Nonnegative
    aggregate_short_base: Nonnegative
    coverage_fraction: Probability
    liquidation_estimate: Positive | None = None


class OptionQuote(Contract):
    kind: Literal["option_quote"] = "option_quote"
    strike: Positive
    expiry_ms: Millis
    option_type: Literal["call", "put"]
    bid: Nonnegative
    ask: Positive
    implied_volatility_decimal: Nonnegative | None = None
    delta_base_per_contract: Exact | None = None

    @model_validator(mode="after")
    def spread(self):
        if self.bid > self.ask:
            raise ValueError("crossed option quote")
        return self


class FundingEvent(Contract):
    kind: Literal["funding"] = "funding"
    settlement_id: Name
    rate: Exact
    reference_price: Positive
    reference_kind: Literal["oracle", "mark", "synthetic"]
    interval_seconds: Annotated[int, Field(gt=0, strict=True)]


Payload = Annotated[
    Trade | BookSnapshot | PerpContext | PositionSnapshot | OptionQuote | FundingEvent,
    Field(discriminator="kind"),
]


class MarketEvent(Contract):
    event_id: Name
    instrument: InstrumentKey
    clock: EventClock
    source: Name
    schema_version: Literal["2.2.1"] = "2.2.1"
    metadata_version: Name
    payload: Payload
    quality_flags: tuple[Name, ...] = ()


class Distribution(Contract):
    family: Literal["point", "normal", "bernoulli"]
    mean: Finite
    scale: Annotated[Finite, Field(ge=0)] = 0.0

    @model_validator(mode="after")
    def parameters(self):
        if self.family == "bernoulli" and not 0 <= self.mean <= 1:
            raise ValueError("probability outside [0,1]")
        if self.family == "normal" and self.scale <= 0:
            raise ValueError("normal distribution requires positive scale")
        if self.family != "normal" and self.scale != 0:
            raise ValueError("scale applies only to normal distribution")
        return self


class Forecast(Contract):
    forecast_id: Name
    expert_id: Name
    expert_version: Name
    instrument: InstrumentKey
    asof_ms: Millis
    produced_ms: Millis
    target_id: Name
    horizon_seconds: Annotated[int, Field(gt=0, strict=True)]
    units: Literal["simple_return", "probability"]
    distribution: Distribution
    uncertainty: Annotated[Finite, Field(ge=0)]
    feature_snapshot_id: Name
    data_coverage: Probability
    valid_until_ms: Millis

    @model_validator(mode="after")
    def valid_forecast(self):
        if not self.asof_ms <= self.produced_ms <= self.valid_until_ms:
            raise ValueError("forecast chronology invalid")
        if self.produced_ms >= self.asof_ms + self.horizon_seconds * 1000:
            raise ValueError("forecast produced after target horizon ended")
        probability = self.units == "probability"
        if probability != (self.distribution.family == "bernoulli"):
            raise ValueError("distribution and target units disagree")
        return self


class Outcome(Contract):
    outcome_id: Name
    instrument: InstrumentKey
    target_id: Name
    horizon_seconds: Annotated[int, Field(gt=0, strict=True)]
    start_ms: Millis
    end_ms: Millis
    available_ms: Millis
    value: Finite
    source_event_ids: tuple[Name, ...]

    @model_validator(mode="after")
    def maturity(self):
        if self.end_ms - self.start_ms != self.horizon_seconds * 1000:
            raise ValueError("outcome horizon mismatch")
        if self.available_ms < self.end_ms or not self.source_event_ids:
            raise ValueError("immature or untraceable outcome")
        return self


class PortfolioTarget(Contract):
    decision_id: Name
    asof_ms: Millis
    instrument: InstrumentKey
    target_quantity_base: Exact
    target_notional_usd: Exact
    target_weight: Finite
    leverage_setting: Annotated[int, Field(gt=0, strict=True)]
    margin_mode: Literal["cross", "isolated"]
    forecast_ids: tuple[Name, ...]
    risk_snapshot_id: Name


class OrderIntent(Contract):
    intent_id: Name
    decision_id: Name
    instrument: InstrumentKey
    created_ms: Millis
    side: Literal["BUY", "SELL"]
    quantity_base: Positive
    limit_price: Positive | None
    time_in_force: Literal["IOC", "GTC"]
    reduce_only: bool
    expires_ms: Millis

    @model_validator(mode="after")
    def expiry(self):
        if self.expires_ms <= self.created_ms:
            raise ValueError("order already expired")
        return self


class Fill(Contract):
    fill_id: Name
    intent_id: Name
    instrument: InstrumentKey
    time_ms: Millis
    side: Literal["BUY", "SELL"]
    quantity_base: Positive
    price: Positive
    fee_settlement: Nonnegative


class PositionState(Contract):
    instrument: InstrumentKey
    quantity_base: Exact
    entry_price: Nonnegative
    realized_pnl: Exact
    unrealized_pnl: Exact
    margin_reserved: Nonnegative


class AccountState(Contract):
    snapshot_id: Name
    asof_ms: Millis
    settlement_currency: Name
    collateral: Exact
    equity: Exact
    fees_paid: Nonnegative
    funding_pnl: Exact
    external_flows: Exact
    positions: tuple[PositionState, ...]


class RiskDecision(Contract):
    max_gross_fraction: Probability
    target_sha256: Digest
    decision_id: Name
    asof_ms: Millis
    approved: bool
    reasons: tuple[Name, ...]
    account_snapshot_id: Name
    target_id: Name


class ExpertEvidence(Contract):
    evidence_id: Name
    forecast_id: Name
    outcome_id: Name
    expert_id: Name
    target_id: Name
    scored_ms: Millis
    loss: Annotated[Finite, Field(ge=0)]
    loss_name: Literal["squared_error", "absolute_error", "brier"]
