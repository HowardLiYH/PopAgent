"""Pure model-provider boundary for the integrated replay; no data access."""

import numpy as np
from .contracts import Distribution, Forecast
from .provenance import digest


class ExpertProvider:
    def __init__(self, models, feature_rows, context_rows=None, disabled=()):
        self.models = tuple(models)
        self.domains = tuple(model.spec.domain for model in self.models)
        self.feature_rows = {
            k: np.array(v, dtype=float, copy=True) for k, v in feature_rows.items()
        }
        self.context_rows = (
            {}
            if context_rows is None
            else {
                k: np.array(v, dtype=float, copy=True) for k, v in context_rows.items()
            }
        )
        self.disabled = frozenset(disabled)
        for v in (*self.feature_rows.values(), *self.context_rows.values()):
            v.setflags(write=False)
        self.versions = tuple(digest(m.snapshot()) for m in self.models)

    def __call__(self, visible, clock):
        latest = visible[-1]
        asof = latest.clock.event_ms
        row = self.feature_rows.get(asof)
        forecasts = []
        for model, version in zip(self.models, self.versions):
            try:
                if row is None or model.spec.expert_id in self.disabled:
                    raise ValueError("expert unavailable")
                prediction = float(model.predict(row[None, :])[0])
                snapshot = digest((latest.event_id, row.tolist()))
                forecasts.append(
                    Forecast(
                        forecast_id=digest(
                            (model.spec.expert_id, version, snapshot, asof)
                        ),
                        expert_id=model.spec.expert_id,
                        expert_version=version,
                        instrument=latest.instrument,
                        asof_ms=asof,
                        produced_ms=clock - 1,
                        target_id="mark_return_4h",
                        horizon_seconds=14400,
                        units="simple_return",
                        distribution=Distribution(family="point", mean=prediction),
                        uncertainty=0.0,
                        feature_snapshot_id=snapshot,
                        data_coverage=1.0,
                        valid_until_ms=clock + 1000,
                    )
                )
            except (ValueError, FloatingPointError):
                forecasts.append(None)
        context = self.context_rows.get(asof, np.array([1.0, 0.0, 0.0]))
        return tuple(forecasts), context
