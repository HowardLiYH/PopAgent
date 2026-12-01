"""Fixed ridge controls and partial pooling. These models are not routed MoE."""

from dataclasses import asdict, dataclass
import math

import numpy as np

from ..provenance import digest
from .panel import EPS


@dataclass(frozen=True)
class Fit:
    model: str
    cutoff: int
    columns: tuple
    mean: tuple
    scale: tuple
    coefficients: tuple
    groups: tuple
    group_field: str
    group_width: int
    smear: float
    rows: int
    asset_counts: dict
    train_hash: str
    max_maturity: int
    residual_clips: int

    def identifier(self):
        return digest(asdict(self))


def design(frame, columns, mean, scale, groups=(), group_field="symbol", width=0):
    x = (frame[list(columns)].to_numpy(float) - np.asarray(mean)) / np.asarray(scale)
    common = np.column_stack((np.ones(len(frame)), x))
    pieces = [common]
    for group in groups:
        indicator = (frame[group_field].to_numpy() == group).astype(float)[:, None]
        pieces.append(indicator * (common if width > 1 else common[:, :1]))
    return np.column_stack(pieces)


def fit_model(frame, model, cutoff, columns=("x0", "x1", "x2")):
    if len(frame) and not (frame.maturity < cutoff).all():
        raise ValueError("unmatured label in training")
    if len(frame) and not (frame.feature_end + 300_000 < frame.origin).all():
        raise ValueError("future feature")
    if (
        frame.empty
        or not np.isfinite(frame[list(columns) + ["target"]].to_numpy()).all()
    ):
        raise ValueError("invalid training row")
    if (frame.target < 0).any():
        raise ValueError("negative variance")
    counts = frame.symbol.value_counts().to_dict()
    if model == "V1":
        if len(counts) != 1 or len(frame) < 30:
            return None
    elif len(frame) < 60 or len(counts) < 2:
        return None
    mean = frame[list(columns)].mean().to_numpy()
    scale = frame[list(columns)].std(ddof=0).to_numpy()
    scale = np.where(scale > 1e-12, scale, 1.0)
    field = "asset_class" if model == "V5" else "symbol"
    width = 1 if model == "V3" else 1 + len(columns) if model in ("V4", "V5") else 0
    groups = (
        tuple(sorted(k for k, v in frame[field].value_counts().items() if v >= 30))
        if width
        else ()
    )
    x = design(frame, columns, mean, scale, groups, field, width)
    penalties = np.array([0.0] + [0.01] * len(columns) + [0.1] * (len(groups) * width))
    y = np.log(np.maximum(frame.target.to_numpy(), EPS))
    augmented = np.vstack((x / math.sqrt(len(x)), np.diag(np.sqrt(penalties))))
    response = np.concatenate((y / math.sqrt(len(y)), np.zeros(x.shape[1])))
    beta = np.linalg.lstsq(augmented, response, rcond=None)[0]
    residual = y - x @ beta
    smear = float(np.exp(np.clip(residual, -50.0, 50.0)).mean())
    training = frame[
        ["symbol", "origin", "maturity", "feature_start", *columns, "target"]
    ].to_dict("records")
    return Fit(
        model,
        int(cutoff),
        tuple(columns),
        tuple(mean),
        tuple(scale),
        tuple(beta),
        groups,
        field,
        width,
        smear,
        len(frame),
        {str(k): int(v) for k, v in counts.items()},
        digest(training),
        int(frame.maturity.max()),
        int(np.sum(np.abs(residual) > 50)),
    )


def predict(fit, frame):
    if (frame.origin < fit.cutoff).any():
        raise ValueError("prediction before fit cutoff")
    x = design(
        frame,
        fit.columns,
        fit.mean,
        fit.scale,
        fit.groups,
        fit.group_field,
        fit.group_width,
    )
    raw = x @ np.asarray(fit.coefficients) + math.log(fit.smear)
    clipped = np.clip(raw, math.log(EPS), math.log(10.0))
    return np.exp(clipped), raw != clipped


def qlike(h, y):
    h, y = np.asarray(h, dtype=float), np.asarray(y, dtype=float)
    if (
        not (np.isfinite(h).all() and np.isfinite(y).all())
        or (h <= 0).any()
        or (y < 0).any()
    ):
        raise ValueError("QLIKE requires positive forecasts and nonnegative variance")
    return np.log(h) + y / h


def normalized_qlike(h, y):
    h, y = np.asarray(h, dtype=float), np.asarray(y, dtype=float)
    qlike(h, y)
    out = np.full(np.broadcast_shapes(h.shape, y.shape), np.nan)
    positive = y > 0
    ratio = y[positive] / h[positive]
    out[positive] = ratio - np.log(ratio) - 1
    return out
