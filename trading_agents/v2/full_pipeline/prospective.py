"""Synthetic prospective-clock checks over the protected XP append-only journal.

There is deliberately no live activation path in this readiness module.
"""

from dataclasses import asdict
import math
from pathlib import Path

from ..cross_asset.xpr.forward import ForecastLog, DisabledLogger
from ..cross_asset.xpr.risk import RiskForecast
from ..provenance import digest, canonical
from .capabilities import ForecastPacket, default_registry


class ReadinessLog:
    def __init__(self, path, *, enabled=False, synthetic=False, registry=None):
        if enabled and not synthetic:
            raise DisabledLogger(
                "actual logging requires a separately approved implementation/protocol"
            )
        self.log = ForecastLog(path, enabled=enabled, synthetic=synthetic)
        self.registry = registry or default_registry()

    def _guard(self):
        if not self.log.enabled or not self.log.synthetic:
            raise DisabledLogger("readiness logging disabled; synthetic fixtures only")
        if (
            Path(self.log.path).exists()
            and Path(self.log.path).stat().st_size > 1000000
        ):
            raise BufferError("readiness fixture journal cap")

    def _append(self, record):
        # Bound each supplied record as well as the resulting fixture journal.
        size = len(canonical(record).encode())
        existing = self.log.path.stat().st_size if self.log.path.exists() else 0
        if size > 100000 or existing + size + 1000 > 1000000:
            raise BufferError("readiness fixture journal cap")
        return self.log.append(record)

    def slot(
        self,
        identifier,
        origin_ms,
        packets,
        source_clocks,
        process_start_ms,
        process_end_ms,
        now_ms,
    ):
        self._guard()
        times = [origin_ms, process_start_ms, process_end_ms, now_ms]
        if (
            any(type(t) is not int for t in times)
            or not process_start_ms <= process_end_ms <= now_ms
        ):
            raise ValueError("invalid processing clocks")
        if not identifier or not isinstance(identifier, str):
            raise ValueError("slot identity required")
        reasons = []
        if now_ms >= origin_ms:
            reasons.append("missed_deadline")
        if not source_clocks or not packets:
            reasons.append("missing_inputs")
        hashes = set()
        for clock in source_clocks:
            keys = ("event_ms", "published_ms", "received_ms")
            values = [clock.get(k) for k in keys]
            if (
                clock.get("availability_basis") != "observed"
                or not clock.get("permission")
                or len(clock.get("source_hash", "")) != 64
            ):
                reasons.append("unverified_source_clock_or_rights")
            elif (
                any(type(t) is not int for t in values)
                or not values[0] <= values[1] <= values[2] <= process_start_ms
            ):
                reasons.append("late_disclosure_or_receipt")
            else:
                hashes.add(clock["source_hash"])
        validated = []
        seen = set()
        for value in packets:
            packet = ForecastPacket(
                **{**value, "forecast": RiskForecast(**value["forecast"])}
            )
            key = (
                packet.capability,
                packet.forecast.instrument_id,
                packet.forecast.target,
                packet.forecast.horizon_ms,
            )
            if key in seen:
                raise ValueError("duplicate forecast target")
            seen.add(key)
            try:
                f = packet.validate(self.registry, process_end_ms, ["BTCUSDT"], True)
            except ValueError as exc:
                reasons.append("invalid_or_late_forecast:" + str(exc))
                continue
            if (
                f.origin_ms != origin_ms
                or f.source_hash not in hashes
                or f.training_cutoff_ms > process_start_ms
            ):
                reasons.append("unavailable_forecast_provenance")
            validated.append(asdict(packet))
        if not any(p["capability"] == "price_ewma" for p in validated):
            reasons.append("mandatory_price_absent")
        body = dict(
            id="readiness-slot:" + identifier,
            kind="missed_slot" if reasons else "forecast_slot",
            synthetic=True,
            recorded_ms=now_ms,
            origin_ms=origin_ms,
            packets=validated,
            supplied_packets_hash=digest(packets),
            source_clocks=source_clocks,
            process_start_ms=process_start_ms,
            process_end_ms=process_end_ms,
            reasons=sorted(set(reasons)),
            registry_hash=self.registry.fingerprint,
            scientific_evaluation="locked",
            optional_domains="disabled; no invented forecasts",
        )
        old = [
            r["record"] for r in self.log.records() if r["record"]["id"] == body["id"]
        ]
        if old:
            # Preserve the original decision including missed status; new data cannot backfill it.
            def immutable(r):
                return {
                    k: v
                    for k, v in r.items()
                    if k not in ("recorded_ms", "reasons", "kind")
                }

            if immutable(old[0]) != immutable(body):
                raise ValueError("conflicting immutable slot")
            return False
        rows = self.log.records()
        if rows and now_ms < rows[-1]["record"]["recorded_ms"]:
            raise ValueError("out-of-order arrival")
        return self._append(body)

    def outcome(self, identifier, value, available_ms, now_ms, source_hash):
        self._guard()
        rows = self.log.records()
        found = [
            r["record"]
            for r in rows
            if r["record"]["id"] == "readiness-slot:" + identifier
        ]
        if len(found) != 1 or found[0]["kind"] != "forecast_slot":
            raise ValueError("no on-time immutable prediction")
        slot = found[0]
        ends = [
            slot["origin_ms"] + p["forecast"]["horizon_ms"] for p in slot["packets"]
        ]
        if (
            type(available_ms) is not int
            or type(now_ms) is not int
            or not max(ends) + 300000 <= available_ms < now_ms
        ):
            raise ValueError("outcome not mature and available")
        if not math.isfinite(value) or value < 0 or len(source_hash) != 64:
            raise ValueError("invalid outcome provenance")
        record = dict(
            id="readiness-outcome:" + identifier,
            kind="synthetic_mature_outcome",
            synthetic=True,
            recorded_ms=now_ms,
            value=value,
            available_ms=available_ms,
            source_hash=source_hash,
            slot_hash=digest(slot),
            losses=[
                math.log(p["forecast"]["variance"]) + value / p["forecast"]["variance"]
                for p in slot["packets"]
            ],
        )
        if (
            not any(r["record"]["id"] == record["id"] for r in rows)
            and now_ms < rows[-1]["record"]["recorded_ms"]
        ):
            raise ValueError("out-of-order outcome arrival")
        return self._append(record)
