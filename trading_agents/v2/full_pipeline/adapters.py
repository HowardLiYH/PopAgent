"""Explicit variance adapters; context features never become implicit mean returns."""

from dataclasses import asdict
import math

from ..provenance import digest
from ..cross_asset.xpr.risk import RiskForecast
from .capabilities import ForecastPacket, DAY


def variance_packet(
    registry,
    symbol,
    origin,
    value,
    *,
    source_hash,
    feature_hash,
    feature_end,
    available_ms,
    training_cutoff=None,
    max_label_maturity=None,
    capability="price_ewma",
    inference_seconds=None,
):
    cap = registry.entries[capability]
    forecast = RiskForecast(
        "binance",
        "um",
        symbol,
        "research_control",
        cap.model_version,
        cap.target,
        origin,
        cap.horizon_ms,
        feature_end,
        available_ms,
        "explicit retrospective or synthetic clock; never observed live without receipt evidence",
        available_ms if training_cutoff is None else training_cutoff,
        max_label_maturity,
        origin + DAY,
        source_hash,
        feature_hash,
        cap.checkpoint,
        "declared_scope",
        value,
        None,
    )
    return asdict(
        ForecastPacket(
            capability, registry.fingerprint, forecast, cap.units, inference_seconds
        )
    )


def ewma_daily(values):
    """Same daily-RV update as XV; finite contiguous observations only."""
    if not values or any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("finite contiguous daily variance history required")
    state = values[0]
    for value in values[1:]:
        state = 0.94 * state + 0.06 * value
    return max(state, 1e-12)


def ewma_feature_packet(registry, symbol, origin, history):
    """History rows carry each trailing RV window's end; no unclocked scalar input."""
    rows = sorted(history, key=lambda r: r["feature_end_ms"])
    if (
        not rows
        or rows[-1]["feature_end_ms"] != origin - 3600000
        or any(
            b["feature_end_ms"] - a["feature_end_ms"] != DAY
            for a, b in zip(rows, rows[1:])
        )
        or any(
            r["available_ms"] >= origin
            or r["available_ms"] < r["feature_end_ms"] + 300000
            for r in rows
        )
    ):
        raise ValueError("gapped/stale/unavailable variance history")
    return variance_packet(
        registry,
        symbol,
        origin,
        ewma_daily([r["value"] for r in rows]),
        source_hash=digest([r["source_hash"] for r in rows]),
        feature_hash=digest(rows),
        feature_end=rows[-1]["feature_end_ms"],
        available_ms=origin - 1,
    )
