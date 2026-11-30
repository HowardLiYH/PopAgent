"""Causal competence estimates and reversible fixed-registry activation."""

from copy import deepcopy
import numpy as np
from .learning import OnlineAggregator, normalize
from .provenance import digest


def context_bin(context):
    x = np.asarray(context, dtype=float)
    if x.shape != (3,) or not np.isfinite(x).all():
        raise ValueError("three finite causal context entries required")
    return int(x[1] > 0) + 2 * int(x[2] > 0.5)


class CompetenceMemory:
    """Fixed-version evidence; uncertainty here is descriptive, not inferential."""

    def __init__(
        self,
        registry,
        instrument,
        target_id="mark_return_4h",
        horizon_seconds=14400,
        decay=0.995,
        prior_mass=20.0,
    ):
        self.registry = tuple(tuple(v) for v in registry)
        if len(set(self.registry)) != len(self.registry) or not self.registry:
            raise ValueError("unique fixed expert versions required")
        if (
            not np.isfinite(decay)
            or not np.isfinite(prior_mass)
            or not 0 < decay <= 1
            or prior_mass <= 0
        ):
            raise ValueError("invalid competence prior/decay")
        self.instrument = instrument
        self.target_id, self.horizon = target_id, horizon_seconds
        self.decay, self.prior_mass = decay, prior_mass
        self.context_version = "two-thresholds-v1"
        self.keys = {
            bucket: tuple(
                (
                    digest(self.instrument),
                    self.target_id,
                    self.horizon,
                    self.context_version,
                    bucket,
                    *entry,
                )
                for entry in self.registry
            )
            for bucket in (None, 0, 1, 2, 3)
        }
        self.stats = {}
        self.evidence = []
        self.seen = set()

    def key(self, index, bucket):
        return self.keys[bucket][index]

    def validate(self, forecasts):
        if len(forecasts) != len(self.registry):
            raise ValueError("competence registry mismatch")
        for j, f in enumerate(forecasts):
            if f is not None and (
                (f.expert_id, f.expert_version) != self.registry[j]
                or f.instrument != self.instrument
                or f.target_id != self.target_id
                or f.horizon_seconds != self.horizon
            ):
                raise ValueError("incompatible competence evidence/version")

    def estimate(self, bucket=None):
        values = []
        for j in range(len(self.registry)):
            global_stats = self.stats.get(self.key(j, None))
            global_mean = (
                global_stats["sum"] / global_stats["mass"] if global_stats else 0.0
            )
            local = self.stats.get(self.key(j, bucket)) if bucket is not None else None
            values.append(
                (local["sum"] + self.prior_mass * global_mean)
                / (local["mass"] + self.prior_mass)
                if local
                else global_mean
            )
        return np.asarray(values)

    def observe(self, forecasts, context, losses, outcome, scored_ms):
        self.validate(forecasts)
        bucket = context_bin(context)
        if type(scored_ms) is not int or not outcome.available_ms < scored_ms:
            raise ValueError("competence outcome not mature")
        losses = np.asarray(losses, dtype=float)
        if (
            losses.shape != (len(forecasts),)
            or not np.isfinite(losses).all()
            or np.any((losses < 0) | (losses > 1))
        ):
            raise ValueError("bounded finite competence loss required")
        for f in forecasts:
            if f is not None and (
                (f.forecast_id, outcome.outcome_id) in self.seen
                or f.instrument != outcome.instrument
                or f.asof_ms != outcome.start_ms
                or f.target_id != outcome.target_id
                or f.horizon_seconds != outcome.horizon_seconds
            ):
                raise ValueError("duplicate or mismatched competence evidence")
        observed = np.array([f is not None for f in forecasts])
        values = np.array(
            [f.distribution.mean if f is not None else 0.0 for f in forecasts]
        )
        expected = np.clip((values - outcome.value) / 0.02, -1, 1) ** 2
        if not np.allclose(losses[observed], expected[observed], atol=1e-12, rtol=0):
            raise ValueError("competence loss differs from forecast/outcome")
        for j, f in enumerate(forecasts):
            if f is None:
                continue
            loss = float(losses[j])
            if not np.isfinite(loss) or not 0 <= loss <= 1:
                raise ValueError("bounded finite competence loss required")
            for key in (self.key(j, None), self.key(j, bucket)):
                old = self.stats.get(
                    key,
                    {
                        "mass": 0.0,
                        "squared_mass": 0.0,
                        "sum": 0.0,
                        "sum2": 0.0,
                        "observations": 0,
                    },
                )
                self.stats[key] = {
                    "mass": self.decay * old["mass"] + 1,
                    "squared_mass": self.decay**2 * old["squared_mass"] + 1,
                    "sum": self.decay * old["sum"] + loss,
                    "sum2": self.decay * old["sum2"] + loss * loss,
                    "observations": old["observations"] + 1,
                    "last_scored_ms": scored_ms,
                }
            self.evidence.append(
                {
                    "evidence_id": digest(
                        (f.forecast_id, outcome.outcome_id, self.context_version)
                    ),
                    "forecast_id": f.forecast_id,
                    "outcome_id": outcome.outcome_id,
                    "expert_id": f.expert_id,
                    "expert_version": f.expert_version,
                    "context_bin": bucket,
                    "scaled_clipped_loss": loss,
                    "scored_ms": scored_ms,
                    "outcome_available_ms": outcome.available_ms,
                }
            )
            self.seen.add((f.forecast_id, outcome.outcome_id))

    def snapshot(self):
        rows = []
        for key, stats in sorted(self.stats.items(), key=lambda item: repr(item[0])):
            mean = stats["sum"] / stats["mass"]
            rows.append(
                {
                    "key": key,
                    **stats,
                    "effective_count": stats["mass"] ** 2 / stats["squared_mass"],
                    "weighted_loss_variance": max(
                        0.0, stats["sum2"] / stats["mass"] - mean * mean
                    ),
                }
            )
        return {
            "registry": self.registry,
            "instrument": self.instrument,
            "target_id": self.target_id,
            "horizon_seconds": self.horizon,
            "context_version": self.context_version,
            "decay": self.decay,
            "prior_mass": self.prior_mass,
            "statistics": rows,
            "evidence_count": len(self.evidence),
            "evidence_sha256": digest(self.evidence),
        }


class MemoryAggregator(OnlineAggregator):
    def __init__(self, registry, instrument, use_memory=True):
        super().__init__(len(registry), "fixed_share")
        self.memory = CompetenceMemory(registry, instrument)
        self.use_memory = use_memory

    def predict(self, key, forecasts, context, decision_ms, active_mask=None):
        self.memory.validate(forecasts)
        bucket = context_bin(context)
        observed = np.array([f is not None for f in forecasts])
        active = (
            observed.copy()
            if active_mask is None
            else np.asarray(active_mask, dtype=bool)
        )
        if active.shape != observed.shape or np.any(active & ~observed):
            raise ValueError("active experts must be observed")
        super().predict(key, forecasts, context, decision_ms)
        logits = self.log_weights - (
            self.memory.estimate(bucket) if self.use_memory else 0
        )
        weights = normalize(logits, active)
        record = self.pending[key]
        prediction = float(weights @ record["values"])
        record["weights"], record["prediction"] = weights.copy(), prediction
        return prediction, weights.copy()

    def update(self, key, outcome, now_ms):
        record = self.pending.get(key)
        losses = super().update(key, outcome, now_ms)
        self.memory.observe(
            record["forecasts"], record["context"], losses, outcome, now_ms
        )
        return losses


class ReversibleArchive:
    """Activation decisions see past competence and current availability only."""

    MODES = ("fixed", "pruned", "random", "round_robin", "archive", "memory_archive")

    def __init__(self, snapshots, mode, seed, pruned=None):
        if mode not in self.MODES or len(snapshots) != 6:
            raise ValueError("six fixed experts and declared archive mode required")
        self.snapshots = deepcopy(tuple(snapshots))
        self.snapshot_hashes = tuple(digest(s) for s in self.snapshots)
        self.mode = mode
        self.rng = np.random.default_rng(seed)
        self.pruned = tuple((0, 1, 2) if pruned is None else pruned)
        if len(set(self.pruned)) != 3 or any(j not in range(6) for j in self.pruned):
            raise ValueError("three unique pruned registry members required")
        self.active = tuple(range(6))
        self.transitions = []
        self.active_jobs = self.shadow_jobs = 0

    def select(self, t, available, global_loss, local_loss):
        available = np.asarray(available, dtype=bool)
        if available.shape != (6,):
            raise ValueError("availability mask mismatch")
        if t < 128:
            active = np.flatnonzero(available).tolist()
            shadow = []
        else:
            eligible = np.flatnonzero(available).tolist()

            def rotate(j):
                return (j - t) % 6

            if self.mode == "fixed":
                order = [j for j in (0, 1, 2) if available[j]]
            elif self.mode == "pruned":
                order = [j for j in self.pruned if available[j]]
            elif self.mode == "random":
                order = self.rng.permutation(eligible).tolist()
            elif self.mode == "round_robin":
                order = sorted(eligible, key=rotate)
            else:
                scores = np.asarray(
                    local_loss if self.mode == "memory_archive" else global_loss
                )
                if scores.shape != (6,) or not np.isfinite(scores).all():
                    raise ValueError("invalid past competence")
                order = sorted(eligible, key=lambda j: (scores[j], rotate(j)))
            active = order[:3]
            inactive = [j for j in eligible if j not in active]
            shadow = sorted(inactive, key=rotate)[:1]
        selected = tuple(sorted(active))
        if selected != self.active:
            for j in sorted(set(self.active) - set(selected)):
                self.transitions.append(
                    {
                        "clock": t,
                        "expert": j,
                        "action": "dormant",
                        "checkpoint_sha256": self.snapshot_hashes[j],
                    }
                )
            for j in sorted(set(selected) - set(self.active)):
                self.transitions.append(
                    {
                        "clock": t,
                        "expert": j,
                        "action": "reactivate",
                        "checkpoint_sha256": self.snapshot_hashes[j],
                    }
                )
            self.active = selected
        self.active_jobs += len(active)
        self.shadow_jobs += len(shadow)
        mask = np.zeros(6, dtype=bool)
        mask[active] = True
        computed = mask.copy()
        computed[shadow] = True
        return mask, computed

    def restore_expert(self, index):
        snapshot = deepcopy(self.snapshots[index])
        if digest(snapshot) != self.snapshot_hashes[index]:
            raise ValueError("archive corruption")
        return snapshot
