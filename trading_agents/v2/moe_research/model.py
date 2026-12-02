"""Small differentiable residual models with independent parameter/optimizer states."""

from copy import deepcopy
from dataclasses import dataclass
import math
import time

import numpy as np

from ..provenance import digest


def augment(x):
    x = np.asarray(x, dtype=float)
    return np.column_stack((np.ones(len(x)), x))


def softmax(scores):
    scores = np.asarray(scores, dtype=float)
    if not np.isfinite(scores).all():
        raise ValueError("nonfinite router score")
    weights = np.exp(scores - scores.max(axis=1, keepdims=True))
    return weights / weights.sum(axis=1, keepdims=True)


@dataclass
class Parameter:
    """No shared views: each expert owns its coefficients and Adam state."""

    value: np.ndarray
    first: np.ndarray
    second: np.ndarray
    steps: int = 0

    @classmethod
    def create(cls, value):
        value = np.array(value, dtype=float, copy=True)
        return cls(value, np.zeros_like(value), np.zeros_like(value))

    def update(self, gradient, config):
        self.steps += 1
        b1, b2 = config["adam_beta1"], config["adam_beta2"]
        self.first = b1 * self.first + (1 - b1) * gradient
        self.second = b2 * self.second + (1 - b2) * gradient**2
        m = self.first / (1 - b1**self.steps)
        v = self.second / (1 - b2**self.steps)
        self.value -= (
            config["learning_rate"] * m / (np.sqrt(v) + config["adam_epsilon"])
        )

    def state(self):
        return dict(
            value=self.value.tolist(),
            first=self.first.tolist(),
            second=self.second.tolist(),
            steps=self.steps,
        )

    @classmethod
    def restore(cls, state):
        return cls(
            *[
                np.asarray(state[k], dtype=float).copy()
                for k in ("value", "first", "second")
            ],
            state["steps"],
        )


@dataclass
class ResidualExpert:
    identifier: str
    parameters: Parameter
    bound: float
    domain: str = "price"

    def predict(self, features):
        return self.bound * np.tanh(
            augment(features) @ self.parameters.value / self.bound
        )


class CorrectionModel:
    """B4 direct context, B5 fixed weights, or MR-S learned soft routing."""

    def __init__(self, kind, config, seed, features=3, contexts=9):
        if kind not in {"B4", "B5", "MR-S"}:
            raise ValueError("unknown frozen correction model")
        self.kind, self.config, self.seed = kind, deepcopy(config), int(seed)
        self.features, self.contexts = features, contexts
        self.blocks = {}
        self.heads = []
        rng = np.random.default_rng(seed)

        def block(name, shape):
            p = Parameter.create(rng.normal(0, config["initial_sd"], size=shape))
            self.blocks[name] = p
            return p

        if kind == "B4":
            width = config["hidden_width"]
            block("hidden", (1 + features + contexts, width))
            block("output", (width + 1,))
        else:
            for i in range(config["heads"]):
                name = f"head{i}"
                self.heads.append(
                    ResidualExpert(
                        name, block(name, (features + 1,)), config["correction_bound"]
                    )
                )
            if kind == "MR-S":
                block("router", (contexts + 1, config["heads"]))

    @property
    def parameter_count(self):
        return sum(p.value.size for p in self.blocks.values())

    def state(self):
        return dict(
            version="mr-state-1",
            kind=self.kind,
            config=self.config,
            seed=self.seed,
            features=self.features,
            contexts=self.contexts,
            blocks={k: p.state() for k, p in self.blocks.items()},
        )

    @property
    def fingerprint(self):
        return digest(self.state())

    @classmethod
    def restore(cls, state):
        if state["version"] != "mr-state-1":
            raise ValueError("unsupported state")
        obj = cls(
            state["kind"],
            state["config"],
            state["seed"],
            state["features"],
            state["contexts"],
        )
        if set(state["blocks"]) != set(obj.blocks):
            raise ValueError("incomplete optimizer checkpoint")
        for name, p in state["blocks"].items():
            restored = Parameter.restore(p)
            if (
                restored.value.shape != obj.blocks[name].value.shape
                or not all(
                    np.isfinite(a).all() and a.shape == restored.value.shape
                    for a in (restored.value, restored.first, restored.second)
                )
                or restored.steps < 0
            ):
                raise ValueError("invalid parameter checkpoint")
            obj.blocks[name] = restored
        for head in obj.heads:
            head.parameters = obj.blocks[head.identifier]
        return obj

    def forward(self, x, c):
        x, c = np.asarray(x, float), np.asarray(c, float)
        if (
            x.shape != (len(x), self.features)
            or c.shape != (len(x), self.contexts)
            or not (np.isfinite(x).all() and np.isfinite(c).all())
        ):
            raise ValueError("invalid scaled model inputs")
        bound = self.config["correction_bound"]
        if self.kind == "B4":
            joined = augment(np.column_stack((x, c)))
            hidden = np.tanh(joined @ self.blocks["hidden"].value)
            raw = augment(hidden) @ self.blocks["output"].value
            correction = bound * np.tanh(raw / bound)
            return correction, dict(joined=joined, hidden=hidden, raw=raw)
        heads = np.column_stack([h.predict(x) for h in self.heads])
        gate = (
            softmax(augment(c) @ self.blocks["router"].value)
            if self.kind == "MR-S"
            else np.full_like(heads, 1 / len(self.heads))
        )
        correction = (heads * gate).sum(axis=1)
        return correction, dict(heads=heads, gate=gate)

    def loss_gradient(self, x, c, base, target):
        base, target = np.asarray(base, float), np.asarray(target, float)
        if (
            base.shape != (len(x),)
            or target.shape != base.shape
            or not len(x)
            or not (
                np.isfinite(base).all()
                and (base > 0).all()
                and np.isfinite(target).all()
                and (target >= 0).all()
            )
        ):
            raise ValueError("positive base and nonnegative finite target required")
        correction, cache = self.forward(x, c)
        lo, hi = np.log(self.config["variance_bounds"])
        raw = np.log(base) + correction
        logv = np.clip(raw, lo, hi)
        ratio = target * np.exp(-logv)
        loss = float(np.mean(logv + ratio))
        delta = (1 - ratio) * ((raw > lo) & (raw < hi)) / len(x)
        gradients = {}
        bound = self.config["correction_bound"]
        if self.kind == "B4":
            d = delta * (1 - np.tanh(cache["raw"] / bound) ** 2)
            gradients["output"] = augment(cache["hidden"]).T @ d
            gradients["hidden"] = cache["joined"].T @ (
                d[:, None]
                * self.blocks["output"].value[1:]
                * (1 - cache["hidden"] ** 2)
            )
        else:
            for i, head in enumerate(self.heads):
                gradients[head.identifier] = augment(x).T @ (
                    delta
                    * cache["gate"][:, i]
                    * (1 - (cache["heads"][:, i] / bound) ** 2)
                )
            if self.kind == "MR-S":
                gradients["router"] = augment(c).T @ (
                    delta[:, None]
                    * cache["gate"]
                    * (cache["heads"] - correction[:, None])
                )
        for name, p in self.blocks.items():
            loss += self.config["ridge"] / 2 * float(np.sum(p.value**2))
            gradients[name] += self.config["ridge"] * p.value
        return loss, gradients, int(np.sum(raw != logv))

    def fit(self, x, c, base, target, *, deadline):
        trace = []
        self.last_trace = trace  # retain a failed/partial fit's actual iterations
        started = time.perf_counter()
        for iteration in range(self.config["epochs"]):
            if time.monotonic() > deadline:
                raise TimeoutError("MR fit phase deadline")
            loss, gradients, clips = self.loss_gradient(x, c, base, target)
            norm = math.sqrt(sum(float(np.sum(g * g)) for g in gradients.values()))
            if not math.isfinite(loss) or not math.isfinite(norm):
                raise FloatingPointError("nonfinite optimizer state")
            factor = min(1.0, self.config["gradient_cap"] / max(norm, 1e-30))
            trace.append([iteration, loss, norm, clips, int(factor < 1)])
            for name, p in self.blocks.items():
                p.update(gradients[name] * factor, self.config)
        final_loss, final_gradient, final_clips = self.loss_gradient(x, c, base, target)
        return dict(
            trace=trace,
            final_loss=final_loss,
            final_gradient_norm=math.sqrt(
                sum(float(np.sum(g * g)) for g in final_gradient.values())
            ),
            final_clips=final_clips,
            seconds=time.perf_counter() - started,
            iterations=self.config["epochs"],
            train_rows=len(x),
            specialist_row_evaluations=(self.config["epochs"] + 1)
            * len(x)
            * len(self.heads),
            parameter_count=self.parameter_count,
            checkpoint=self.fingerprint,
            convergence="fixed iteration budget; final gradient reported, no convergence claim",
        )

    def predict(self, x, c, base):
        base = np.asarray(base, float)
        if base.shape != (len(x),) or not np.isfinite(base).all() or (base <= 0).any():
            raise ValueError("positive finite shared forecasts required")
        correction, details = self.forward(x, c)
        lo, hi = np.log(self.config["variance_bounds"])
        raw = np.log(base) + correction
        unbounded = np.exp(np.clip(raw, lo, hi))
        bounded = np.clip(unbounded, *self.config["variance_bounds"])
        return bounded, {
            **details,
            "correction": correction,
            "clipped": (raw != np.clip(raw, lo, hi)) | (unbounded != bounded),
        }

    def route_one(self, context, eligible, mode):
        if self.kind != "MR-S" or mode not in {"soft", "top1"}:
            raise ValueError("routing requires MR-S and a declared mode")
        context = np.asarray(context, float)
        eligible = np.asarray(eligible, bool)
        if context.shape != (self.contexts,) or eligible.shape != (len(self.heads),):
            raise ValueError("invalid router dimensions")
        if not eligible.any() or not np.isfinite(context).all():
            return np.zeros(len(self.heads))
        scores = augment(context[None, :]) @ self.blocks["router"].value
        scores[0, ~eligible] = -np.inf
        if mode == "top1":
            weights = np.zeros(len(self.heads))
            weights[int(np.argmax(scores[0]))] = 1.0  # stable lowest-index tie
            return weights
        weights = np.zeros(len(self.heads))
        weights[eligible] = softmax(scores[:, eligible])[0]
        return weights

    def infer_one(
        self, shared_provider, context, feature_provider, *, eligible=None, mode="soft"
    ):
        """Providers are lazy: inactive specialist feature/model work is never called."""
        started = time.perf_counter()
        base = shared_provider()
        record = dict(
            shared_calls=1,
            router_calls=0,
            requested=[],
            actual=[],
            feature_calls=[],
            invalid=[],
            head_forecasts={},
            variance=None,
            weights=[],
            fallback=None,
        )
        if base is None or not math.isfinite(base) or base <= 0:
            record["fallback"] = "shared_unavailable_abstain"
            return record
        flags = [True] * len(self.heads) if eligible is None else eligible
        weights = self.route_one(context, flags, mode)
        record["router_calls"] = 1
        record["requested"] = np.flatnonzero(weights > 0).tolist()
        correction = np.zeros(len(self.heads))
        for i in record["requested"]:
            record["feature_calls"].append(i)
            features = feature_provider(i)
            if (
                features is None
                or np.asarray(features).shape != (self.features,)
                or not np.isfinite(features).all()
            ):
                record["invalid"].append(i)
                weights[i] = 0
                continue
            record["actual"].append(i)
            value = float(self.heads[i].predict(np.asarray(features)[None, :])[0])
            if not math.isfinite(value):
                record["invalid"].append(i)
                weights[i] = 0
                continue
            correction[i] = value
            record["head_forecasts"][str(i)] = float(
                np.clip(base * math.exp(value), *self.config["variance_bounds"])
            )
        if weights.sum() > 0:
            weights /= weights.sum()
        else:
            record["fallback"] = "shared_only"
        record["variance"] = float(
            np.clip(
                base * math.exp(float(weights @ correction)),
                *self.config["variance_bounds"],
            )
        )
        record["weights"] = weights.tolist()
        record["seconds"] = time.perf_counter() - started
        return record
