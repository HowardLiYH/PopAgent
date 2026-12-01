"""Immutable source rows and explicit assumed availability for XV native prices."""

import csv
from dataclasses import asdict, dataclass
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from ..provenance import file_digest

HOUR = 3_600_000
DAY = 24 * HOUR
DELAY = 300_000
EPS = 1e-12


@dataclass(frozen=True)
class NativeBar:
    venue: str
    namespace: str
    symbol: str
    underlying: str
    asset_class: str
    currency: str
    quantity_unit: str
    open_ms: int
    close_ms: int
    boundary_ms: int
    close: float
    volume: float
    trades: int
    source_hash: str
    event_ms: int
    assumed_available_ms: int
    received_at: str
    rule_flags: str


def read_bars(source, instrument):
    if not instrument.get("quantity_unit"):
        raise ValueError("unknown quantity unit")
    path = Path(source["path"])
    if file_digest(path) != source["sha256"]:
        raise ValueError("source hash mismatch")
    with zipfile.ZipFile(path) as z:
        if len(z.namelist()) != 1 or z.infolist()[0].file_size > 10_000_000:
            raise ValueError("invalid archive membership/size")
        rows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
    if rows and not rows[0][0].isdigit():
        rows = rows[1:]
    result = []
    for r in rows:
        if len(r) != 12:
            raise ValueError("invalid bar schema")
        start, end, close, volume, trades = (
            int(r[0]),
            int(r[6]),
            float(r[4]),
            float(r[5]),
            int(r[8]),
        )
        if (
            start % HOUR
            or end != start + HOUR - 1
            or not np.isfinite(close)
            or close <= 0
        ):
            raise ValueError("invalid native bar")
        if not np.isfinite(volume) or volume < 0 or trades < 0:
            raise ValueError("invalid native activity")
        flags = [
            "archive_revised_version_possible",
            "availability_modeled_5min",
            "reference_state_unknown",
        ]
        if not volume or not trades:
            flags.append("no_trade_ineligible")
        launch = instrument.get("launch_ms")
        if launch is not None:
            latest = launch + (instrument.get("launch_uncertainty_seconds") or 0) * 1000
            if end + 1 <= latest:
                flags.append("prelisting_or_ambiguous_launch_ineligible")
            elif start < latest:
                flags.append("partial_launch_bar")
        if instrument["asset_class"] != "crypto":
            flags.append("native_corporate_roll_or_reference_jump_possible")
        result.append(
            NativeBar(
                **{
                    k: instrument[k]
                    for k in (
                        "venue",
                        "namespace",
                        "symbol",
                        "underlying",
                        "asset_class",
                        "currency",
                        "quantity_unit",
                    )
                },
                open_ms=start,
                close_ms=end,
                boundary_ms=end + 1,
                close=close,
                volume=volume,
                trades=trades,
                source_hash=source["sha256"],
                event_ms=end,
                assumed_available_ms=end + 1 + DELAY,
                received_at=source["received_at"],
                rule_flags=";".join(flags),
            )
        )
    return tuple(result)


def validate_frame(frame):
    frame = frame.copy()
    # Only byte-equivalent rows from the identical pinned version may collapse.
    frame = frame.drop_duplicates()
    if frame.duplicated(["venue", "namespace", "symbol", "boundary_ms"]).any():
        raise ValueError("conflicting duplicate/version")
    return frame.sort_values(["symbol", "boundary_ms"]).reset_index(drop=True)


def load_panel(manifest_path, instruments_path):
    sources = json.loads(Path(manifest_path).read_text())
    instruments = json.loads(Path(instruments_path).read_text())
    rows = [asdict(b) for s in sources for b in read_bars(s, instruments[s["symbol"]])]
    return validate_frame(pd.DataFrame(rows))


def age_bucket(origin, instrument):
    launch = instrument.get("launch_ms")
    if launch is None:
        return "UNKNOWN", None
    age = (origin - launch) / DAY
    youngest = age - (instrument.get("launch_uncertainty_seconds") or 0) / 86400

    def bucket(a):
        return (
            "prelisting"
            if a < 0
            else "0-60"
            if a < 60
            else "60-120"
            if a < 120
            else "120-240"
            if a < 240
            else "240+"
        )

    return (bucket(age) if bucket(age) == bucket(youngest) else "UNKNOWN"), age


def daily_examples(frame, instrument):
    """25 native endpoints per RV, no interpolation; t boundary excluded from X."""
    g = frame.sort_values("boundary_ms").set_index("boundary_ms")
    if not g.index.is_unique:
        raise ValueError("duplicate boundary")
    grid = pd.Index(
        np.arange(g.index.min(), g.index.max() + HOUR, HOUR), name="boundary_ms"
    )
    g = g.reindex(grid)
    valid = (g.close > 0) & (g.volume > 0) & (g.trades > 0)
    launch = instrument.get("launch_ms")
    if launch is not None:
        valid &= (
            g.index
            > launch + (instrument.get("launch_uncertainty_seconds") or 0) * 1000
        )
    price = g.close.where(valid)
    rv = np.log(price).diff().pow(2).rolling(24, min_periods=24).sum()
    origins = np.arange(
        ((grid.min() + DAY - 1) // DAY) * DAY, (grid.max() // DAY) * DAY + 1, DAY
    )
    last = pd.Series(rv.reindex(origins - HOUR).to_numpy(), index=origins)
    means = [last.rolling(k, min_periods=k).mean().to_numpy() for k in (1, 7, 30)]
    ewma = []
    state = np.nan
    for x in last:
        state = (
            np.nan
            if not np.isfinite(x)
            else x
            if not np.isfinite(state)
            else 0.94 * state + 0.06 * x
        )
        ewma.append(state)
    target = rv.reindex(origins + DAY).to_numpy()
    out = pd.DataFrame(
        {
            "symbol": instrument["symbol"],
            "origin": origins,
            "target_end": origins + DAY,
            "maturity": origins + DAY + DELAY,
            "feature_end": origins - HOUR,
            "feature_start": origins - HOUR - 30 * DAY,
            "last": last.to_numpy(),
            "ewma": ewma,
            "target": target,
            "asset_class": instrument["asset_class"],
            "cohort": instrument["cohort"],
            "venue": instrument["venue"],
            "namespace": instrument["namespace"],
            "currency": instrument["currency"],
            "quantity_unit": instrument["quantity_unit"],
            "target_valid": np.isfinite(target),
        }
    )
    for i, mean in enumerate(means):
        out[f"x{i}"] = np.log(np.maximum(mean, EPS))
    for i in (1, 2, 3):
        out[f"own{i}"] = np.log(np.maximum(last.shift(i).to_numpy(), EPS))
    out["feature_valid"] = np.isfinite(out[["x0", "x1", "x2"]]).all(axis=1)
    age = [age_bucket(int(t), instrument) for t in origins]
    out["age_bucket"] = [a[0] for a in age]
    out["age_days"] = [a[1] for a in age]
    return out


def add_context(examples):
    out = examples.copy()
    usable = out.feature_valid
    for i in range(3):
        values = out[f"x{i}"].where(usable)
        sums = values.groupby(out.origin).transform("sum")
        counts = values.groupby(out.origin).transform("count")
        out[f"cross{i}"] = (sums - values) / (counts - 1).where(counts > 1)
    return out
