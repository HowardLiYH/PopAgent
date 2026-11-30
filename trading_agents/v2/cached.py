"""Past-only features from existing cache. No acquisition code or exchange client."""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from .provenance import file_digest

COLUMNS = (
    "return_1h",
    "return_4h",
    "return_24h",
    "volatility_24h",
    "log_volume",
    "funding_per_hour",
    "mark_trade_basis",
)
LINEAGE = {
    "return_1h": "mark close / exact prior hourly close - 1",
    "return_4h": "mark close / exact four-hours-prior close - 1",
    "return_24h": "mark close / exact 24-hours-prior close - 1",
    "volatility_24h": "24 trailing hourly mark returns, sample SD",
    "log_volume": "log(1 + completed trade-bar base volume)",
    "funding_per_hour": "last rate / supplied interval; receipt assumed settlement+1h; expiry 12h",
    "mark_trade_basis": "completed mark close / completed trade close - 1",
}


def validate_frame(frame, kind):
    if (
        not isinstance(frame.index, pd.DatetimeIndex)
        or str(frame.index.tz) != "UTC"
        or not frame.index.is_unique
        or not frame.index.is_monotonic_increasing
    ):
        raise ValueError("unique increasing UTC index required")
    required = (
        ("last_funding_rate", "funding_interval_hours")
        if kind == "funding"
        else ("open", "high", "low", "close")
    )
    if not set(required).issubset(frame.columns):
        raise ValueError("missing fields")
    values = frame[list(required)].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("invalid source values")
    if kind == "funding":
        if (frame.funding_interval_hours <= 0).any():
            raise ValueError("invalid funding interval")
    elif (values <= 0).any():
        raise ValueError("nonpositive price")


def load_cached(seed_root, seed_manifest, symbol):
    record = json.loads(Path(seed_manifest).read_text())["symbols"][symbol]
    frames = {}
    for kind in ("mark", "trade", "funding"):
        entry = record[kind]
        path = Path(seed_root) / entry["file"]
        if path.name != entry["file"] or file_digest(path) != entry["sha256"]:
            raise ValueError("seed hash mismatch")
        frame = pd.read_parquet(path)
        validate_frame(frame, kind)
        if len(frame) != entry["rows"]:
            raise ValueError("seed row mismatch")
        frames[kind] = frame
    return frames, record


def features(frames):
    for kind, frame in frames.items():
        validate_frame(frame, kind)
    mark = frames["mark"]
    trade = frames["trade"]
    funding = frames["funding"]
    index = pd.date_range(mark.index.min(), mark.index.max(), freq="h", tz="UTC")
    mark = mark.reindex(index)
    trade = trade.reindex(index)
    origin = index + pd.Timedelta(hours=1)
    f = pd.DataFrame(index=origin)
    close = mark.close
    for hours in (1, 4, 24):
        f[f"return_{hours}h"] = (close / close.shift(hours) - 1).to_numpy()
    f["volatility_24h"] = (
        (close / close.shift(1) - 1).rolling(24, min_periods=24).std().to_numpy()
    )
    if (trade.volume.dropna() < 0).any():
        raise ValueError("negative volume")
    f["log_volume"] = np.log1p(trade.volume).to_numpy()
    known = funding.copy()
    known.index = known.index + pd.Timedelta(hours=1)
    known["available"] = known.index
    aligned = known.reindex(origin, method="ffill")
    age = (
        pd.Series(origin, index=origin) - aligned.available
    ).dt.total_seconds() / 3600
    f["funding_per_hour"] = (
        aligned.last_funding_rate / aligned.funding_interval_hours
    ).where((age >= 0) & (age <= 12))
    f["mark_trade_basis"] = (mark.close / trade.close - 1).to_numpy()
    mark_by_origin = pd.Series(close.to_numpy(), index=origin)
    future = mark_by_origin.reindex(origin + pd.Timedelta(hours=4)).to_numpy()
    f["outcome"] = future / mark_by_origin.to_numpy() - 1
    f["label_available"] = origin + pd.Timedelta(hours=4, minutes=5)
    f["feature_available"] = origin + pd.Timedelta(minutes=5)
    f["decision_time"] = origin + pd.Timedelta(minutes=5, milliseconds=1)
    f["eligible_features"] = np.isfinite(f[list(COLUMNS)]).all(axis=1)
    f["eligible_outcome"] = np.isfinite(f.outcome)
    return f
