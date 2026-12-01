"""Matched structural comparisons. Evaluation labels never enter gate context."""

import time
import numpy as np
from .hierarchy import HierarchicalAggregator, SlowContextual
from .learning import OnlineAggregator, switching_oracle
from .provenance import digest
from .synthetic import generate, forecasts_at, outcome_at, HOUR


def gates(domains, context_dim):
    n = len(domains)
    # Deterministic interleaving breaks the adjacent specialist grouping without
    # changing domain sizes or using outcomes to choose a permutation.
    order = [i for offset in (0, 1) for i in range(offset, n, 2)]
    permuted = tuple(domains[i] for i in order)
    return {
        "equal": OnlineAggregator(n, "equal", context_dim=context_dim),
        "fixed_share": OnlineAggregator(n, "fixed_share", context_dim=context_dim),
        "contextual": OnlineAggregator(n, "contextual", context_dim=context_dim),
        "flat_slow": SlowContextual(n, context_dim, 4),
        "hierarchical": HierarchicalAggregator(domains, context_dim),
        "no_shrink": HierarchicalAggregator(domains, context_dim, shrinkage=0),
        "fast_domain": HierarchicalAggregator(domains, context_dim, domain_interval=1),
        "both_removed": HierarchicalAggregator(
            domains, context_dim, shrinkage=0, domain_interval=1
        ),
        "permuted_domains": HierarchicalAggregator(permuted, context_dim),
    }


def parameter_count(gate):
    if isinstance(gate, HierarchicalAggregator):
        return gate.parameter_count
    return gate.coefficients.size if gate.mode == "contextual" else gate.n


def recovery(values, stream, start=128):
    switches = np.flatnonzero(stream.regimes[1:] != stream.regimes[:-1]) + 1
    records = []
    for switch in switches[switches >= start]:
        found = None
        for end in range(switch + 8, min(switch + 65, len(values)) + 1):
            sl = slice(end - 8, end)
            base = (stream.predictions[sl] - stream.outcomes[sl, None]) ** 2
            count = stream.mask[sl].sum(axis=0)
            means = np.divide(
                np.where(stream.mask[sl], base, 0).sum(axis=0),
                count,
                out=np.full(base.shape[1], np.inf),
                where=count > 0,
            )
            if np.mean((values[sl] - stream.outcomes[sl]) ** 2) <= 1.25 * means.min():
                found = int(end - switch)
                break
        records.append(
            {"switch": int(switch), "delay": found or 64, "censored": found is None}
        )
    return records


def synthetic_case(seed, family, trace=False):
    stream = generate(seed, family)
    models = gates(("a", "a", "b", "b", "c", "c"), 3)
    predictions = {name: np.zeros(512) for name in models}
    weights = {name: np.zeros((512, 6)) for name in models}
    cpu = {name: 0.0 for name in models}
    for t in range(512):
        clock = t * HOUR + 2
        forecasts = forecasts_at(stream, t)
        outcome = outcome_at(stream, t - 4) if t >= 4 else None
        for name, gate in models.items():
            before = time.process_time()
            if outcome is not None:
                gate.update(str(t - 4), outcome, clock)
            predictions[name][t], weights[name][t] = gate.predict(
                str(t), forecasts, stream.contexts[t], clock
            )
            cpu[name] += time.process_time() - before
    expert_loss = np.minimum(
        (stream.predictions[128:] - stream.outcomes[128:, None]) ** 2 / 0.0004, 1
    )
    oracle = switching_oracle(np.where(stream.mask[128:], expert_loss, 1), 2)
    metrics = {}
    for name, values in predictions.items():
        error = (values[128:] - stream.outcomes[128:]) ** 2
        scaled = float(np.minimum(error / 0.0004, 1).sum())
        metrics[name] = {
            "mse": float(error.mean()),
            "recurrence_mse": float(error[stream.regimes[128:] == 0].mean()),
            "scaled_clipped_loss": scaled,
            "regret_two_switch_comparator": scaled - oracle,
            "recovery": recovery(values, stream),
            "mean_weights": weights[name][128:].mean(axis=0).tolist(),
            "regime_mean_weights": {
                str(r): weights[name][128:][stream.regimes[128:] == r]
                .mean(axis=0)
                .tolist()
                for r in np.unique(stream.regimes[128:])
            },
            "cpu_seconds": cpu[name],
            "parameter_count": parameter_count(models[name]),
            "trace_sha256": digest((values.tolist(), weights[name].tolist())),
        }
    result = {
        "seed": seed,
        "family": family,
        "metrics": metrics,
        "oracle_two_switch_scaled_loss": oracle,
        "stream_sha256": digest(
            tuple(
                getattr(stream, key).tolist()
                for key in ("contexts", "predictions", "outcomes", "mask", "regimes")
            )
        ),
    }
    if trace:
        result["trace"] = {
            "predictions": {k: v.tolist() for k, v in predictions.items()},
            "weights": {k: v.tolist() for k, v in weights.items()},
            "contexts": stream.contexts.tolist(),
            "mask": stream.mask.tolist(),
            "outcomes": stream.outcomes.tolist(),
            "regimes_evaluation_only": stream.regimes.tolist(),
        }
    return result


def relative_interval(candidate, baseline, rng, resamples=2000):
    candidate, baseline = np.asarray(candidate), np.asarray(baseline)
    if (
        candidate.shape != baseline.shape
        or candidate.ndim != 1
        or np.any(baseline <= 0)
    ):
        raise ValueError("positive paired baseline losses required")
    ix = rng.integers(0, len(candidate), (resamples, len(candidate)))
    boot = candidate[ix].mean(axis=1) / baseline[ix].mean(axis=1) - 1
    return {
        "relative_mse_difference": float(candidate.mean() / baseline.mean() - 1),
        "paired_95_percent_interval": np.quantile(boot, [0.025, 0.975]).tolist(),
    }
