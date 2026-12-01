"""Versioned, target-specific capability admission, independent of promotion."""

from dataclasses import asdict, dataclass
import math

from ..provenance import digest
from ..cross_asset.xpr.risk import RiskForecast

DOMAINS = (
    "price",
    "positioning",
    "microstructure",
    "liquidation",
    "options",
    "cross_market",
)
DAY = 86400000


@dataclass(frozen=True)
class Capability:
    identifier: str
    domain: str
    status: str
    source_status: str
    target: str
    units: str
    horizon_ms: int
    model_version: str
    checkpoint: str
    coverage: str
    evidence: tuple[str, ...]
    measured_cost_seconds: float | None
    owner: str
    rollback: str
    enabled_for_research: bool = False
    promoted: bool = False

    def __post_init__(self):
        if (
            self.domain not in DOMAINS
            or not self.identifier
            or not self.owner
            or not self.rollback
        ):
            raise ValueError("invalid capability identity/ownership")
        if self.status not in {
            "candidate",
            "validated",
            "deferred",
            "rejected",
            "enabled_for_research",
        }:
            raise ValueError("unknown capability status")
        if self.enabled_for_research and (
            self.status not in {"validated", "enabled_for_research"}
            or self.source_status not in {"eligible_research", "synthetic_fixture"}
            or not self.evidence
        ):
            raise ValueError("unsupported capability enablement")
        if self.promoted:
            raise ValueError("no promoted model in this release")
        if (
            self.horizon_ms <= 0
            or not self.model_version
            or not self.target
            or not self.units
            or len(self.checkpoint) != 64
        ):
            raise ValueError("missing target/version contract")
        if self.measured_cost_seconds is not None and (
            not math.isfinite(self.measured_cost_seconds)
            or self.measured_cost_seconds < 0
        ):
            raise ValueError("invalid measured cost")


class Registry:
    def __init__(self, version, capabilities):
        self.version = version
        self.entries = {c.identifier: c for c in capabilities}
        if (
            not version
            or len(self.entries) != len(capabilities)
            or {c.domain for c in capabilities} != set(DOMAINS)
        ):
            raise ValueError(
                "unique capabilities and six explicit domain dispositions required"
            )

    def state(self):
        return {
            "version": self.version,
            "capabilities": [asdict(self.entries[k]) for k in sorted(self.entries)],
        }

    @property
    def fingerprint(self):
        return digest(self.state())

    @classmethod
    def restore(cls, state):
        return cls(
            state["version"],
            [
                Capability(**{**r, "evidence": tuple(r["evidence"])})
                for r in state["capabilities"]
            ],
        )


@dataclass(frozen=True)
class ForecastPacket:
    capability: str
    registry_hash: str
    forecast: RiskForecast
    units: str = "log_return_squared"
    inference_seconds: float | None = None
    feature_record_id: str | None = None

    def validate(self, registry, known_ms, symbols, fixture=False):
        cap = registry.entries.get(self.capability)
        f = self.forecast
        if cap is None or self.registry_hash != registry.fingerprint:
            raise ValueError("unknown or conflicting registry version")
        if not cap.enabled_for_research or (
            cap.source_status == "synthetic_fixture" and not fixture
        ):
            raise ValueError("disabled capability")
        if (
            f.venue != "binance"
            or f.namespace != "um"
            or f.instrument_id not in symbols
        ):
            raise ValueError("unsupported venue/currency/instrument scope")
        if (cap.target, cap.units, cap.horizon_ms) != (
            f.target,
            self.units,
            f.horizon_ms,
        ):
            raise ValueError("incompatible target/units/horizon")
        if f.model != cap.model_version or f.fit_hash != cap.checkpoint:
            raise ValueError("unregistered model checkpoint")
        if (
            not f.feature_end_ms + 300000 < f.available_ms <= known_ms <= f.origin_ms
            or f.training_cutoff_ms > f.available_ms
        ):
            raise ValueError("unavailable forecast/feature/model clock")
        if self.inference_seconds is not None and (
            not math.isfinite(self.inference_seconds) or self.inference_seconds < 0
        ):
            raise ValueError("invalid measured inference cost")
        return f


def default_registry():
    values = []
    for domain in DOMAINS:
        enabled = domain == "price"
        status = (
            "enabled_for_research"
            if enabled
            else ("rejected" if domain in {"options", "positioning"} else "deferred")
        )
        values.append(
            Capability(
                identifier="price_ewma" if enabled else domain + "_unavailable",
                domain=domain,
                status=status,
                source_status="eligible_research" if enabled else "not_enabled",
                target="trade_log_rv_24h",
                units="log_return_squared",
                horizon_ms=DAY,
                model_version="ewma_0.94" if enabled else "none",
                checkpoint=digest({"model": "ewma_0.94"}) if enabled else "0" * 64,
                coverage="eligible causal native price window"
                if enabled
                else "see source readiness; no substituted zero",
                evidence=("xv-model-001",)
                if enabled
                else (
                    "full-o1-001"
                    if domain == "options"
                    else "full-flow-001"
                    if domain == "positioning"
                    else "source_readiness",
                ),
                measured_cost_seconds=None,
                owner="local research operator",
                rollback="disable capability and retain account/journal; no flatten",
                enabled_for_research=enabled,
            )
        )
    return Registry("full-research-v1", values)
