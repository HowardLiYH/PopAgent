"""Experimental equivalent memory implementation; original remains unchanged.

Retains validation, evidence hashes and numerical learning updates. Removes an
unused normalization and small-array validation overhead. Not a promoted default.
"""

import math
import numpy as np
from .competence import CompetenceMemory, MemoryAggregator, context_bin
from .learning import normalize
from .timing import compatible
from .provenance import digest


class FastCompetenceMemory(CompetenceMemory):
    def validate(self, forecasts):
        if len(forecasts) != len(self.registry):
            raise ValueError("competence registry mismatch")
        for j, f in enumerate(forecasts):
            if f is not None and (
                (f.expert_id, f.expert_version) != self.registry[j]
                or (
                    f.instrument is not self.instrument
                    and f.instrument != self.instrument
                )
                or f.target_id != self.target_id
                or f.horizon_seconds != self.horizon
            ):
                raise ValueError("incompatible competence evidence/version")

    def observe(self, forecasts, context, losses, outcome, scored_ms):
        self.validate(forecasts)
        bucket = context_bin(context)
        if type(scored_ms) is not int or not outcome.available_ms < scored_ms:
            raise ValueError("competence outcome not mature")
        losses = np.asarray(losses, dtype=float)
        if losses.shape != (len(forecasts),) or not all(
            math.isfinite(v) and 0 <= v <= 1 for v in losses
        ):
            raise ValueError("bounded finite competence loss required")
        for f in forecasts:
            if f is not None and (
                (f.forecast_id, outcome.outcome_id) in self.seen
                or (
                    f.instrument is not outcome.instrument
                    and f.instrument != outcome.instrument
                )
                or f.asof_ms != outcome.start_ms
                or f.target_id != outcome.target_id
                or f.horizon_seconds != outcome.horizon_seconds
            ):
                raise ValueError("duplicate or mismatched competence evidence")
        for j, f in enumerate(forecasts):
            if f is not None:
                error = max(
                    min((f.distribution.mean - outcome.value) / 0.02, 1.0), -1.0
                )
                if not abs(float(losses[j]) - error * error) <= 1e-12:
                    raise ValueError("competence loss differs from forecast/outcome")
        for j, f in enumerate(forecasts):
            if f is None:
                continue
            loss = float(losses[j])
            if not np.isfinite(loss) or not 0 <= loss <= 1:
                raise ValueError("bounded finite competence loss required")
            for key in (self.key(j, None), self.key(j, bucket)):
                old = self.stats.get(
                    key,
                    {
                        "mass": 0.0,
                        "squared_mass": 0.0,
                        "sum": 0.0,
                        "sum2": 0.0,
                        "observations": 0,
                    },
                )
                self.stats[key] = {
                    "mass": self.decay * old["mass"] + 1,
                    "squared_mass": self.decay**2 * old["squared_mass"] + 1,
                    "sum": self.decay * old["sum"] + loss,
                    "sum2": self.decay * old["sum2"] + loss * loss,
                    "observations": old["observations"] + 1,
                    "last_scored_ms": scored_ms,
                }
            self.evidence.append(
                {
                    "evidence_id": digest(
                        (f.forecast_id, outcome.outcome_id, self.context_version)
                    ),
                    "forecast_id": f.forecast_id,
                    "outcome_id": outcome.outcome_id,
                    "expert_id": f.expert_id,
                    "expert_version": f.expert_version,
                    "context_bin": bucket,
                    "scaled_clipped_loss": loss,
                    "scored_ms": scored_ms,
                    "outcome_available_ms": outcome.available_ms,
                }
            )
            self.seen.add((f.forecast_id, outcome.outcome_id))


class FastMemoryAggregator(MemoryAggregator):
    def __init__(self, registry, instrument, use_memory=True):
        super().__init__(registry, instrument, use_memory)
        self.memory = FastCompetenceMemory(registry, instrument)

    def predict(self, key, forecasts, context, decision_ms, active_mask=None):
        self.memory.validate(forecasts)
        bucket = context_bin(context)
        observed = np.array([f is not None for f in forecasts])
        active = (
            observed.copy()
            if active_mask is None
            else np.asarray(active_mask, dtype=bool)
        )
        if active.shape != observed.shape or np.any(active & ~observed):
            raise ValueError("active experts must be observed")
        if key in self.pending or key in self.scored:
            raise ValueError("duplicate prediction")
        if len(forecasts) != self.n:
            raise ValueError("expert registry mismatch")
        compatible(tuple(f for f in forecasts if f is not None), decision_ms)
        x = np.asarray(context, dtype=float)
        if x.shape != (self.coefficients.shape[1],) or not np.all(np.isfinite(x)):
            raise ValueError("invalid causal context")
        values = np.array(
            [f.distribution.mean if f is not None else 0.0 for f in forecasts]
        )
        logits = self.log_weights - (
            self.memory.estimate(bucket) if self.use_memory else 0
        )
        weights = normalize(logits, active)
        prediction = float(weights @ values)
        self.pending[key] = {
            "weights": weights.copy(),
            "values": values.copy(),
            "mask": observed,
            "context": x.copy(),
            "prediction": prediction,
            "decision_ms": decision_ms,
            "forecasts": forecasts,
        }
        return prediction, weights.copy()
