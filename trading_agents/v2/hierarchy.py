"""Predeclared structural hierarchy: shrunk local competence, slow domain gate."""

import numpy as np
from .contracts import Distribution, Forecast
from .learning import OnlineAggregator
from .provenance import digest
from .timing import compatible


class SlowContextual(OnlineAggregator):
    def __init__(self, n, context_dim=3, update_interval=4):
        super().__init__(n, "contextual", context_dim=context_dim)
        if type(update_interval) is not int or update_interval < 1:
            raise ValueError("positive update interval required")
        self.update_interval = update_interval
        self.accumulator = np.zeros_like(self.coefficients)
        self.updates = 0

    def update(self, key, outcome, now_ms):
        before = self.coefficients.copy()
        losses = super().update(key, outcome, now_ms)
        self.accumulator += self.coefficients - before
        self.coefficients = before
        self.updates += 1
        if self.updates % self.update_interval == 0:
            self.coefficients += self.accumulator / self.update_interval
            self.accumulator[:] = 0
        return losses


class HierarchicalAggregator:
    mode = "hierarchical"

    def __init__(self, domains, context_dim=3, shrinkage=0.2, domain_interval=4):
        self.domains = tuple(domains)
        self.names = tuple(sorted(set(domains)))
        self.n = len(domains)
        if len(self.names) < 2 or not 0 <= shrinkage <= 1:
            raise ValueError("two domains and valid shrinkage required")
        self.shrinkage = shrinkage
        self.indices = tuple(
            tuple(i for i, d in enumerate(domains) if d == name) for name in self.names
        )
        self.local = tuple(
            OnlineAggregator(len(indices), "fixed_share", context_dim=context_dim)
            for indices in self.indices
        )
        self.global_gate = SlowContextual(len(self.names), context_dim, domain_interval)
        self.pending = {}
        self.scored = set()

    def predict(self, key, forecasts, context, decision_ms):
        if key in self.pending or key in self.scored:
            raise ValueError("duplicate hierarchy prediction")
        if len(forecasts) != self.n:
            raise ValueError("expert registry mismatch")
        compatible(tuple(f for f in forecasts if f is not None), decision_ms)
        domain_forecasts = []
        local_weights = []
        for name, indices, gate in zip(self.names, self.indices, self.local):
            subset = tuple(forecasts[i] for i in indices)
            _, weights = gate.predict(key, subset, context, decision_ms)
            active = np.array([f is not None for f in subset])
            if active.any():
                weights = (
                    1 - self.shrinkage
                ) * weights + self.shrinkage * active / active.sum()
            values = np.array([f.distribution.mean if f else 0.0 for f in subset])
            mean = float(weights @ values)
            gate.pending[key]["weights"] = weights.copy()
            gate.pending[key]["prediction"] = mean
            local_weights.append(weights)
            if not active.any():
                domain_forecasts.append(None)
                continue
            template = next(f for f in subset if f is not None)
            domain_forecasts.append(
                Forecast.model_validate(
                    template.model_dump()
                    | {
                        "forecast_id": digest(
                            (
                                "domain",
                                name,
                                key,
                                tuple(f.forecast_id for f in subset if f),
                            )
                        ),
                        "expert_id": "domain-" + name,
                        "expert_version": "shrunk-domain-v1",
                        "distribution": Distribution(family="point", mean=mean),
                        "feature_snapshot_id": digest(
                            tuple(f.feature_snapshot_id for f in subset if f)
                        ),
                    }
                )
            )
        mean, domain_weights = self.global_gate.predict(
            key, tuple(domain_forecasts), context, decision_ms
        )
        effective = np.zeros(self.n)
        for b, indices, weights in zip(domain_weights, self.indices, local_weights):
            effective[list(indices)] = b * weights
        flat = float(
            sum(
                w * (f.distribution.mean if f else 0.0)
                for w, f in zip(effective, forecasts)
            )
        )
        if abs(mean - flat) > 1e-12:
            raise ArithmeticError("hierarchical/flat equivalence failed")
        self.pending[key] = {
            "forecasts": forecasts,
            "weights": effective.copy(),
            "prediction": mean,
            "domain_weights": domain_weights.copy(),
            "context": np.asarray(context).copy(),
        }
        return mean, effective.copy()

    def update(self, key, outcome, now_ms):
        if key in self.scored:
            raise ValueError("duplicate hierarchy outcome")
        if key not in self.pending or outcome.available_ms >= now_ms:
            raise ValueError("unknown or immature outcome")
        for f in self.pending[key]["forecasts"]:
            if f is not None and (
                f.instrument != outcome.instrument
                or f.asof_ms != outcome.start_ms
                or f.target_id != outcome.target_id
                or f.horizon_seconds != outcome.horizon_seconds
            ):
                raise ValueError("outcome identity mismatch")
        losses = np.zeros(self.n)
        for indices, gate in zip(self.indices, self.local):
            losses[list(indices)] = gate.update(key, outcome, now_ms)
        self.global_gate.update(key, outcome, now_ms)
        self.scored.add(key)
        del self.pending[key]
        return losses

    @property
    def parameter_count(self):
        return self.global_gate.coefficients.size + sum(g.n for g in self.local)
