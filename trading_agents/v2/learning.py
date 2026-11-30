"""Conventional full-information aggregators with delayed, idempotent feedback."""

from collections import deque
import numpy as np
from .timing import compatible


def normalize(log_weights, mask):
    values = np.asarray(log_weights, dtype=float)
    mask = np.asarray(mask, dtype=bool)
    if (
        values.ndim != 1
        or mask.shape != values.shape
        or not np.all(np.isfinite(values))
    ):
        raise ValueError("finite aligned log weights required")
    result = np.zeros_like(values)
    if mask.any():
        active = values[mask]
        weights = np.exp(active - active.max())
        result[mask] = weights / weights.sum()
    return result


def pool(forecasts, weights, decision_ms):
    forecasts = compatible(forecasts, decision_ms)
    weights = np.asarray(weights, dtype=float)
    if (
        len(forecasts) != len(weights)
        or np.any(weights < 0)
        or not np.all(np.isfinite(weights))
    ):
        raise ValueError("invalid aggregation weights")
    if not forecasts:
        return None
    if weights.sum() <= 0:
        raise ValueError("nonempty forecast pool needs positive mass")
    return float(
        np.dot(weights / weights.sum(), [f.distribution.mean for f in forecasts])
    )


class OnlineAggregator:
    MODES = ("equal", "hedge", "fixed_share", "rolling", "discounted", "contextual")

    def __init__(
        self,
        n,
        mode="equal",
        eta=0.8,
        alpha=0.02,
        decay=0.97,
        window=32,
        scale=0.0004,
        clip=1.0,
        context_dim=3,
        step=0.05,
        regularization=0.001,
    ):
        if (
            mode not in self.MODES
            or n < 1
            or eta < 0
            or not 0 <= alpha <= 1
            or not 0 < decay <= 1
            or window < 1
            or scale <= 0
            or clip <= 0
        ):
            raise ValueError("invalid aggregator configuration")
        self.n = n
        self.mode = mode
        self.eta = eta
        self.alpha = alpha
        self.decay = decay
        self.scale = scale
        self.clip = clip
        self.step = step
        self.regularization = regularization
        self.log_weights = np.zeros(n)
        self.cumulative = np.zeros(n)
        self.history = deque(maxlen=window)
        self.coefficients = np.zeros((n, context_dim))
        self.pending = {}
        self.scored = set()

    def predict(self, key, forecasts, context, decision_ms):
        if key in self.pending or key in self.scored:
            raise ValueError("duplicate prediction")
        if len(forecasts) != self.n:
            raise ValueError("expert registry mismatch")
        mask = np.array([f is not None for f in forecasts])
        valid = tuple(f for f in forecasts if f is not None)
        compatible(valid, decision_ms)
        x = np.asarray(context, dtype=float)
        if x.shape != (self.coefficients.shape[1],) or not np.all(np.isfinite(x)):
            raise ValueError("invalid causal context")
        logits = (
            self.coefficients @ x if self.mode == "contextual" else self.log_weights
        )
        weights = normalize(logits, mask)
        values = np.array(
            [f.distribution.mean if f is not None else 0.0 for f in forecasts]
        )
        prediction = float(np.dot(weights, values)) if mask.any() else 0.0
        self.pending[key] = {
            "weights": weights.copy(),
            "values": values.copy(),
            "mask": mask,
            "context": x.copy(),
            "prediction": prediction,
            "decision_ms": decision_ms,
            "forecasts": forecasts,
        }
        return prediction, weights.copy()

    def update(self, key, outcome, now_ms):
        if key in self.scored:
            raise ValueError("feedback already applied")
        if key not in self.pending:
            raise ValueError("unknown prediction")
        record = self.pending[key]
        if not outcome.available_ms < now_ms:
            raise ValueError("outcome not yet mature")
        for f in record["forecasts"]:
            if f is not None and (
                f.instrument != outcome.instrument
                or f.target_id != outcome.target_id
                or f.horizon_seconds != outcome.horizon_seconds
                or f.asof_ms != outcome.start_ms
            ):
                raise ValueError("feedback identity mismatch")
        # Clipping before squaring prevents overflow for extreme finite errors.
        error = np.clip(
            (record["values"] - outcome.value) / np.sqrt(self.scale),
            -np.sqrt(self.clip),
            np.sqrt(self.clip),
        )
        losses = error * error
        mixture_error = np.clip(
            (record["prediction"] - outcome.value) / np.sqrt(self.scale),
            -np.sqrt(self.clip),
            np.sqrt(self.clip),
        )
        losses = np.where(record["mask"], losses, mixture_error * mixture_error)
        if self.mode in ("hedge", "fixed_share"):
            self.log_weights -= self.eta * losses
            self.log_weights -= self.log_weights.max()
            if self.mode == "fixed_share":
                weights = normalize(self.log_weights, np.ones(self.n, dtype=bool))
                self.log_weights = np.log(
                    np.maximum(
                        (1 - self.alpha) * weights + self.alpha / self.n,
                        np.finfo(float).tiny,
                    )
                )
        elif self.mode in ("rolling", "discounted"):
            if self.mode == "rolling":
                self.history.append(losses)
                self.cumulative = np.sum(self.history, axis=0)
            else:
                self.cumulative = self.decay * self.cumulative + losses
            self.log_weights = -self.eta * self.cumulative
        elif self.mode == "contextual":
            residual = np.clip(record["prediction"] - outcome.value, -1, 1)
            gradient = (
                2
                * residual
                / self.scale
                * record["weights"]
                * (record["values"] - record["prediction"])
            )
            gradient = np.outer(gradient, record["context"])
            norm = np.linalg.norm(gradient)
            if norm > 4:
                gradient *= 4 / norm
            self.coefficients -= self.step * (
                gradient + self.regularization * self.coefficients
            )
        self.scored.add(key)
        del self.pending[key]
        return losses


def switching_oracle(losses, max_switches=2):
    """Offline dynamic program; budget counts expert changes, not time intervals."""
    losses = np.asarray(losses, dtype=float)
    if (
        losses.ndim != 2
        or not len(losses)
        or not np.all(np.isfinite(losses))
        or max_switches < 0
    ):
        raise ValueError("invalid oracle losses/budget")
    n = losses.shape[1]
    state = np.full((max_switches + 1, n), np.inf)
    state[0] = losses[0]
    for row in losses[1:]:
        previous = state.copy()
        for switches in range(max_switches + 1):
            for expert in range(n):
                cost = previous[switches, expert]
                if switches and n > 1:
                    cost = min(
                        cost,
                        min(previous[switches - 1, j] for j in range(n) if j != expert),
                    )
                state[switches, expert] = cost + row[expert]
    return float(state.min())


def factor_weights(weights, domains):
    """Factor an effective simplex into domain mass and conditional local weights.

    This is an identity, not a new learning mechanism or expressivity advantage.
    Zero-mass domains have zero local weights and do not affect the forecast.
    """
    weights = np.asarray(weights, dtype=float)
    if (
        len(weights) != len(domains)
        or np.any(weights < 0)
        or not np.isfinite(weights).all()
    ):
        raise ValueError("invalid effective weights")
    if weights.sum() > 0 and not np.isclose(weights.sum(), 1, atol=1e-12, rtol=0):
        raise ValueError("effective weights must sum to one or zero")
    result = {}
    for domain in sorted(set(domains)):
        indices = [i for i, d in enumerate(domains) if d == domain]
        mass = float(weights[indices].sum())
        result[domain] = {
            "mass": mass,
            "indices": indices,
            "local_weights": (weights[indices] / mass).tolist()
            if mass > 0
            else [0.0] * len(indices),
        }
    return result
