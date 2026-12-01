"""Transactional research-only integration through the unchanged XP risk/OMS/ledger."""

from copy import deepcopy
import math

import numpy as np

from ..provenance import canonical, digest
from ..cross_asset.xpr.allocation import ResearchEngine, allocate
from ..cross_asset.xpr.risk import RiskForecast, covariance
from .capabilities import Registry, ForecastPacket, default_registry, DOMAINS


class Pipeline:
    def __init__(
        self, symbols, *, registry=None, policy="cash", fixture=False, cost_multiplier=1
    ):
        if policy not in {"cash", "fixed_reference"} or (
            policy == "fixed_reference" and not fixture
        ):
            raise ValueError(
                "only cash default or explicitly synthetic reference policy"
            )
        self.registry = registry or default_registry()
        self.policy = policy
        self.fixture = fixture
        self.engine = ResearchEngine(symbols, cost_multiplier=cost_multiplier)
        self.events = []
        self.identities = {}
        self.forecasts = {}
        self.features = {}
        self.outcomes = {}
        self.disabled = set()
        self.halted = False
        self.last_ms = -1
        self.metrics = {
            "optional_rejections": 0,
            "risk_rejections": 0,
            "decisions": 0,
            "fills": 0,
            "outcomes": 0,
            "deadline_misses": 0,
        }
        self.store_hash = None

    def _process(self, event):
        kind = event["kind"]
        t = event["known_ms"]
        body = event.get("payload", {})
        identity = event["namespace"] + ":" + event["id"]
        if not isinstance(t, int) or t < self.last_ms:
            raise ValueError("out-of-order committed event")
        result = {}
        if kind == "forecast":
            try:
                packet = ForecastPacket(
                    **{**body, "forecast": RiskForecast(**body["forecast"])}
                )
                f = packet.validate(
                    self.registry, t, self.engine.account.symbols, self.fixture
                )
                if packet.capability in self.disabled:
                    raise ValueError("capability rolled back")
                if packet.feature_record_id is not None:
                    feature = self.features.get(packet.feature_record_id)
                    if (
                        feature is None
                        or feature["capability"] != packet.capability
                        or digest(feature) != f.feature_hash
                        or feature["source_hash"] != f.source_hash
                    ):
                        raise ValueError("missing or mismatched feature mapping")
                self.forecasts[identity] = packet
                result = {
                    "accepted": True,
                    "target": f.target,
                    "capability": packet.capability,
                }
            except (ValueError, TypeError, KeyError) as exc:
                self.metrics["optional_rejections"] += 1
                result = {"accepted": False, "reason": str(exc)}
        elif kind == "feature":
            cap = self.registry.entries.get(body.get("capability"))
            if (
                cap is None
                or body.get("registry_hash") != self.registry.fingerprint
                or not body.get("source_hash")
                or len(body["source_hash"]) != 64
                or not body.get("permission")
                or not body.get("event_ms", t) <= body.get("available_ms", t) < t
                or not isinstance(body.get("value"), (float, int))
                or not math.isfinite(body["value"])
                or not body.get("units")
                or t - body.get("event_ms", t) > body.get("max_age_ms", -1)
            ):
                self.metrics["optional_rejections"] += 1
                result = {
                    "accepted": False,
                    "reason": "invalid optional feature provenance/clock/value",
                }
            else:
                self.features[identity] = deepcopy(body)
                result = {"accepted": True, "context_only": True}
        elif kind == "decision":
            self.metrics["decisions"] += 1
            if self.halted or self.engine.account.halted:
                result = {"approved": False, "reasons": ["halted; no new risk"]}
            elif body.get("deadline_ms", t) < t:
                self.metrics["deadline_misses"] += 1
                result = {"approved": False, "reasons": ["decision deadline missed"]}
            elif self.policy == "cash":
                result = {
                    "approved": False,
                    "reasons": ["no enabled directional edge; abstain"],
                    "weights": {s: 0.0 for s in self.engine.account.symbols},
                }
            else:
                result = self._reference_decision(identity, t, body)
            if not result.get("approved"):
                self.metrics["risk_rejections"] += 1
        elif kind == "outcome":
            forecast_id = body["forecast_id"]
            packet = self.forecasts.get(forecast_id)
            if packet is None or forecast_id in self.outcomes:
                raise ValueError("missing forecast or duplicate scored outcome")
            f = packet.forecast
            y = body["value"]
            if (
                not f.origin_ms + f.horizon_ms + 300000 < t
                or not body["available_ms"] <= t
                or not math.isfinite(y)
                or y < 0
                or f.variance is None
            ):
                raise ValueError("immature/unavailable/invalid outcome")
            result = {
                "forecast_id": forecast_id,
                "loss": math.log(f.variance) + y / f.variance,
                "value": y,
            }
            self.outcomes[forecast_id] = result
            self.metrics["outcomes"] += 1
        elif kind == "rollback":
            names = set(body["disable_capabilities"])
            if not names.issubset(self.registry.entries):
                raise ValueError("unknown rollback capability")
            self.disabled.update(names)
            result = {"disabled": sorted(names), "account_preserved": True}
        else:
            if self.halted:
                raise ValueError("halted; explicit recovery required")
            command = {**body, "id": identity, "kind": kind, "known_ms": t}
            result = self.engine.act(command)
            if isinstance(result, dict) and result.get("fill"):
                self.metrics["fills"] += 1
        self.engine.account.reconcile()
        self.last_ms = t
        return result

    def _reference_decision(self, identity, t, body):
        symbols = list(self.engine.account.symbols)
        selected = []
        for s in symbols:
            choices = [
                p
                for p in self.forecasts.values()
                if p.capability == body.get("variance_capability", "price_ewma")
                and p.capability not in self.disabled
                and p.forecast.instrument_id == s
                and p.forecast.eligible(t)
            ]
            if len(choices) != 1:
                return {
                    "approved": False,
                    "reasons": ["missing/ambiguous/stale variance:" + s],
                }
            selected.append(choices[0].forecast.variance)
        try:
            if (
                body["correlation_available_ms"] >= t
                or body["correlation_maturity_ms"] >= t
                or len(body["correlation_source_hash"]) != 64
            ):
                raise ValueError("unavailable joint risk")
            sigma = covariance(selected, body["correlation"])
            signs = np.array(
                [1 if i % 2 == 0 else -1 for i in range(len(symbols))], float
            )
            weights = allocate(signs, selected, sigma)
            if weights is None or not np.isfinite(weights).all():
                raise ValueError("invalid allocator result")
            result = self.engine.propose_weights(
                identity, t, dict(zip(symbols, weights.tolist()))
            )
            return {
                **result,
                "weights": dict(zip(symbols, weights.tolist())),
                "forecast_portfolio_variance": float(weights @ sigma @ weights),
                "label": "synthetic fixed-direction inverse-volatility reference; not ERC or alpha",
            }
        except (ValueError, KeyError, TypeError) as exc:
            return {"approved": False, "reasons": [str(exc)]}

    def apply(self, event, store=None, interrupt=False):
        if (
            not isinstance(event.get("namespace"), str)
            or not event["namespace"]
            or ":" in event["namespace"]
            or not isinstance(event.get("id"), str)
            or not event["id"]
        ):
            raise ValueError(
                "nonempty identity and colon-free source namespace required"
            )
        identity = (event["namespace"], event["id"])
        fingerprint = digest(event)
        if identity in self.identities:
            if self.identities[identity] != fingerprint:
                raise ValueError("conflicting committed identity")
            return False
        if len(self.events) >= 10000:
            raise BufferError(
                "bounded local journal full; archive/rotate only under explicit procedure"
            )
        trial = deepcopy(self)
        result = trial._process(event)
        previous = trial.events[-1]["hash"] if trial.events else "0" * 64
        record = {"event": deepcopy(event), "result": result, "previous": previous}
        record["hash"] = digest(record)
        trial.events.append(record)
        trial.identities[identity] = fingerprint
        if store is not None:
            trial.store_hash = store.write(
                trial.checkpoint(), self.store_hash, interrupt
            )
        self.__dict__.update(trial.__dict__)
        return result

    def masks(self, t):
        result = {}
        for domain in DOMAINS:
            caps = [c for c in self.registry.entries.values() if c.domain == domain]
            active = [
                c
                for c in caps
                if c.enabled_for_research and c.identifier not in self.disabled
            ]
            eligible = [
                p
                for p in self.forecasts.values()
                if p.capability in {c.identifier for c in active}
                and p.forecast.eligible(t)
            ]
            result[domain] = {
                "enabled": bool(active),
                "eligible_forecasts": len(eligible),
                "reason": None
                if eligible
                else "disabled, missing or stale; no zero substitution",
            }
        return result

    def checkpoint(self):
        return {
            "schema": 1,
            "registry": self.registry.state(),
            "policy": self.policy,
            "fixture": self.fixture,
            "symbols": list(self.engine.account.symbols),
            "cost_multiplier": self.engine.cost_multiplier,
            "events": deepcopy(self.events),
            "engine": self.engine.checkpoint(),
            "metrics": dict(self.metrics),
            "disabled": sorted(self.disabled),
            "halted": self.halted,
        }

    @classmethod
    def restore(cls, state):
        if state.get("schema") != 1:
            raise ValueError("unsupported deployment schema; no implicit migration")
        obj = cls(
            state["symbols"],
            registry=Registry.restore(state["registry"]),
            policy=state["policy"],
            fixture=state["fixture"],
            cost_multiplier=state["cost_multiplier"],
        )
        for row in state["events"]:
            obj.apply(row["event"])
            if canonical(obj.events[-1]) != canonical(row):
                raise ValueError("tampered runtime journal")
        if canonical(obj.checkpoint()) != canonical(state):
            raise ValueError("runtime checkpoint mismatch")
        return obj

    @classmethod
    def from_store(cls, store):
        row = store.read()
        if row is None:
            raise ValueError("missing durable checkpoint")
        obj = cls.restore(row["state"])
        obj.store_hash = row["hash"]
        return obj
