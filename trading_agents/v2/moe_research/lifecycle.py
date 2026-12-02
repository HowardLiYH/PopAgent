"""Typed domain extension and observed-only delayed outcomes; no automatic learning."""

from dataclasses import asdict, dataclass
from copy import deepcopy
import math

from ..provenance import digest
from ..full_pipeline.capabilities import DOMAINS, DAY


@dataclass(frozen=True)
class SpecialistContract:
    identifier: str
    domain: str
    feature_names: tuple[str, ...]
    target: str = "trade_log_rv_24h"
    units: str = "log_return_squared"
    horizon_ms: int = DAY

    def __post_init__(self):
        if (
            self.domain not in (*DOMAINS, "funding")
            or not self.identifier
            or not self.feature_names
        ):
            raise ValueError("explicit specialist domain and features required")
        if (self.target, self.units, self.horizon_ms) != (
            "trade_log_rv_24h",
            "log_return_squared",
            DAY,
        ):
            raise ValueError(
                "incompatible correction target; route through separate typed output"
            )


@dataclass(frozen=True)
class DomainObservation:
    domain: str
    values: tuple[float, ...] | None
    event_ms: int
    available_ms: int
    source_hash: str
    reason: str | None = None

    def eligible(self, origin):
        return (
            self.values is not None
            and all(math.isfinite(x) for x in self.values)
            and self.event_ms <= self.available_ms < origin
            and len(self.source_hash) == 64
            and self.reason is None
        )


class MatureFeedback:
    """Immutable forecast observations; future learning can consume the mature rows.

    Scores of inactive heads never exist. A mature record is training eligibility,
    not authority to update a frozen experiment or an unbiased counterfactual.
    """

    def __init__(self):
        self.pending, self.observed = {}, {}

    def register(self, identity, origin, maturity, inference, checkpoint, feature_hash):
        if identity in self.pending or identity in self.observed:
            raise ValueError("duplicate forecast identity")
        if maturity <= origin or len(checkpoint) != 64 or len(feature_hash) != 64:
            raise ValueError("invalid forecast lineage")
        if inference["variance"] is None:
            raise ValueError("abstention cannot be scored")
        executed = {str(i) for i in inference["actual"]}
        if not set(inference["head_forecasts"]).issubset(executed):
            raise ValueError("fabricated unevaluated head prediction")
        self.pending[identity] = deepcopy(
            dict(
                origin=origin,
                maturity=maturity,
                inference=inference,
                checkpoint=checkpoint,
                feature_hash=feature_hash,
            )
        )

    def release(self, identity, value, known_ms, available_ms):
        if identity in self.observed:
            previous = self.observed[identity]
            if value != previous["value"] or available_ms != previous["available_ms"]:
                raise ValueError("conflicting repeated outcome")
            return deepcopy(previous)
        item = self.pending[identity]
        if (
            not item["maturity"] < known_ms
            or not item["maturity"] <= available_ms <= known_ms
        ):
            raise ValueError("immature or unavailable outcome")
        if not math.isfinite(value) or value < 0:
            raise ValueError("invalid variance outcome")

        def loss(v):
            return math.log(v) + value / v

        inference = item["inference"]
        result = dict(
            identity=identity,
            origin=item["origin"],
            maturity=item["maturity"],
            value=value,
            known_ms=known_ms,
            available_ms=available_ms,
            checkpoint=item["checkpoint"],
            feature_hash=item["feature_hash"],
            mixture_loss=loss(inference["variance"]),
            observed_head_losses={
                k: loss(v) for k, v in inference["head_forecasts"].items()
            },
            inactive_feedback="unobserved",
            update_applied=False,
        )
        self.observed[identity] = result
        del self.pending[identity]
        return deepcopy(result)

    def training_records(self, cutoff):
        return [
            deepcopy(r)
            for r in self.observed.values()
            if r["maturity"] < cutoff and r["available_ms"] < cutoff
        ]

    def state(self):
        return deepcopy(
            dict(version="mr-feedback-1", pending=self.pending, observed=self.observed)
        )

    @classmethod
    def restore(cls, state):
        if state["version"] != "mr-feedback-1" or set(state["pending"]) & set(
            state["observed"]
        ):
            raise ValueError("invalid feedback checkpoint")
        obj = cls()
        obj.pending, obj.observed = (
            deepcopy(state["pending"]),
            deepcopy(state["observed"]),
        )
        return obj


def domain_manifest():
    return {
        domain: asdict(
            SpecialistContract(domain + "_extension", domain, ("versioned_feature",))
        )
        for domain in (*DOMAINS, "funding")
    }


def forecast_identity(symbol, origin, checkpoint):
    return digest(dict(symbol=symbol, origin=int(origin), checkpoint=checkpoint))
