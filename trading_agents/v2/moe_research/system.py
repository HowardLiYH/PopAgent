"""Shared trainable predictor plus routed independent residual heads."""

from dataclasses import asdict
import numpy as np

from ..cross_asset.models import Fit, fit_model, predict
from ..provenance import digest
from .model import CorrectionModel
from .features import Scaling, context, mature_training


class SharedExpert:
    """The fixed XV V3 estimator is trainable on each earlier mature prefix."""

    def __init__(self, fit):
        self.fit = fit

    @classmethod
    def train(cls, frame, cutoff):
        mature_training(frame, cutoff, require_oof=False)
        fit = fit_model(frame, "V3", cutoff)
        return cls(fit)

    def predict(self, frame):
        if self.fit is None:
            return None
        return predict(self.fit, frame)[0]

    def state(self):
        return None if self.fit is None else asdict(self.fit)

    @classmethod
    def restore(cls, state):
        if state is None:
            return cls(None)
        names = set(Fit.__dataclass_fields__)
        values = {k: v for k, v in state.items() if k in names}
        for name in ["columns", "mean", "scale", "coefficients", "groups"]:
            values[name] = tuple(values[name])
        return cls(Fit(**values))


class SharedSpecialistSystem:
    def __init__(self, shared, correction, scaling, receipt):
        self.shared, self.correction = shared, correction
        self.scaling, self.receipt = scaling, receipt

    @classmethod
    def train(cls, shared, oof_rows, cutoff, config, seed, *, deadline, kind="MR-S"):
        lineage = mature_training(oof_rows, cutoff)
        if len(oof_rows) < config["minimum_oof_rows"]:
            raise ValueError("insufficient mature OOF rows")
        x = oof_rows[config["feature_columns"]].to_numpy(float)
        c = context(oof_rows, config)
        scaling = Scaling.fit(x, c)
        x, c = scaling.transform(x, c)
        model = CorrectionModel(kind, config, seed, x.shape[1], c.shape[1])
        optimization = model.fit(
            x,
            c,
            oof_rows.oof_base.to_numpy(),
            oof_rows.target.to_numpy(),
            deadline=deadline,
        )
        receipt = dict(
            **lineage,
            optimizer=optimization,
            scaler=scaling.state(),
            shared=shared.state(),
            seed=seed,
            model=kind,
        )
        return cls(shared, model, scaling, receipt)

    def state(self):
        return dict(
            version="mr-system-1",
            shared=self.shared.state(),
            correction=self.correction.state(),
            scaling=self.scaling.state(),
            cutoff=self.receipt["cutoff"],
            max_maturity=self.receipt["max_maturity"],
            train_hash=self.receipt["train_hash"],
        )

    @property
    def fingerprint(self):
        return digest(self.state())

    @classmethod
    def restore(cls, state):
        if state["version"] != "mr-system-1":
            raise ValueError("unknown system version")
        return cls(
            SharedExpert.restore(state["shared"]),
            CorrectionModel.restore(state["correction"]),
            Scaling(**state["scaling"]),
            {k: state[k] for k in ["cutoff", "max_maturity", "train_hash"]},
        )

    def infer(self, row, *, mode="soft", eligible=None):
        if (
            len(row) != 1
            or int(row.origin.iloc[0]) < self.receipt["cutoff"]
            or not (row.feature_end + 300000 < row.origin).all()
        ):
            raise ValueError("future inference feature/model")
        config = self.correction.config
        raw_x = row[config["feature_columns"]].to_numpy(float)
        raw_c = context(row, config)
        x, c = self.scaling.transform(raw_x, raw_c)

        def shared():
            if not np.isfinite(raw_x).all():
                return None
            value = self.shared.predict(row)
            return None if value is None else float(value[0])

        return self.correction.infer_one(
            shared, c[0], lambda i: x[0], eligible=eligible, mode=mode
        )

    def predict_dense(self, frame, base=None):
        if (frame.origin < self.receipt["cutoff"]).any() or not (
            frame.feature_end + 300000 < frame.origin
        ).all():
            raise ValueError("future dense prediction")
        config = self.correction.config
        x, c = self.scaling.transform(
            frame[config["feature_columns"]].to_numpy(float), context(frame, config)
        )
        base = self.shared.predict(frame) if base is None else base
        return self.correction.predict(x, c, base)
