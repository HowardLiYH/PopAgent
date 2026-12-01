"""Frozen M5 routing study: observed budgets are distinct from inference cost."""

import time
import numpy as np
from .competence import MemoryAggregator, ReversibleArchive, context_bin
from .learning import OnlineAggregator, switching_oracle
from .provenance import digest
from .structural_study import recovery
from .synthetic import generate, forecasts_at, outcome_at, INSTRUMENT, HOUR

REGISTRY = tuple((f"specialist-{j}", "generator-v1") for j in range(6))


def routing_case(seed, family, trace=False, stream=None):
    stream = generate(seed, family) if stream is None else stream
    n = len(stream.outcomes)
    models = {
        name: OnlineAggregator(6, name)
        for name in ("fixed_share", "rolling", "discounted", "contextual")
    }
    models["memory"] = MemoryAggregator(REGISTRY, INSTRUMENT)
    snapshots = [
        dict(expert_id=e, version=v, generator_column=j)
        for j, (e, v) in enumerate(REGISTRY)
    ]
    archives = {}
    for name in ReversibleArchive.MODES:
        models[name] = MemoryAggregator(
            REGISTRY, INSTRUMENT, use_memory=name == "memory_archive"
        )
        archives[name] = ReversibleArchive(snapshots, name, seed + 50000)
    predictions = {name: np.zeros(n) for name in models}
    weights = {name: np.zeros((n, 6)) for name in models}
    observed = {name: np.zeros((n, 6), dtype=bool) for name in models}
    active_masks = {name: np.zeros((n, 6), dtype=bool) for name in models}
    cpu = {name: {"warmup": 0.0, "test": 0.0, "drain": 0.0} for name in models}
    for t in range(n):
        clock = t * HOUR + 2
        forecasts = forecasts_at(stream, t)
        outcome = outcome_at(stream, t - 4) if t >= 4 else None
        if t == 128:
            errors = (stream.predictions[:92] - stream.outcomes[:92, None]) ** 2
            count = stream.mask[:92].sum(axis=0)
            scores = np.divide(
                np.where(stream.mask[:92], errors, 0).sum(axis=0),
                count,
                out=np.full(6, np.inf),
                where=count > 0,
            )
            archives["pruned"].pruned = tuple(
                int(j) for j in np.argsort(scores, kind="stable")[:3]
            )
        for name, gate in models.items():
            start = time.process_time()
            if outcome is not None:
                gate.update(str(t - 4), outcome, clock)
            active = stream.mask[t].copy()
            computed = active.copy()
            if name in archives:
                active, computed = archives[name].select(
                    t,
                    stream.mask[t],
                    gate.memory.estimate(),
                    gate.memory.estimate(context_bin(stream.contexts[t])),
                )
            actual = tuple(f if computed[j] else None for j, f in enumerate(forecasts))
            args = {"active_mask": active} if name in archives else {}
            predictions[name][t], weights[name][t] = gate.predict(
                str(t), actual, stream.contexts[t], clock, **args
            )
            cpu[name]["warmup" if t < 128 else "test"] += time.process_time() - start
            observed[name][t], active_masks[name][t] = computed, active
    # Drain only after the last prediction; no post-horizon label affects a forecast.
    for t in range(n, n + 4):
        for name, gate in models.items():
            before = time.process_time()
            gate.update(str(t - 4), outcome_at(stream, t - 4), t * HOUR + 2)
            cpu[name]["drain"] += time.process_time() - before
    expert_loss = np.minimum(
        (stream.predictions[128:] - stream.outcomes[128:, None]) ** 2 / 0.0004, 1
    )
    oracle = switching_oracle(np.where(stream.mask[128:], expert_loss, 1), 2)
    metrics = {}
    details = {}
    for name, gate in models.items():
        values, w = predictions[name], weights[name]
        errors = (values[128:] - stream.outcomes[128:]) ** 2
        obs, active = observed[name], active_masks[name]
        if (
            np.any(w[~active] != 0)
            or np.any(active & ~obs)
            or np.any(obs & ~stream.mask)
        ):
            raise ValueError("observed/active/weight separation violated")
        if name in archives and (
            np.any(obs[128:].sum(axis=1) > 4) or np.any(active[128:].sum(axis=1) > 3)
        ):
            raise ValueError("archive budget exceeded")
        if gate.pending or len(gate.scored) != n:
            raise ValueError("feedback not applied exactly once")
        evidence_count = (
            len(gate.memory.evidence)
            if isinstance(gate, MemoryAggregator)
            else int(obs.sum())
        )
        if evidence_count != int(obs.sum()):
            raise ValueError("unobserved feedback")
        entropy = -np.sum(
            np.where(w[128:] > 0, w[128:] * np.log(np.maximum(w[128:], 1e-300)), 0),
            axis=1,
        )
        metrics[name] = {
            "mse": float(errors.mean()),
            "recurrence_mse": float(errors[stream.regimes[128:] == 0].mean()),
            "recovery": recovery(values, stream),
            "regret_two_switch_comparator": float(
                np.minimum(errors / 0.0004, 1).sum() - oracle
            ),
            "warmup_observations": int(obs[:128].sum()),
            "test_observations": int(obs[128:].sum()),
            "test_active_jobs": int(active[128:].sum()),
            "test_shadow_jobs": int((obs[128:] & ~active[128:]).sum()),
            "observed_feedback_count": evidence_count,
            "missing_aggregate_decisions": int((~active[128:].any(axis=1)).sum()),
            "utilization_entropy": float(entropy.mean()),
            "active_fraction_per_expert": active[128:].mean(axis=0).tolist(),
            "cpu_seconds": cpu[name],
            "competence_statistic_rows": len(gate.memory.stats)
            if isinstance(gate, MemoryAggregator)
            else 0,
            "trace_sha256": digest(
                (values.tolist(), w.tolist(), obs.tolist(), active.tolist())
            ),
        }
        if isinstance(gate, MemoryAggregator):
            state = gate.memory.snapshot()
            metrics[name]["memory_snapshot_sha256"] = digest(state)
            if trace:
                details[name] = {"memory": state}
        if name in archives:
            transitions = archives[name].transitions
            metrics[name]["archive_transitions"] = len(transitions)
            metrics[name]["archive_transition_sha256"] = digest(transitions)
            if trace:
                details.setdefault(name, {})["transitions"] = transitions
    result = {
        "seed": seed,
        "family": family,
        "metrics": metrics,
        "training_pruned_experts": archives["pruned"].pruned,
        "oracle_two_switch_scaled_loss": oracle,
        "stream_sha256": digest(
            tuple(
                getattr(stream, k).tolist()
                for k in ("contexts", "predictions", "outcomes", "mask", "regimes")
            )
        ),
    }
    if trace:
        result["trace"] = {
            "predictions": {k: v.tolist() for k, v in predictions.items()},
            "weights": {k: v.tolist() for k, v in weights.items()},
            "observed": {k: v.tolist() for k, v in observed.items()},
            "active": {k: v.tolist() for k, v in active_masks.items()},
            "outcomes": stream.outcomes.tolist(),
            "contexts": stream.contexts.tolist(),
            "source_mask": stream.mask.tolist(),
            "expert_predictions": stream.predictions.tolist(),
            "regimes_evaluation_only": stream.regimes.tolist(),
            "details": details,
        }
    return result
