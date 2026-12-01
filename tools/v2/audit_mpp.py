"""Reconcile saved MPP evidence arithmetically without rerunning any learner."""

import argparse
import gzip
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.provenance import digest, file_digest  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402


def audit(output, local):
    manifest = json.loads((output / "manifest.json").read_text())
    for name, expected in manifest["files"].items():
        if file_digest(output / name) != expected:
            raise ValueError("compact artifact hash mismatch")
    cases = methods = posterior_updates = 0
    worst = 0.0
    for family in manifest["families"]:
        rows = json.loads((output / (family + ".json")).read_text())
        for row in rows:
            identity = row["full_evidence"]
            path = local / identity["path"]
            if (
                path.stat().st_size != identity["bytes"]
                or file_digest(path) != identity["sha256"]
            ):
                raise ValueError("full evidence hash mismatch")
            full = json.loads(gzip.decompress(path.read_bytes()))
            y, predictions, mask, regime = (
                np.asarray(full[x])
                for x in ("outcomes", "predictions", "mask", "regimes")
            )
            for method, evidence in full["methods"].items():
                trace = np.asarray(evidence["trace"])
                weights = trace[:, 1:]
                if (
                    digest(evidence["trace"])
                    != row["methods"][method]["identities"]["trace_sha256"]
                ):
                    raise ValueError("trace identity mismatch")
                if (
                    digest(evidence["snapshot"])
                    != row["methods"][method]["identities"]["snapshot_sha256"]
                ):
                    raise ValueError("snapshot identity mismatch")
                np.testing.assert_allclose(
                    weights.sum(axis=1), mask.any(axis=1), rtol=0, atol=1e-12
                )
                assert np.all(weights >= 0) and np.all(weights[~mask] == 0)
                np.testing.assert_allclose(
                    trace[:, 0],
                    (weights * np.where(mask, predictions, 0)).sum(axis=1),
                    rtol=0,
                    atol=1e-12,
                )
                errors = (trace[128:, 0] - y[128:]) ** 2
                metrics = row["methods"][method]["metrics"]
                for name, values in (
                    ("mse", errors),
                    ("recurrence_mse", errors[regime[128:] == 0]),
                    ("fully_available_mse", errors[mask[128:].all(axis=1)]),
                ):
                    np.testing.assert_allclose(
                        metrics[name], values.mean(), rtol=0, atol=1e-15
                    )
                if method in ("uniform_past", "decaying_past"):
                    state = evidence["snapshot"]
                    history = [np.full(6, 1 / 6)]
                    priors = [history[0].copy()]
                    stored = np.asarray(state["posteriors"])
                    for j in range(512):
                        loss = np.minimum(((predictions[j] - y[j]) / 0.02) ** 2, 1)
                        proxy = min(((trace[j, 0] - y[j]) / 0.02) ** 2, 1)
                        loss = np.where(mask[j], loss, proxy)
                        raw = priors[-1] * np.exp(-0.8 * loss)
                        posterior = raw / raw.sum()
                        t = j + 1
                        mix = (
                            np.ones(t) / t
                            if method == "uniform_past"
                            else 1 / np.arange(t, 0, -1)
                        )
                        mix /= mix.sum()
                        older = (np.asarray(history) * mix[:, None]).sum(axis=0)
                        new_prior = 0.98 * posterior + 0.02 * older
                        worst = max(worst, float(np.max(abs(posterior - stored[t]))))
                        np.testing.assert_allclose(
                            posterior, stored[t], rtol=0, atol=1e-12
                        )
                        history.append(posterior)
                        priors.append(new_prior)
                        posterior_updates += 1
                    for t in range(512):
                        prior = priors[max(0, t - 3)] * mask[t]
                        expected = prior / prior.sum() if prior.sum() else np.zeros(6)
                        worst = max(worst, float(np.max(abs(expected - weights[t]))))
                        np.testing.assert_allclose(
                            expected, weights[t], rtol=0, atol=1e-12
                        )
                methods += 1
            cases += 1
    return {
        "passed": True,
        "cases": cases,
        "method_episodes": methods,
        "independent_posterior_updates": posterior_updates,
        "maximum_mpp_reference_error": worst,
        "absolute_tolerance": 1e-12,
        "learner_reruns": 0,
        "primary_seeds_opened": manifest["phase"] == "primary",
        "independently_replicated": False,
        "scope": "Same-agent independent arithmetic implementation on complete saved evidence",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--local", type=Path, required=True)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        print(json.dumps(audit(args.output, args.local), indent=2))
