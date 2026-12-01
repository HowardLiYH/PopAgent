"""Frozen synthetic benchmark. Latent regimes are returned only for evaluation."""

from dataclasses import dataclass
import numpy as np
from .contracts import Distribution, Forecast, InstrumentKey, Outcome
from .learning import OnlineAggregator, switching_oracle
from .provenance import digest

FAMILIES = (
    "stationary",
    "abrupt",
    "gradual",
    "frequent",
    "no_context",
    "ambiguous",
    "rare_novel",
    "missing",
)
INSTRUMENT = InstrumentKey(
    venue="synthetic",
    market="synthetic",
    instrument_id="RETURN",
    underlying="SYNTH",
    quote_currency="USD",
    settlement_currency="USD",
)
HOUR = 3600000


@dataclass(frozen=True)
class Stream:
    contexts: np.ndarray
    predictions: np.ndarray
    outcomes: np.ndarray
    mask: np.ndarray
    regimes: np.ndarray


def generate(
    seed,
    family,
    length=512,
    drift_strength=1.0,
    recurrence_period=None,
    context_noise=None,
):
    if family not in FAMILIES:
        raise ValueError("unknown generator family")
    rng = np.random.default_rng(seed)
    t = np.arange(length)
    regime = np.zeros(length, dtype=int)
    regime[(t >= length // 3) & (t < 2 * length // 3)] = 1
    if family == "stationary":
        regime[:] = 0
    elif family == "frequent":
        regime = (t // 32) % 2
    elif family == "rare_novel":
        regime[:] = 0
        regime[192:208] = 1
        regime[320:336] = 2
        regime[416:432] = 1
    if recurrence_period is not None:
        if recurrence_period < 8:
            raise ValueError("recurrence period too short")
        regime = (t // recurrence_period) % 2
    if drift_strength <= 0:
        raise ValueError("positive drift strength required")
    centers = np.array([[-1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    noise = 2.0 if family == "ambiguous" else 0.6
    if context_noise is not None:
        noise = context_noise
    context = centers[regime] + rng.normal(0, noise, (length, 2))
    if family == "no_context":
        context = rng.normal(0, 1, (length, 2))
    if family == "gradual":
        for cut in (length // 3, 2 * length // 3):
            a = max(0, cut - 16)
            b = min(length, cut + 16)
            blend = np.linspace(0, 1, b - a)[:, None]
            context[a:b] = (
                (1 - blend) * centers[regime[a]]
                + blend * centers[regime[b - 1]]
                + rng.normal(0, noise, (b - a, 2))
            )
    signal = rng.normal(0, 0.012, length)
    shared = rng.normal(0, 0.003, length)
    outcome = signal + shared + rng.normal(0, 0.002, length)
    # Specialists have lower variance in their domain, with shared and redundant
    # noise. The target is never an input to an expert or gate.
    competence = np.eye(3)[regime]
    if family == "gradual":
        for column in range(3):
            competence[:, column] = np.convolve(
                competence[:, column], np.ones(25) / 25, mode="same"
            )
    predictions = np.zeros((length, 6))
    for domain in range(3):
        domain_noise = rng.normal(size=length) * (
            0.003 * competence[:, domain]
            + 0.018 * drift_strength * (1 - competence[:, domain])
        )
        for local in range(2):
            predictions[:, 2 * domain + local] = (
                signal + domain_noise + rng.normal(0, 0.002, length)
            )
    mask = np.ones((length, 6), dtype=bool)
    if family == "missing":
        mask = rng.random((length, 6)) > 0.2
        mask[256:264, :] = False
        mask[350:380, :2] = False
    return Stream(
        np.column_stack((np.ones(length), context)), predictions, outcome, mask, regime
    )


def forecasts_at(stream, t):
    return tuple(
        Forecast(
            forecast_id=f"synthetic-{t}-{j}",
            expert_id=f"specialist-{j}",
            expert_version="generator-v1",
            instrument=INSTRUMENT,
            asof_ms=t * HOUR,
            produced_ms=t * HOUR + 1,
            target_id="mark_return_4h",
            horizon_seconds=14400,
            units="simple_return",
            distribution=Distribution(
                family="point", mean=float(stream.predictions[t, j])
            ),
            uncertainty=0.0,
            feature_snapshot_id=f"snapshot-{t}",
            data_coverage=1.0,
            valid_until_ms=t * HOUR + 1000,
        )
        if stream.mask[t, j]
        else None
        for j in range(6)
    )


def outcome_at(stream, t):
    return Outcome(
        outcome_id=f"outcome-{t}",
        instrument=INSTRUMENT,
        target_id="mark_return_4h",
        horizon_seconds=14400,
        start_ms=t * HOUR,
        end_ms=(t + 4) * HOUR,
        available_ms=(t + 4) * HOUR + 1,
        value=float(stream.outcomes[t]),
        source_event_ids=(f"synthetic-{t}",),
    )


def benchmark(seed, family, trace=False, stream=None):
    stream = generate(seed, family) if stream is None else stream
    models = {name: OnlineAggregator(6, name) for name in OnlineAggregator.MODES}
    methods = ("zero", "best_fixed", *models)
    prediction = {name: [] for name in methods}
    weights = {name: [] for name in models}
    best = None
    for t in range(len(stream.outcomes)):
        clock = t * HOUR + 2
        if t >= 4:
            outcome = outcome_at(stream, t - 4)
            for model in models.values():
                model.update(str(t - 4), outcome, clock)
        if t == 128:
            # Select only from training labels matured before validation starts;
            # indices 92..95 touch the boundary and are purged.
            errors = (stream.predictions[:92] - stream.outcomes[:92, None]) ** 2
            counts = stream.mask[:92].sum(axis=0)
            scores = np.sum(np.where(stream.mask[:92], errors, 0), axis=0) / np.maximum(
                counts, 1
            )
            scores[counts == 0] = np.inf
            best = int(np.argmin(scores))
        f = forecasts_at(stream, t)
        for name, model in models.items():
            mean, w = model.predict(str(t), f, stream.contexts[t], clock)
            prediction[name].append(mean)
            weights[name].append(w.tolist())
        prediction["zero"].append(0.0)
        prediction["best_fixed"].append(
            float(stream.predictions[t, best])
            if best is not None and stream.mask[t, best]
            else prediction["equal"][-1]
        )
    start = 128
    actual = stream.outcomes[start:]
    expert_loss = np.minimum(
        ((stream.predictions[start:] - actual[:, None]) / 0.02) ** 2, 1
    )
    # Missing experts cost one on the comparator; no unavailable specialist oracle.
    oracle = switching_oracle(np.where(stream.mask[start:], expert_loss, 1.0), 2)
    switches = np.flatnonzero(stream.regimes[1:] != stream.regimes[:-1]) + 1
    metrics = {}
    for name, values in prediction.items():
        error = (np.array(values[start:]) - actual) ** 2
        recovery = []
        for switch in switches[switches >= start]:
            delay = 64
            censored = True
            for end in range(switch + 8, min(switch + 65, len(actual) + start) + 1):
                sl = slice(end - 8, end)
                candidate = np.mean((np.array(values)[sl] - stream.outcomes[sl]) ** 2)
                base = (stream.predictions[sl] - stream.outcomes[sl, None]) ** 2
                eligible = np.where(stream.mask[sl], base, np.nan)
                means = np.array(
                    [
                        np.mean(eligible[:, j][np.isfinite(eligible[:, j])])
                        if np.isfinite(eligible[:, j]).any()
                        else np.inf
                        for j in range(6)
                    ]
                )
                threshold = 1.25 * means.min()
                if candidate <= threshold:
                    delay = end - switch
                    censored = False
                    break
            recovery.append(
                {"switch": int(switch), "delay": int(delay), "censored": censored}
            )
        recurrence = stream.regimes[start:] == 0
        metrics[name] = {
            "mse": float(error.mean()),
            "cumulative_scaled_clipped_loss": float(
                np.minimum(error / 0.0004, 1).sum()
            ),
            "recurrence_mse": float(error[recurrence].mean()),
            "recovery": recovery,
        }
    summary = {
        "seed": seed,
        "family": family,
        "metrics": metrics,
        "oracle_two_switch_scaled_loss": oracle,
        "all_experts_missing": int(np.sum(~stream.mask[start:].any(axis=1))),
        "stream_sha256": digest(
            {
                "context": stream.contexts.tolist(),
                "forecasts": stream.predictions.tolist(),
                "outcomes": stream.outcomes.tolist(),
                "mask": stream.mask.tolist(),
                "regimes": stream.regimes.tolist(),
            }
        ),
        "selected_fixed_expert": best,
    }
    if trace:
        summary["trace"] = {
            "predictions": prediction,
            "weights": weights,
            "contexts": stream.contexts.tolist(),
            "mask": stream.mask.tolist(),
            "outcomes": stream.outcomes.tolist(),
            "regime_evaluation_only": stream.regimes.tolist(),
        }
    return summary
