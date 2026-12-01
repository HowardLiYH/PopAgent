"""Descriptive diagnostics of immutable, already-inspected forecast artifacts."""

import argparse
import itertools
import json
from pathlib import Path
import resource
import sys
import time

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import file_digest, publish  # noqa: E402

EXPERTS = ("price_ridge", "momentum_linear", "perp_ridge", "funding_buckets")
ASSETS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")
CONTEXTS = ("all", "vol_high", "vol_low", "momentum_positive", "momentum_nonpositive")
METHODS = (
    *EXPERTS,
    "zero",
    "equal",
    *("without_" + x for x in EXPERTS),
    "HINDSIGHT_best_fixed",
    "HINDSIGHT_best_per_origin",
)
PAIRS = tuple(itertools.combinations(range(4), 2))


def contexts(frame):
    """Return context masks on a complete calendar, using matured past labels only."""
    if frame.index.has_duplicates or not frame.index.is_monotonic_increasing:
        raise ValueError("unique sorted origins required")
    full = frame.reindex(pd.date_range(frame.index.min(), frame.index.max(), freq="4h"))
    past = full.outcome.shift(1)
    volatility = past.rolling(6, min_periods=6).std(ddof=0)
    momentum = (1 + past).rolling(6, min_periods=6).apply(np.prod, raw=True) - 1
    reference = volatility.shift(1).rolling(42, min_periods=42).median()
    result = pd.DataFrame(
        {
            "all": full.outcome.notna(),
            "vol_high": volatility > reference,
            "vol_low": volatility <= reference,
            "momentum_positive": momentum > 0,
            "momentum_nonpositive": momentum <= 0,
        },
        index=full.index,
    )
    return result.loc[frame.index]


def arithmetic(predictions, outcome):
    """All fixed arithmetic variants; the final two columns are hindsight-only."""
    p = np.asarray(predictions)
    y = np.asarray(outcome)
    loss = (p - y[:, None]) ** 2
    best_fixed = int(np.argmin(loss.mean(axis=0)))
    return np.column_stack(
        (
            p,
            np.zeros(len(y)),
            p.mean(axis=1),
            *((p.sum(axis=1) - p[:, j]) / 3 for j in range(4)),
            p[:, best_fixed],
            p[np.arange(len(y)), loss.argmin(axis=1)],
        )
    )


def winner_shares(loss):
    """Fractional shares for exact ties, including all-equal forecasts."""
    wins = loss == loss.min(axis=-1, keepdims=True)
    return wins / wins.sum(axis=-1, keepdims=True)


def block_counts(n, rng, draws=2000, length=42):
    starts = rng.integers(0, n, size=(draws, (n + length - 1) // length))
    indices = ((starts[:, :, None] + np.arange(length)) % n).reshape(draws, -1)[:, :n]
    result = np.zeros((draws, n), dtype=float)
    for i, row in enumerate(indices):
        result[i] = np.bincount(row, minlength=n)
    return result


def interval(point, draws):
    finite = np.asarray(draws)[np.isfinite(draws)]
    return {
        "estimate": float(point) if np.isfinite(point) else None,
        "ci95": np.quantile(finite, [0.025, 0.975]).tolist() if len(finite) else None,
        "valid_draws": int(len(finite)),
    }


def summarize(predictions, outcomes, mask, counts):
    """Time is axis 0, assets axis 1; every draw uses the same dates for all assets."""
    # Original statistic followed by paired bootstrap statistics.
    weights = np.vstack((np.ones(len(outcomes)), counts))
    valid = mask & np.isfinite(outcomes)
    support = valid.sum(axis=1)
    denominator = weights @ support

    def means(value):
        value = np.asarray(value)
        if value.ndim == 2:
            value = value[:, :, None]
        total_by_date = np.where(valid[:, :, None], value, 0).sum(axis=1)
        return np.divide(
            weights @ total_by_date,
            denominator[:, None],
            out=np.full((len(weights), value.shape[-1]), np.nan),
            where=denominator[:, None] > 0,
        )

    error = predictions - outcomes[:, :, None]
    squared, absolute = error**2, abs(error)
    bias, mse, mae = means(error), means(squared), means(absolute)
    rows = {}
    for j, name in enumerate(METHODS):
        delta_zero = 100 * (mse[:, j] / mse[:, 4] - 1)
        delta_equal = 100 * (mse[:, j] / mse[:, 5] - 1)
        delta_mae = 100 * (mae[:, j] / mae[:, 4] - 1)
        rows[name] = {
            "bias": interval(bias[0, j], bias[1:, j]),
            "mse": interval(mse[0, j], mse[1:, j]),
            "mae": interval(mae[0, j], mae[1:, j]),
            "relative_mse_vs_zero_pct": interval(delta_zero[0], delta_zero[1:]),
            "relative_mae_vs_zero_pct": interval(delta_mae[0], delta_mae[1:]),
            "relative_mse_vs_equal_pct": interval(delta_equal[0], delta_equal[1:]),
        }
    correlations = {}
    for name, data in (
        ("forecast", predictions[:, :, :4]),
        ("residual", error[:, :, :4]),
    ):
        mean = means(data)
        second = means(data**2)
        variance = np.maximum(0, second - mean**2)
        correlations[name] = {}
        for i, j in PAIRS:
            cross = means(data[:, :, i] * data[:, :, j])[:, 0] - mean[:, i] * mean[:, j]
            scale = np.sqrt(variance[:, i] * variance[:, j])
            corr = np.divide(
                cross, scale, out=np.full_like(cross, np.nan), where=scale > 1e-25
            )
            corr = np.clip(corr, -1, 1)
            correlations[name][EXPERTS[i] + ":" + EXPERTS[j]] = interval(
                corr[0], corr[1:]
            )
    winners = {}
    for names, losses in (
        (EXPERTS, squared[:, :, :4]),
        ((*EXPERTS, "zero"), squared[:, :, :5]),
    ):
        shares = means(winner_shares(losses))
        winners[str(len(names)) + "_contestants"] = {
            name: interval(shares[0, j], shares[1:, j]) for j, name in enumerate(names)
        }
    spread = means(np.std(predictions[:, :, :4], axis=2))[:, 0]
    opposite_signs = means(
        (predictions[:, :, :4].min(axis=2) < 0)
        & (predictions[:, :, :4].max(axis=2) > 0)
    )[:, 0]
    selected = predictions[:, :, :4][valid]
    covariance = (
        np.cov(selected, rowvar=False, ddof=0)
        if len(selected) > 1
        else np.zeros((4, 4))
    )
    eigenvalues = np.maximum(np.linalg.eigvalsh(covariance), 0)
    effective_rank = (
        float(eigenvalues.sum() ** 2 / (eigenvalues**2).sum())
        if eigenvalues.sum() > 0
        else None
    )
    dates = np.flatnonzero(support)
    supported_blocks = len(set((dates // 42).tolist()))
    return {
        "rows": int(valid.sum()),
        "distinct_dates": len(dates),
        "supported_nonoverlapping_42_date_bins": supported_blocks,
        "rare_or_fragile": bool(valid.sum() < 100 or supported_blocks < 10),
        "valid_bootstrap_draws": int((denominator[1:] > 0).sum()),
        "metrics": rows,
        "correlations": correlations,
        "winner_frequencies": winners,
        "mean_cross_expert_forecast_std": interval(spread[0], spread[1:]),
        "opposite_sign_fraction": interval(opposite_signs[0], opposite_signs[1:]),
        "forecast_covariance_effective_rank": effective_rank,
    }


def load_inputs(directory):
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    hashes, frames = {"manifest.json": file_digest(manifest_path)}, {}
    for asset in ASSETS:
        for suffix in ("-forecasts.csv.gz", "-models.json", "-coverage.json"):
            name = asset + suffix
            actual = file_digest(directory / name)
            if actual != manifest["files"][name]:
                raise ValueError("input hash differs from published manifest: " + name)
            hashes[name] = actual
        frame = pd.read_csv(directory / (asset + "-forecasts.csv.gz"))
        frame.index = pd.to_datetime(frame.origin, utc=True)
        if frame.index.has_duplicates or not frame.index.is_monotonic_increasing:
            raise ValueError("duplicate/unsorted forecast rows")
        if not np.isfinite(frame[[*EXPERTS, "outcome", "equal", "zero"]]).all().all():
            raise ValueError("nonfinite forecast/outcome")
        if not np.allclose(
            frame[list(EXPERTS)].mean(axis=1), frame.equal, rtol=0, atol=1e-15
        ):
            raise ValueError("equal arithmetic mismatch")
        if not (frame.zero == 0).all():
            raise ValueError("nonzero zero control")
        if not ((frame.index >= "2025-01-01") & (frame.index < "2026-11-01")).all():
            raise ValueError("outside eligible inspected window")
        frames[asset] = frame
    return frames, hashes


def run(output):
    if output.exists():
        raise ValueError("new output directory required")
    start_wall, start_cpu = time.perf_counter(), time.process_time()
    source = ROOT / "artifacts/v2/m2-cached-001-r4"
    frames, hashes = load_inputs(source)
    masks = {asset: contexts(frame) for asset, frame in frames.items()}
    rng = np.random.default_rng(2026120101)
    results = {asset: [] for asset in (*ASSETS, "pooled")}
    coverage = {}
    for year in (2025, 2026):
        indices = [frame.index[frame.index.year == year] for frame in frames.values()]
        common = indices[0].intersection(indices[1]).intersection(indices[2])
        calendar = pd.date_range(common.min(), common.max(), freq="4h")
        counts = block_counts(len(calendar), rng)
        predictions, outcomes, condition = [], [], []
        coverage[str(year)] = {
            "common_origins": len(common),
            "calendar_origins": len(calendar),
            "available_by_asset": {
                asset: len(idx) for asset, idx in zip(ASSETS, indices)
            },
        }
        for asset in ASSETS:
            part = frames[asset].loc[common]
            value = (
                pd.DataFrame(
                    arithmetic(part[list(EXPERTS)].to_numpy(), part.outcome.to_numpy()),
                    index=common,
                )
                .reindex(calendar)
                .to_numpy()
            )
            predictions.append(value)
            outcomes.append(part.outcome.reindex(calendar).to_numpy())
            condition.append(
                masks[asset].reindex(calendar).fillna(False).to_numpy(dtype=bool)
            )
        predictions = np.stack(predictions, axis=1)
        outcomes = np.stack(outcomes, axis=1)
        condition = np.stack(condition, axis=1)
        for j, asset in enumerate((*ASSETS, "pooled")):
            section = slice(j, j + 1) if asset != "pooled" else slice(None)
            for k, name in enumerate(CONTEXTS):
                summary = summarize(
                    predictions[:, section],
                    outcomes[:, section],
                    condition[:, section, k],
                    counts,
                )
                summary.update(year=year, context=name)
                results[asset].append(summary)
    artifacts = {}
    for asset, data in results.items():
        artifacts[asset + ".json"] = publish(output, asset + ".json", data)
    protocol = ROOT / "docs/v2/EXPERT_DIAGNOSTIC_PROTOCOL.md"
    record = {
        "run_id": "expert-quality-001",
        "eligible_source": str(source.relative_to(ROOT)),
        "input_sha256": hashes,
        "protocol_sha256": file_digest(protocol),
        "code_sha256": file_digest(Path(__file__)),
        "methods": list(METHODS),
        "coverage": coverage,
        "draws": 2000,
        "block_origins": 42,
        "seed": 2026120101,
        "input_file_count": len(hashes),
        "new_network_requests": 0,
        "paid_operations": 0,
        "new_external_cost_usd": 0,
        "cpu_seconds": time.process_time() - start_cpu,
        "wall_seconds": time.perf_counter() - start_wall,
        "peak_rss_platform_native": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "peak_rss_unit": "bytes on macOS; KiB on Linux",
        "files": artifacts,
        "confirmation": False,
        "independently_replicated": False,
        "limitations": [
            "Previously inspected outcomes; pointwise descriptive intervals",
            "Historical availability modeled, not observed",
            "Pooled raw MSE weights high-variance assets more",
            "Derived contexts are not original router contexts",
            "No funding observations, refitting, feature search or trading simulation",
        ],
    }
    publish(output, "manifest.json", record)
    print(
        json.dumps(
            {
                "run_id": record["run_id"],
                "wall_seconds": record["wall_seconds"],
                "output_bytes": sum(p.stat().st_size for p in output.iterdir()),
                "input_manifest_sha256": hashes["manifest.json"],
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode.BACKTEST):
        run(args.output)
