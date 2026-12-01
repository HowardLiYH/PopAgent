"""Archived variance forecasts and strictly mature, synchronous joint risk."""

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from ..panel import DAY, DELAY, HOUR


def digest(value):
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, allow_nan=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@dataclass(frozen=True)
class RiskForecast:
    venue: str
    namespace: str
    instrument_id: str
    policy: str
    model: str
    target: str
    origin_ms: int
    horizon_ms: int
    feature_end_ms: int
    available_ms: int
    availability_basis: str
    training_cutoff_ms: int
    max_label_maturity_ms: int | None
    expires_ms: int
    source_hash: str
    feature_hash: str
    fit_hash: str
    age_status: str
    variance: float | None
    abstention: str | None

    def __post_init__(self):
        if self.target != "trade_log_rv_24h" or self.horizon_ms != DAY:
            raise ValueError("incompatible risk target")
        if (
            self.available_ms > self.origin_ms
            or self.feature_end_ms + DELAY >= self.origin_ms
        ):
            raise ValueError("future/tied feature availability")
        if self.training_cutoff_ms > self.origin_ms:
            raise ValueError("future fit cutoff")
        if (
            self.max_label_maturity_ms is not None
            and self.max_label_maturity_ms >= self.training_cutoff_ms
        ):
            raise ValueError("immature fit label")
        if self.expires_ms <= self.origin_ms:
            raise ValueError("invalid forecast lifetime")
        if (self.variance is None) != (self.abstention is not None):
            raise ValueError("variance xor explicit abstention required")
        if self.variance is not None and (
            not np.isfinite(self.variance) or self.variance <= 0
        ):
            raise ValueError("finite positive variance required")
        for h in (self.source_hash, self.feature_hash, self.fit_hash):
            if len(h) != 64 or any(c not in "0123456789abcdef" for c in h):
                raise ValueError("invalid provenance hash")

    def eligible(self, decision_ms):
        return (
            self.variance is not None
            and self.available_ms <= decision_ms
            and self.origin_ms <= decision_ms < self.expires_ms
        )


class ArchivedProvider:
    """No fitting. Historical availability is explicitly modeled, never observed."""

    def __init__(self, root, instruments):
        root = Path(root)
        self.instruments = instruments
        self.rows, self.sources = {}, {}
        for sample, name, lo, hi in [
            ("cross", "cross", "2026-04-07", "2026-10-31"),
            ("crypto2025", "legacy", "2025-01-01", "2025-12-31"),
        ]:
            path = root / f"{name}.parquet"
            frame = pd.read_parquet(path)
            start, end = (
                int(pd.Timestamp(d, tz="UTC").timestamp() * 1000) for d in (lo, hi)
            )
            frame = frame[frame.origin.between(start, end)]
            self.rows[sample] = {
                (r["symbol"], int(r["origin"])): r for r in frame.to_dict("records")
            }
            self.sources[sample] = file_hash(path)
        self.fits = {
            digest({"source": r["source_hash"], "fit": r}): r
            for r in map(json.loads, (root / "fits.jsonl").read_text().splitlines())
        }
        daily = pd.read_parquet(root / "daily_examples.parquet")
        self.eligible_days = {
            s: np.sort(g[g.target_valid].maturity.to_numpy())
            for s, g in daily.groupby("symbol")
        }

    def forecast(self, sample, symbol, origin, policy):
        row = self.rows[sample].get((symbol, origin))
        meta = self.instruments[symbol]
        launch = meta.get("launch_ms")
        reason, age_status = None, "verified_listing"
        model = {"R0": "V0ewma", "R1": "V1", "R2": "V3"}[policy]
        if policy == "R2":
            if launch is None:
                count = np.searchsorted(
                    self.eligible_days.get(symbol, []), origin, side="left"
                )
                age_status = "unknown_listing_history_based"
                model = "V1"
                if meta["asset_class"] != "crypto" or count < 120:
                    reason = "insufficient_verified_age_or_history"
            else:
                latest = launch + (meta.get("launch_uncertainty_seconds") or 0) * 1000
                if origin - latest >= 120 * DAY:
                    model = "V1"
                elif origin - launch >= 120 * DAY:
                    reason = "ambiguous_120_day_threshold"
        fit_key = row.get(model + "_fit", "") if row else ""
        fit = self.fits.get(fit_key)
        if row is None:
            reason = reason or "missing_archived_row"
        value = row.get(model, np.nan) if row else np.nan
        if not np.isfinite(value) or value <= 0:
            reason = reason or "selected_forecast_unavailable"
        if model != "V0ewma" and not fit:
            reason = reason or "missing_fit_record"
        # Hash only decision inputs; outcomes never enter features or state identities.
        feature = {
            k: (float(row[k]) if row and np.isfinite(row[k]) else None)
            for k in ("x0", "x1", "x2", "last", "ewma")
        }
        cutoff = int(fit["cutoff"]) if fit else origin
        return RiskForecast(
            meta["venue"],
            meta["namespace"],
            symbol,
            policy,
            model,
            "trade_log_rv_24h",
            origin,
            DAY,
            origin - HOUR,
            origin,
            "modeled_5min_bars_monthly_fit_at_cutoff_archive_receipt_not_live",
            cutoff,
            int(fit["max_maturity"]) if fit else None,
            origin + DAY,
            self.sources[sample],
            digest(feature),
            digest(fit) if fit else digest({"EWMA_state": feature}),
            age_status,
            None if reason else float(value),
            reason,
        )


class NativeRiskPanel:
    def __init__(self, normalized, instruments):
        frame = normalized.copy()
        valid = (
            (frame.volume > 0)
            & (frame.trades > 0)
            & np.isfinite(frame.close)
            & (frame.close > 0)
        )
        for symbol, meta in instruments.items():
            if meta.get("launch_ms") is not None:
                latest = (
                    meta["launch_ms"]
                    + (meta.get("launch_uncertainty_seconds") or 0) * 1000
                )
                valid &= (frame.symbol != symbol) | (frame.boundary_ms > latest)
        frame["eligible_close"] = frame.close.where(valid)
        self.prices = frame.pivot(
            index="boundary_ms", columns="symbol", values="eligible_close"
        ).sort_index()
        self.prices = self.prices.reindex(
            np.arange(self.prices.index.min(), self.prices.index.max() + HOUR, HOUR)
        )
        self.returns = np.log(self.prices).diff()
        self._daily = {}

    def daily(self, symbols):
        key = tuple(symbols)
        if key in self._daily:
            return self._daily[key]
        returns = self.returns[list(key)]
        result = {}
        first = int(((returns.index.min() + DAY - 1) // DAY) * DAY)
        for t in range(first, int(returns.index.max()), DAY):
            x = returns.reindex(np.arange(t + HOUR, t + DAY + HOUR, HOUR)).to_numpy()
            if x.shape == (24, len(key)) and np.isfinite(x).all():
                result[t] = x.T @ x
        self._daily[key] = result
        return result

    def correlation(self, symbols, origin):
        matrices = self.daily(symbols)
        times = sorted(t for t in matrices if t + DAY + DELAY < origin)[-60:]
        if len(times) < 30:
            return None, times
        s = np.mean([matrices[t] for t in times], axis=0)
        scale = np.sqrt(np.diag(s))
        if not np.isfinite(s).all() or np.any(scale <= 0):
            return None, times
        r = s / np.outer(scale, scale)
        r = 0.8 * r + 0.2 * np.eye(len(symbols))
        covariance(np.ones(len(symbols)), r)
        return r, times

    def signs(self, symbols, origin):
        times = np.arange(origin - HOUR - 60 * DAY, origin, HOUR)
        x = self.prices.reindex(times)[list(symbols)].to_numpy()
        valid = np.isfinite(x).all(axis=0)
        return np.where(valid, np.sign(np.log(x[-1] / x[0])), 0.0)


def covariance(variances, correlation):
    v, r = np.asarray(variances, float), np.asarray(correlation, float)
    if v.ndim != 1 or r.shape != (len(v), len(v)) or len(v) == 0:
        raise ValueError("covariance dimension mismatch")
    if not np.isfinite(v).all() or np.any(v <= 0) or not np.isfinite(r).all():
        raise ValueError("invalid variance/correlation")
    if not np.allclose(r, r.T, atol=1e-12) or not np.allclose(np.diag(r), 1):
        raise ValueError("invalid correlation symmetry/diagonal")
    if np.linalg.eigvalsh(r).min() < -1e-10:
        raise ValueError("non-PSD correlation")
    return r * np.outer(np.sqrt(v), np.sqrt(v))


def forecast_record(forecast):
    return asdict(forecast)
