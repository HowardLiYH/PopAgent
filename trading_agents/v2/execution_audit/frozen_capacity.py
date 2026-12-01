"""Restore archived experts for computational comparison; training is forbidden."""

import resource
import sys
import time
import numpy as np
from ..experts import REGISTRY, FittedExpert
from ..guards import ExecutionMode, offline_runtime
from ..provenance import digest

_WORKER_GUARD = None


def initialize_worker():
    global _WORKER_GUARD
    if _WORKER_GUARD is not None:
        raise RuntimeError("one guard per worker lifetime")
    _WORKER_GUARD = offline_runtime(ExecutionMode())
    _WORKER_GUARD.__enter__()


def worker_ready(_):
    return True


def restore_expert(snapshot):
    spec = next((s for s in REGISTRY if s.expert_id == snapshot["expert_id"]), None)
    if (
        spec is None
        or list(spec.columns) != snapshot["columns"]
        or spec.model_kind != snapshot["kind"]
        or spec.domain != snapshot["domain"]
    ):
        raise ValueError("incompatible frozen expert")
    model = FittedExpert(spec, alpha=snapshot["alpha"])
    model.center = np.asarray(snapshot["center"], dtype=float)
    model.scale = np.asarray(snapshot["scale"], dtype=float)
    if (
        model.center.shape != (len(spec.columns),)
        or model.scale.shape != model.center.shape
        or not np.isfinite(model.center).all()
        or not np.isfinite(model.scale).all()
        or np.any(model.scale <= 0)
    ):
        raise ValueError("invalid frozen preprocessing")
    model.y_center, model.limit = snapshot["y_center"], snapshot["limit"]
    if (
        not np.isfinite([model.y_center, model.limit, model.alpha]).all()
        or model.limit <= 0
    ):
        raise ValueError("invalid frozen scalar")
    if spec.model_kind == "ridge":
        model.coefficients = np.asarray(snapshot["parameters"], dtype=float)
        if (
            model.coefficients.shape != model.center.shape
            or not np.isfinite(model.coefficients).all()
        ):
            raise ValueError("invalid frozen coefficients")
    else:
        model.edges = np.asarray(snapshot["parameters"]["edges"], dtype=float)
        model.means = np.asarray(snapshot["parameters"]["means"], dtype=float)
        if (
            model.edges.ndim != 1
            or model.means.shape != (len(model.edges) + 1,)
            or not np.isfinite(model.edges).all()
            or not np.isfinite(model.means).all()
            or np.any(np.diff(model.edges) <= 0)
        ):
            raise ValueError("invalid frozen buckets")
    model.fitted = True
    if digest(model.snapshot()) != digest(snapshot):
        raise ValueError("snapshot roundtrip mismatch")
    return model


def job(payload):
    """Pure local inference; identity and output separated from timing/resource metrics."""
    started, cpu = time.perf_counter(), time.process_time()
    model = restore_expert(payload["snapshot"])
    prediction = model.predict(np.asarray(payload["features"], dtype=float)).tolist()
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return (
        dict(
            id=payload["id"], model_hash=digest(payload["snapshot"]), values=prediction
        ),
        dict(
            seconds=time.perf_counter() - started,
            cpu_seconds=time.process_time() - cpu,
            rss_bytes=rss if sys.platform == "darwin" else rss * 1024,
        ),
    )
