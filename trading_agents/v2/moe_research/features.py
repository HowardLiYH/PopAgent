"""Fixed causal feature schema and train-prefix-only transforms."""

from dataclasses import asdict, dataclass

import numpy as np

from ..provenance import digest


def context(frame, config):
    known = (
        np.isfinite(frame.age_days.to_numpy(float))
        & frame.age_bucket.ne("UNKNOWN").to_numpy()
        & frame.age_days.ge(0).to_numpy()
    )
    age = np.where(
        known, np.clip(frame.age_days.to_numpy(float), 0, config["age_cap_days"]), 0
    )
    result = np.column_stack(
        [
            (frame.x0 - frame.x1).to_numpy(),
            (frame.x1 - frame.x2).to_numpy(),
            np.log1p(age),
            (~known).astype(float),
            *[(frame.asset_class == k).to_numpy(float) for k in config["classes"]],
        ]
    )
    if "context_available" in frame:
        result[~frame.context_available.to_numpy(bool)] = np.nan
    return result


@dataclass(frozen=True)
class Scaling:
    x_mean: tuple
    x_scale: tuple
    c_mean: tuple
    c_scale: tuple

    @classmethod
    def fit(cls, x, c):
        if not len(x) or not (np.isfinite(x).all() and np.isfinite(c).all()):
            raise ValueError("invalid transform training rows")

        def moments(a):
            mean, scale = np.mean(a, axis=0), np.std(a, axis=0)
            return tuple(mean), tuple(np.where(scale > 1e-12, scale, 1.0))

        return cls(*moments(x), *moments(c))

    def transform(self, x, c):
        return (np.asarray(x) - self.x_mean) / self.x_scale, (
            np.asarray(c) - self.c_mean
        ) / self.c_scale

    def state(self):
        return asdict(self)


def mature_training(frame, cutoff, *, require_oof=True):
    if frame.empty or not (frame.maturity < cutoff).all():
        raise ValueError("immature training label")
    if not (frame.feature_end + 300000 < frame.origin).all():
        raise ValueError("future training feature")
    if require_oof and not (
        (frame.oof_cutoff <= frame.origin).all()
        and (frame.oof_max_maturity < frame.oof_cutoff).all()
        and np.isfinite(frame.oof_base).all()
        and (frame.oof_base > 0).all()
    ):
        raise ValueError("noncausal shared training prediction")
    keys = ["symbol", "origin", "maturity", "feature_end", "x0", "x1", "x2", "target"]
    if require_oof:
        keys += ["oof_base", "oof_cutoff", "oof_max_maturity", "oof_fit"]
    return dict(
        cutoff=int(cutoff),
        max_maturity=int(frame.maturity.max()),
        rows=len(frame),
        train_hash=digest(frame[keys].to_dict("records")),
    )
