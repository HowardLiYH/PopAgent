"""Actual parameter updates and isolated compatible transfer, with delayed labels."""

from dataclasses import dataclass
import time
import numpy as np
from .contracts import Forecast, Distribution, Outcome
from .synthetic import INSTRUMENT, HOUR
from .provenance import digest

PARAMETER_FAMILIES = ("stationary", "aba", "abc", "no_context")
SIGNATURE = (
    "ridge3",
    ("intercept", "x1", "x2"),
    "mark_return_4h",
    14400,
    "simple_return",
    0.01,
)


@dataclass(frozen=True)
class ParameterStream:
    x: np.ndarray
    y: np.ndarray
    context: np.ndarray
    regime: np.ndarray
    probe_x: np.ndarray
    probe_y: np.ndarray


def parameter_stream(seed, family):
    if family not in PARAMETER_FAMILIES:
        raise ValueError("unknown parameter family")
    rng = np.random.default_rng(seed)
    regime = np.zeros(512, dtype=int)
    if family != "stationary":
        regime[170:340] = 1
        if family == "abc":
            regime[340:] = 2
    beta = np.array([[0, 1, 0], [0, -1, 0.8], [0, 0, -1]])
    x = np.column_stack((np.ones(512), rng.normal(size=(512, 2))))
    y = 0.01 * (np.sum(x * beta[regime], axis=1) + rng.normal(0, 0.2, 512))
    context = np.array([-1, 1, 0])[regime] + rng.normal(0, 0.6, 512)
    if family == "no_context":
        context = rng.normal(size=512)
    probe_rng = np.random.default_rng(seed + 90000)
    probe_x = np.column_stack((np.ones(256), probe_rng.normal(size=(256, 2))))
    return ParameterStream(x, y, context, regime, probe_x, 0.01 * probe_x[:, 1])


def eligible_rows(t):
    """Labels end at origin+4h and arrive 1ms later; decision is hour+2ms."""
    return list(range(96)) + list(range(128, max(128, t - 3)))


def ridge(stream, rows, t):
    rows = list(rows)
    if (
        not rows
        or len(set(rows)) != len(rows)
        or any(i not in eligible_rows(t) for i in rows)
    ):
        raise ValueError("ineligible, duplicate or immature fitting row")
    x = stream.x[rows]
    return np.linalg.solve(x.T @ x + np.eye(3), x.T @ (stream.y[rows] / 0.01))


def bin_rows(stream, eligible, bucket, count=32):
    local = [i for i in eligible if int(stream.context[i] > 0) == bucket]
    other = [i for i in eligible if int(stream.context[i] > 0) != bucket]
    selected = local[-count:]
    if len(selected) < count:
        selected += other[-(count - len(selected)) :]
    return sorted(selected)


def parameter_forecast(name, coefficients, stream, t):
    return Forecast(
        forecast_id=f"parameters-{name}-{t}",
        expert_id=name,
        expert_version=digest(coefficients.tolist()),
        instrument=INSTRUMENT,
        asof_ms=t * HOUR,
        produced_ms=t * HOUR + 1,
        target_id="mark_return_4h",
        horizon_seconds=14400,
        units="simple_return",
        distribution=Distribution(
            family="point", mean=float(0.01 * stream.x[t] @ coefficients)
        ),
        uncertainty=0,
        feature_snapshot_id=digest(stream.x[t].tolist()),
        data_coverage=1,
        valid_until_ms=t * HOUR + 1000,
    )


def parameter_outcome(stream, t):
    return Outcome(
        outcome_id=f"parameters-outcome-{t}",
        instrument=INSTRUMENT,
        target_id="mark_return_4h",
        horizon_seconds=14400,
        start_ms=t * HOUR,
        end_ms=(t + 4) * HOUR,
        available_ms=(t + 4) * HOUR + 1,
        value=float(stream.y[t]),
        source_event_ids=(f"parameter-source-{t}",),
    )


def parameter_case(seed, family, trace=False, stream=None):
    stream = parameter_stream(seed, family) if stream is None else stream
    initial = ridge(stream, range(96), 128)
    models = {name: initial.copy() for name in ("frozen", "rolling", "replay", "bank")}
    bank = {}
    rng = np.random.default_rng(seed + 60000)
    predictions = {name: [] for name in models}
    logs = {name: [] for name in models}
    cpu = {name: 0.0 for name in models}
    probes = {name: {} for name in models}
    forecasts = {name: [] for name in models}
    probe_bin = 0  # A context has negative mean; evaluation-only fixed probe.
    for t in range(128, 512):
        mature_test = max(0, t - 131)
        refit = mature_test > 0 and mature_test % 4 == 0
        eligible = eligible_rows(t)
        for name in models:
            start = time.process_time()
            if refit and name != "frozen":
                if name == "rolling":
                    rows = eligible[-32:]
                elif name == "replay":
                    rows = sorted(
                        eligible[-16:]
                        + rng.choice(eligible[:-16], 16, replace=False).tolist()
                    )
                else:
                    bucket = int(stream.context[t - 4] > 0)
                    rows = bin_rows(stream, eligible, bucket)
                fitted = ridge(stream, rows, t)
                if name == "bank":
                    bank[bucket] = fitted
                else:
                    models[name] = fitted
                logs[name].append(
                    {
                        "decision_origin": t,
                        "rows": rows,
                        "latest_mature_origin": t - 4,
                        "context_bin": bucket if name == "bank" else None,
                        "parameters": fitted.tolist(),
                        "version": digest(fitted.tolist()),
                    }
                )
            coef = (
                bank.get(int(stream.context[t] > 0), initial)
                if name == "bank"
                else models[name]
            )
            f = parameter_forecast(name, coef, stream, t)
            cpu[name] += time.process_time() - start
            predictions[name].append(f.distribution.mean)
            if trace:
                forecasts[name].append(f.model_dump(mode="json"))
            if t in (169, 339, 511):
                # Never pass evaluation probes into the learner or fitting rows.
                retained = (
                    bank.get(probe_bin, initial) if name == "bank" else models[name]
                )
                probes[name][str(t)] = float(
                    np.mean((0.01 * stream.probe_x @ retained - stream.probe_y) ** 2)
                )
    metrics = {}
    for name, values in predictions.items():
        errors = (np.array(values) - stream.y[128:]) ** 2
        metrics[name] = {
            "mse": float(errors.mean()),
            "post_return_mse": float(errors[340 - 128 :].mean()),
            "probe_mse": probes[name],
            "probe_after_B_minus_before_B": probes[name]["339"] - probes[name]["169"],
            "refit_solves": len(logs[name]),
            "refit_rows": sum(len(r["rows"]) for r in logs[name]),
            "parameter_capacity": 9 if name == "bank" else 3,
            "fitted_parameter_count_at_end": 3 * (len(bank) + 1)
            if name == "bank"
            else 3,
            "cpu_seconds": cpu[name],
            "fit_log_sha256": digest(logs[name]),
            "prediction_sha256": digest(values),
        }
    result = {
        "seed": seed,
        "family": family,
        "metrics": metrics,
        "initial_parameters": initial.tolist(),
        "initial_fit_rows": list(range(96)),
        "stream_sha256": digest(
            tuple(
                getattr(stream, key).tolist()
                for key in ("x", "y", "context", "regime", "probe_x", "probe_y")
            )
        ),
    }
    if trace:
        result["trace"] = {
            "forecasts": forecasts,
            "predictions": predictions,
            "fit_logs": logs,
            "outcomes": [
                parameter_outcome(stream, t).model_dump(mode="json")
                for t in range(128, 512)
            ],
            "context": stream.context.tolist(),
            "x": stream.x.tolist(),
            "y": stream.y.tolist(),
            "regimes_evaluation_only": stream.regime.tolist(),
        }
    return result


class TransferProposal:
    def __init__(
        self,
        recipient,
        donor,
        origin,
        recipient_signature=SIGNATURE,
        donor_signature=SIGNATURE,
    ):
        a, b = np.asarray(recipient, dtype=float), np.asarray(donor, dtype=float)
        if (
            recipient_signature != donor_signature
            or recipient_signature != SIGNATURE
            or a.shape != (3,)
            or b.shape != (3,)
            or not np.isfinite(a).all()
            or not np.isfinite(b).all()
        ):
            raise ValueError("incompatible transfer")
        if type(origin) is not int or origin not in (192, 384):
            raise ValueError("predeclared transfer origin required")
        self.origin = origin
        self.checkpoint = a.copy()
        self.donor = b.copy()
        self.candidate = 0.8 * a + 0.2 * b
        self.current = a.copy()
        self.decided = False

    def decide(self, validation, protected, now_ms):
        if (
            self.decided
            or [r["origin"] for r in validation]
            != list(range(self.origin, self.origin + 32))
            or [r["origin"] for r in protected] != list(range(96, 124))
        ):
            raise ValueError("one complete transfer decision required")
        if any(r["available_ms"] >= now_ms for r in (*validation, *protected)):
            raise ValueError("transfer validation not mature")

        for row in (*validation, *protected):
            x = np.asarray(row["x"], dtype=float)
            if (
                x.shape != (3,)
                or not np.isfinite(x).all()
                or not np.isfinite(row["outcome"])
                or row["available_ms"] != (row["origin"] + 4) * HOUR + 1
                or row["prediction_ms"] != max(row["origin"], self.origin) * HOUR + 1
                or not np.isclose(
                    row["recipient"], 0.01 * x @ self.checkpoint, atol=1e-15, rtol=0
                )
                or not np.isclose(
                    row["candidate"], 0.01 * x @ self.candidate, atol=1e-15, rtol=0
                )
            ):
                raise ValueError("invalid transfer validation provenance")

        def losses(rows):
            return [
                float(np.mean([(r[k] - r["outcome"]) ** 2 for r in rows]))
                for k in ("recipient", "candidate")
            ]

        old, new = losses(validation)
        old_protected, new_protected = losses(protected)
        accepted = new <= 0.99 * old and new_protected <= 1.01 * old_protected
        self.current = (self.candidate if accepted else self.checkpoint).copy()
        self.decided = True
        return {
            "accepted": accepted,
            "validation_mse": {"recipient": old, "candidate": new},
            "protected_mse": {"recipient": old_protected, "candidate": new_protected},
            "decision_ms": now_ms,
            "rollback_exact": not accepted
            and np.array_equal(self.current, self.checkpoint),
            "checkpoint_sha256": digest(self.checkpoint.tolist()),
            "selected_sha256": digest(self.current.tolist()),
        }


def transfer_case(seed, family, trace=False, stream=None):
    stream = parameter_stream(seed, family) if stream is None else stream
    attempts = []
    metric_losses = {name: [] for name in ("none", "copy", "pool", "gated")}
    cpu = {name: 0.0 for name in metric_losses}
    for attempt in (192, 384):
        eligible = eligible_rows(attempt)
        bucket = int(stream.context[attempt] > 0)
        rows = {
            b: [i for i in eligible if int(stream.context[i] > 0) == b][-32:]
            for b in (0, 1)
        }
        if any(len(r) < 16 for r in rows.values()):
            attempts.append(
                {
                    "origin": attempt,
                    "eligible": False,
                    "reason": "fewer than 16 rows in a context bin",
                    "rows": rows,
                }
            )
            continue
        start = time.process_time()
        recipient, donor = (
            ridge(stream, rows[bucket], attempt),
            ridge(stream, rows[1 - bucket], attempt),
        )
        shared_cpu = time.process_time() - start
        proposal = TransferProposal(recipient, donor, attempt)
        validation, protected = [], []
        start = time.process_time()
        for i in (*range(96, 124), *range(attempt, attempt + 32)):
            record = {
                "origin": i,
                "x": stream.x[i].tolist(),
                "prediction_ms": max(i, attempt) * HOUR + 1,
                "available_ms": (i + 4) * HOUR + 1,
                "outcome": float(stream.y[i]),
                "recipient": float(0.01 * stream.x[i] @ recipient),
                "candidate": float(0.01 * stream.x[i] @ proposal.candidate),
            }
            (protected if i < 128 else validation).append(record)
        decision = proposal.decide(validation, protected, (attempt + 35) * HOUR + 2)
        selection_cpu = time.process_time() - start
        choices = {
            "none": recipient,
            "copy": donor,
            "pool": proposal.candidate,
            "gated": proposal.current,
        }
        evaluations, errors = {}, {}
        for name, coefficient in choices.items():
            start = time.process_time()
            predictions = [
                0.01 * stream.x[i] @ coefficient
                for i in range(attempt + 36, attempt + 68)
            ]
            cpu[name] += (
                shared_cpu
                + time.process_time()
                - start
                + (selection_cpu if name == "gated" else 0)
            )
            errors[name] = float(
                np.mean(
                    (np.asarray(predictions) - stream.y[attempt + 36 : attempt + 68])
                    ** 2
                )
            )
            metric_losses[name].append((attempt, errors[name]))
            evaluations[name] = [float(v) for v in predictions]
        record = {
            "origin": attempt,
            "eligible": True,
            "rows": rows,
            "recipient_bin": bucket,
            "recipient_parameters": recipient.tolist(),
            "donor_parameters": donor.tolist(),
            "validation_start": attempt,
            "validation_end_exclusive": attempt + 32,
            "evaluation_start": attempt + 36,
            "evaluation_end_exclusive": attempt + 68,
            **decision,
            "evaluation_mse": errors,
            "negative_transfer": {
                name: value > errors["none"] for name, value in errors.items()
            },
            "accepted_candidate_degradation": decision["accepted"]
            and errors["gated"] > errors["none"],
            "validation": validation,
            "protected_validation": protected,
            "evaluation_predictions": evaluations,
            "evaluation_outcomes": stream.y[attempt + 36 : attempt + 68].tolist(),
        }
        attempts.append(record)
    metrics = {}
    for name, values in metric_losses.items():
        recurrent = [v for t, v in values if t == 384]
        metrics[name] = {
            "mse": float(np.mean([v for _, v in values])) if values else None,
            "recurrence_mse": float(np.mean(recurrent)) if recurrent else None,
            "eligible_attempts": len(values),
            "cpu_seconds": cpu[name],
        }
    return {
        "seed": seed,
        "family": family,
        "metrics": metrics,
        "attempts": attempts,
        "stream_sha256": digest(
            tuple(
                getattr(stream, key).tolist() for key in ("x", "y", "context", "regime")
            )
        ),
    }
