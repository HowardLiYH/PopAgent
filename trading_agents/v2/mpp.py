"""Experimental delayed full-information mixing of immutable past posteriors.

Bousquet/Warmuth (JMLR 2002), Figure 1/Table 1, gamma=1 decaying past.
This adaptation preserves the existing clipped-loss/missing-proxy convention;
it does not inherit the paper's regret guarantees or implement sparse feedback.
"""

from copy import deepcopy
import numpy as np
from .contracts import Forecast
from .learning import OnlineAggregator, normalize


class MPPAggregator(OnlineAggregator):
    VARIANTS = ("fs_start", "uniform_past", "decaying_past")

    def __init__(
        self,
        n,
        variant="uniform_past",
        eta=0.8,
        alpha=0.02,
        scale=0.0004,
        clip=1.0,
        context_dim=3,
    ):
        if (
            variant not in self.VARIANTS
            or not np.isfinite([eta, alpha, scale, clip]).all()
        ):
            raise ValueError("finite MPP configuration and declared variant required")
        # Inherit only prediction validation, pending identities and loss computation.
        # The equal mode's update performs no weight learning; MPP does its own below.
        super().__init__(
            n,
            "equal",
            eta=eta,
            alpha=alpha,
            scale=scale,
            clip=clip,
            context_dim=context_dim,
        )
        self.variant = variant
        self._posteriors = [tuple([1.0 / n] * n)]  # v_0
        self._posterior_sum = np.full(n, 1.0 / n)

    @property
    def posteriors(self):
        """Immutable values, including v_0; never expose writable state arrays."""
        return tuple(self._posteriors)

    def update(self, key, outcome, now_ms):
        losses = super().update(key, outcome, now_ms)
        # t counts successful matured updates. Before appending v_t, there are t
        # older vectors v_0,...,v_(t-1); current v_t must NOT enter the past mix.
        t = len(self._posteriors)
        logits = self.log_weights - self.eta * losses
        posterior = normalize(logits, np.ones(self.n, dtype=bool))
        if self.variant == "fs_start":
            past = np.asarray(self._posteriors[0])
        elif self.variant == "uniform_past":
            past = self._posterior_sum / t
        else:
            coefficients = 1.0 / np.arange(t, 0, -1, dtype=float)
            coefficients /= coefficients.sum()
            past = coefficients @ np.asarray(self._posteriors)
        self._posteriors.append(tuple(float(x) for x in posterior))
        self._posterior_sum += posterior
        mixed = (1 - self.alpha) * posterior + self.alpha * past
        # Match existing fixed-share's finite-log numerical floor, including alpha=0.
        self.log_weights = np.log(np.maximum(mixed, np.finfo(float).tiny))
        return losses

    def checkpoint(self):
        pending = {}
        for key, record in self.pending.items():
            pending[key] = {
                k: [f.model_dump(mode="json") if f is not None else None for f in v]
                if k == "forecasts"
                else v.tolist()
                if isinstance(v, np.ndarray)
                else v
                for k, v in record.items()
            }
        return {
            "schema": "mpp-v1",
            "n": self.n,
            "variant": self.variant,
            "eta": self.eta,
            "alpha": self.alpha,
            "scale": self.scale,
            "clip": self.clip,
            "context_dim": self.coefficients.shape[1],
            "log_weights": self.log_weights.tolist(),
            "posteriors": [list(x) for x in self._posteriors],
            "posterior_sum": self._posterior_sum.tolist(),
            "pending": pending,
            "scored": sorted(self.scored),
        }

    @classmethod
    def restore(cls, state):
        state = deepcopy(state)
        if state.get("schema") != "mpp-v1":
            raise ValueError("unknown MPP checkpoint")
        model = cls(
            **{
                k: state[k]
                for k in (
                    "n",
                    "variant",
                    "eta",
                    "alpha",
                    "scale",
                    "clip",
                    "context_dim",
                )
            }
        )
        history = np.asarray(state["posteriors"], dtype=float)
        scored = state["scored"]
        if (
            history.shape != (len(scored) + 1, model.n)
            or len(set(scored)) != len(scored)
            or not np.isfinite(history).all()
            or np.any(history < 0)
            or not np.allclose(history.sum(axis=1), 1, rtol=0, atol=1e-12)
            or not np.allclose(history[0], 1 / model.n, rtol=0, atol=1e-15)
        ):
            raise ValueError("invalid MPP posterior history")
        total = np.asarray(state["posterior_sum"], dtype=float)
        logits = np.asarray(state["log_weights"], dtype=float)
        if (
            total.shape != (model.n,)
            or not np.isfinite(total).all()
            or not np.allclose(total, history.sum(axis=0), rtol=1e-12, atol=1e-12)
            or logits.shape != (model.n,)
            or not np.isfinite(logits).all()
        ):
            raise ValueError("invalid MPP weights/sum")
        model._posteriors = [tuple(x) for x in history.tolist()]
        model._posterior_sum, model.log_weights = total.copy(), logits.copy()
        model.scored = set(scored)
        for key, record in state["pending"].items():
            if key in model.scored:
                raise ValueError("pending/scored overlap")
            forecasts = tuple(
                Forecast.model_validate(f) if f is not None else None
                for f in record["forecasts"]
            )
            # Revalidate contracts, then restore prediction-time weights/mean.
            model.predict(key, forecasts, record["context"], record["decision_ms"])
            expected = model.pending[key]
            values = np.asarray(record["values"], dtype=float)
            mask = np.asarray(record["mask"], dtype=bool)
            weights = np.asarray(record["weights"], dtype=float)
            if (
                values.shape != (model.n,)
                or mask.shape != (model.n,)
                or weights.shape != (model.n,)
                or not np.isfinite(weights).all()
                or np.any(weights < 0)
                or np.any(weights[~mask] != 0)
                or not np.array_equal(mask, expected["mask"])
                or not np.array_equal(values, expected["values"])
                or not np.isclose(weights.sum(), float(mask.any()), rtol=0, atol=1e-12)
                or not np.isfinite(record["prediction"])
                or not np.isclose(
                    weights @ values, record["prediction"], rtol=0, atol=1e-12
                )
            ):
                raise ValueError("invalid MPP pending record")
            expected["weights"], expected["prediction"] = (
                weights.copy(),
                record["prediction"],
            )
        return model
