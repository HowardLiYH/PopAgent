"""Disabled-by-default, local append-only forecast evidence; no data collectors."""

import fcntl
from datetime import datetime
import json
import math
import os
from pathlib import Path

from ...provenance import canonical, digest
from ..panel import DAY, HOUR, DELAY


class DisabledLogger(RuntimeError):
    pass


class ForecastLog:
    def __init__(self, path, *, enabled=False, synthetic=False):
        self.path = Path(path)
        self.enabled = enabled
        self.synthetic = synthetic

    def _read(self, handle):
        handle.seek(0)
        text = handle.read()
        rows = []
        seen = {}
        previous = "0" * 64
        if text and not text.endswith("\n"):
            raise ValueError("incomplete durable journal; manual recovery required")
        for line in text.splitlines():
            row = json.loads(line)
            body = {k: v for k, v in row.items() if k != "hash"}
            if (
                row["previous"] != previous
                or row["sequence"] != len(rows)
                or digest(body) != row["hash"]
            ):
                raise ValueError("broken append-only chain")
            identity = row["record"]["id"]
            if identity in seen:
                raise ValueError("duplicate journal identity")
            seen[identity] = row["record"]
            previous = row["hash"]
            rows.append(row)
        return rows, seen, previous

    def records(self):
        if not self.path.exists():
            return []
        with self.path.open() as handle:
            return self._read(handle)[0]

    def append(self, record):
        if not self.enabled:
            raise DisabledLogger(
                "logging disabled; separate activation approval required"
            )
        if record.get("synthetic") != self.synthetic:
            raise ValueError("synthetic/prospective evidence cannot mix")
        if any(p.is_symlink() for p in (self.path, *self.path.parents)):
            raise ValueError("unsafe log path")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive lock covers revalidation and append: stale process state cannot fork the chain.
        with self.path.open("a+", encoding="utf-8") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            rows, seen, previous = self._read(handle)
            if record["id"] in seen:
                old = seen[record["id"]]
                if (
                    old.get("synthetic") == record.get("synthetic")
                    and "slot" in old
                    and old.get("slot") == record.get("slot")
                ):
                    return False  # Preserve first on-time/missed status across later retries.

                def immutable(value):
                    return {k: v for k, v in value.items() if k != "recorded_ms"}

                if immutable(old) != immutable(record):
                    raise ValueError("conflicting immutable record")
                return False
            body = {"sequence": len(rows), "previous": previous, "record": record}
            body["hash"] = digest(body)
            handle.seek(0, os.SEEK_END)
            handle.write(canonical(body) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        return True

    def slot(self, slot, now_ms):
        if not self.enabled:
            raise DisabledLogger(
                "logging disabled; separate activation approval required"
            )
        previous = [
            r["record"]
            for r in self.records()
            if r["record"]["id"] == "slot:" + slot["slot_id"]
        ]
        if previous:
            if (
                previous[0].get("slot") != slot
                or previous[0]["synthetic"] != self.synthetic
            ):
                raise ValueError("conflicting immutable record")
            return False
        start = slot["target_start_ms"]
        end = slot["target_end_ms"]
        reasons = []
        if not self.synthetic:
            reservation_path = (
                Path(__file__).resolve().parents[4]
                / "configs/v2/experiments/confirmation_reservation.json"
            )
            reservation = json.loads(reservation_path.read_text())
            lo = int(
                datetime.fromisoformat(
                    reservation["start_utc"].replace("Z", "+00:00")
                ).timestamp()
                * 1000
            )
            hi = int(
                datetime.fromisoformat(
                    reservation["end_utc_exclusive"].replace("Z", "+00:00")
                ).timestamp()
                * 1000
            )
            if start < hi and end > lo:
                raise DisabledLogger("reserved interval remains locked")
        if end - start != DAY or slot["feature_end_ms"] != start - HOUR:
            raise ValueError("incompatible target/features")
        if set(slot["forecasts"]) != {"R0", "R1", "R2"}:
            raise ValueError("all fixed risk policies required")
        if set(slot["portfolio_targets"]) != {
            f"{p}_{r}" for p in ("P1", "P2") for r in ("R0", "R1", "R2")
        }:
            raise ValueError("all direction/risk targets required")
        if (
            not slot.get("source_hashes")
            or not slot.get("permissions")
            or not slot.get("source_receipts")
        ):
            raise ValueError("source provenance and rights required")
        if not slot["process_start_ms"] <= slot["process_complete_ms"] <= now_ms:
            raise ValueError("invalid processing clocks")
        if now_ms >= start or slot["process_complete_ms"] >= start:
            reasons.append("late_record_or_processing")
        if slot["feature_end_ms"] + DELAY >= slot["process_start_ms"]:
            reasons.append("feature_not_ready")
        for clock in slot["source_receipts"]:
            if (
                not clock["provider_event_ms"]
                <= clock["modeled_available_ms"]
                <= clock["actual_received_ms"]
                <= slot["process_start_ms"]
            ):
                reasons.append("late_or_invalid_receipt")
        for policy, f in slot["forecasts"].items():
            if not f.get("fit_hash") or not f.get("forecast_id"):
                raise ValueError("forecast identity required")
            if (
                f["training_cutoff_ms"] > slot["process_start_ms"]
                or f["max_label_maturity_ms"] >= f["training_cutoff_ms"]
            ):
                reasons.append("immature_or_late_fit")
            variance = f.get("variance")
            if variance is None:
                if not f.get("abstention"):
                    raise ValueError("explicit missing forecast reason required")
            elif not math.isfinite(variance) or variance <= 0 or f.get("abstention"):
                raise ValueError("invalid variance forecast")
        for target in slot["portfolio_targets"].values():
            if not target.get("risk_decision"):
                raise ValueError("independent risk decision required")
            values = list(target["weights"].values())
            if (
                any(not math.isfinite(v) for v in values)
                or sum(abs(v) for v in values) > 1 + 1e-12
            ):
                raise ValueError("invalid target weights")
        return self.append(
            {
                "id": "slot:" + slot["slot_id"],
                "kind": "missed_slot" if reasons else "forecast_slot",
                "synthetic": self.synthetic,
                "recorded_ms": now_ms,
                "reasons": sorted(set(reasons)),
                "slot": slot,
                "scientific_evaluation": "locked",
            }
        )

    def outcome(self, slot_id, target, available_ms, now_ms, source_hash):
        rows = self.records()
        matches = [r["record"] for r in rows if r["record"]["id"] == "slot:" + slot_id]
        if len(matches) != 1 or matches[0]["kind"] != "forecast_slot":
            raise ValueError("no on-time forecast to score")
        slot = matches[0]["slot"]
        if available_ms < slot["target_end_ms"] + DELAY or not available_ms < now_ms:
            raise ValueError("outcome not strictly mature/available")
        if not math.isfinite(target) or target < 0 or not source_hash:
            raise ValueError("invalid target provenance")
        if not self.synthetic:
            raise DisabledLogger("actual outcome evaluation remains separately locked")
        losses = {}
        for policy, forecast in slot["forecasts"].items():
            f = forecast["variance"]
            if f is not None:
                losses[policy] = {
                    "raw_qlike": math.log(f) + target / f,
                    "normalized_qlike": target / f - math.log(target / f) - 1
                    if target > 0
                    else None,
                }
        record = {
            "id": "outcome:" + slot_id,
            "kind": "synthetic_mature_outcome",
            "synthetic": True,
            "slot_id": slot_id,
            "recorded_ms": now_ms,
            "target": target,
            "available_ms": available_ms,
            "source_hash": source_hash,
            "losses": losses,
        }
        return self.append(record)


def synthetic_slot():
    # Fixed dated fixture, never fetched from an exchange or opened reserve.
    start = 1796428800000  # December 5, 2026 00:00 UTC
    return {
        "slot_id": "synthetic-20261205",
        "target_start_ms": start,
        "target_end_ms": start + DAY,
        "feature_end_ms": start - HOUR,
        "process_start_ms": start - 120000,
        "process_complete_ms": start - 60000,
        "source_hashes": ["a" * 64],
        "permissions": ["synthetic_fixture_only"],
        "source_receipts": [
            {
                "provider_event_ms": start - HOUR - 1,
                "modeled_available_ms": start - HOUR + DELAY,
                "actual_received_ms": start - HOUR + DELAY + 1000,
            }
        ],
        "forecasts": {
            p: {
                "forecast_id": digest(("fixture", p, start)),
                "fit_hash": "b" * 64,
                "training_cutoff_ms": start - DAY,
                "max_label_maturity_ms": start - 2 * DAY,
                "variance": 0.001,
                "abstention": None,
            }
            for p in ("R0", "R1", "R2")
        },
        "portfolio_targets": {
            f"{p}_{r}": {
                "weights": {"SYNTHETIC": 0.1 if p == "P1" else -0.1},
                "risk_decision": "synthetic_independent_approved",
            }
            for p in ("P1", "P2")
            for r in ("R0", "R1", "R2")
        },
    }
