"""Four distinct train-only experts over explicit price/perpetual feature columns."""

from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class ExpertSpec:
    expert_id: str
    domain: str
    columns: tuple[int, ...]
    model_kind: str
    target: str = "mark_return_4h"


REGISTRY = (
    ExpertSpec("price_ridge", "price", (0, 1, 2, 3, 4), "ridge"),
    ExpertSpec("momentum_linear", "price", (2,), "ridge"),
    ExpertSpec("perp_ridge", "perpetual", (0, 1, 2, 3, 4, 5, 6), "ridge"),
    ExpertSpec("funding_buckets", "perpetual", (5,), "buckets"),
)


class FittedExpert:
    def __init__(self, spec, alpha=100.0):
        self.spec = spec
        self.alpha = alpha
        self.fitted = False

    def fit(self, features, outcomes):
        x = np.asarray(features, dtype=float)[:, self.spec.columns]
        y = np.asarray(outcomes, dtype=float)
        if (
            x.ndim != 2
            or y.shape != (len(x),)
            or len(y) < 30
            or not np.isfinite(x).all()
            or not np.isfinite(y).all()
        ):
            raise ValueError("finite aligned training sample required")
        self.center = x.mean(axis=0)
        self.scale = np.maximum(x.std(axis=0), 1e-12)
        self.y_center = float(y.mean())
        self.limit = max(float(np.quantile(np.abs(y), 0.99)), 1e-6)
        x = np.clip((x - self.center) / self.scale, -5, 5)
        if self.spec.model_kind == "ridge":
            self.coefficients = np.linalg.solve(
                x.T @ x + self.alpha * np.eye(x.shape[1]), x.T @ (y - self.y_center)
            )
        elif self.spec.model_kind == "buckets":
            self.edges = np.unique(np.quantile(x[:, 0], [0.2, 0.4, 0.6, 0.8]))
            bins = np.searchsorted(self.edges, x[:, 0])
            self.means = np.array(
                [
                    (y[bins == b].sum() + 20 * self.y_center) / (np.sum(bins == b) + 20)
                    for b in range(len(self.edges) + 1)
                ]
            )
        else:
            raise ValueError("unknown expert class")
        self.fitted = True
        return self

    def predict(self, features):
        if not self.fitted:
            raise ValueError("fit before forecasting")
        x = np.asarray(features, dtype=float)[:, self.spec.columns]
        if not np.isfinite(x).all():
            raise ValueError("invalid/missing required feature")
        x = np.clip((x - self.center) / self.scale, -5, 5)
        values = (
            self.y_center + x @ self.coefficients
            if self.spec.model_kind == "ridge"
            else self.means[np.searchsorted(self.edges, x[:, 0])]
        )
        return np.clip(values, -self.limit, self.limit)

    def snapshot(self):
        if not self.fitted:
            raise ValueError("unfitted model")
        return {
            "expert_id": self.spec.expert_id,
            "domain": self.spec.domain,
            "kind": self.spec.model_kind,
            "columns": self.spec.columns,
            "alpha": self.alpha,
            "center": self.center.tolist(),
            "scale": self.scale.tolist(),
            "y_center": self.y_center,
            "limit": self.limit,
            "parameters": self.coefficients.tolist()
            if self.spec.model_kind == "ridge"
            else {"edges": self.edges.tolist(), "means": self.means.tolist()},
        }


def eligible_forecasts(forecasts, decision_ms, instrument, target_id, asof_ms):
    """Optional producer failures become explicit masks, never substitute signals."""
    from .timing import compatible

    accepted = []
    reasons = []
    for forecast in forecasts:
        try:
            if forecast is None:
                raise ValueError("missing expert")
            compatible((forecast,), decision_ms)
            if (
                forecast.instrument != instrument
                or forecast.target_id != target_id
                or forecast.asof_ms != asof_ms
            ):
                raise ValueError("incompatible snapshot/target")
            accepted.append(forecast)
            reasons.append(None)
        except (ValueError, TypeError, AttributeError) as exc:
            accepted.append(None)
            reasons.append(str(exc))
    return tuple(accepted), tuple(reasons)


def domain_equal_weights(domains, mask):
    """Equal active domains, then equal active members; not flat equal by default."""
    mask = np.asarray(mask, dtype=bool)
    if len(domains) != len(mask):
        raise ValueError("domain/mask mismatch")
    active = sorted({d for d, m in zip(domains, mask) if m})
    weights = np.zeros(len(mask))
    for domain in active:
        selected = np.array([d == domain for d in domains]) & mask
        weights[selected] = 1 / (len(active) * selected.sum())
    return weights
