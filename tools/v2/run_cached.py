"""Offline four-expert comparisons on hash-verified cached BTC/ETH/SOL marks."""

import argparse
import csv
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from trading_agents.v2.cached import COLUMNS, LINEAGE, load_cached, features  # noqa: E402
from trading_agents.v2.contracts import Distribution, Forecast, Outcome, InstrumentKey  # noqa: E402
from trading_agents.v2.experts import REGISTRY, FittedExpert  # noqa: E402
from trading_agents.v2.learning import OnlineAggregator  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import digest, file_digest, publish  # noqa: E402


def compare(seed_root, output):
    if output.exists():
        raise ValueError("new output directory required")
    config = {
        "run_id": "v2-cached-marks-exploratory-001",
        "protocol_sha256": file_digest(ROOT / "docs/v2/M2_CACHED_PROTOCOL.md"),
        "seed_manifest_sha256": file_digest(
            ROOT / "pilots/free/forward/results/seed_manifest.json"
        ),
        "source_sha256": {
            str(p.relative_to(ROOT)): file_digest(p)
            for p in sorted((ROOT / "trading_agents/v2").glob("*.py"))
        },
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "assets": ["BTCUSDT", "ETHUSDT", "SOLUSDT"],
        "feature_lineage": LINEAGE,
        "availability": "estimated historical; no observed-availability claim",
        "train_end": "2024-01-01T00:00:00Z",
        "validation_end": "2025-01-01T00:00:00Z",
        "test_end": "2026-11-01T00:00:00Z",
        "alpha": 100,
        "seed": 20261130,
        "confirmation": False,
        "network_enabled": False,
    }
    publish(output, "config.json", config)
    (output / "protocol.md").write_bytes(
        (ROOT / "docs/v2/M2_CACHED_PROTOCOL.md").read_bytes()
    )
    publish(
        output,
        "source_snapshot.json",
        {
            str(p.relative_to(ROOT)): p.read_text()
            for directory in ("trading_agents/v2", "tools/v2")
            for p in sorted((ROOT / directory).glob("*.py"))
        },
    )
    summaries = []
    rng = np.random.default_rng(20261130)
    started = time.perf_counter()
    for symbol in config["assets"]:
        raw, provenance = load_cached(
            seed_root, ROOT / "pilots/free/forward/results/seed_manifest.json", symbol
        )
        frame = features(raw)
        training = frame[
            (frame.label_available < pd.Timestamp(config["train_end"]))
            & frame.eligible_features
            & frame.eligible_outcome
        ]
        x = training[list(COLUMNS)].to_numpy()
        y = training.outcome.to_numpy()
        models = [FittedExpert(spec).fit(x, y) for spec in REGISTRY]
        best = int(
            np.argmin([np.mean((model.predict(x) - y) ** 2) for model in models])
        )
        publish(
            output,
            symbol + "-models.json",
            {
                "models": [m.snapshot() for m in models],
                "best_training_expert": best,
                "provenance": provenance,
            },
        )
        eligible = frame[
            (frame.index >= pd.Timestamp(config["train_end"]))
            & (frame.index < pd.Timestamp(config["test_end"]))
            & (frame.label_available < pd.Timestamp(config["test_end"]))
            & (frame.index.hour % 4 == 0)
            & frame.eligible_features
            & frame.eligible_outcome
        ]
        predictions = np.column_stack(
            [m.predict(eligible[list(COLUMNS)].to_numpy()) for m in models]
        )
        # Context uses training-only scaling and the same three causal columns.
        context_columns = [0, 3, 5]
        center = x[:, context_columns].mean(axis=0)
        scale = np.maximum(x[:, context_columns].std(axis=0), 1e-12)
        context = np.column_stack(
            (
                np.ones(len(eligible)),
                np.clip(
                    (eligible[list(COLUMNS)].to_numpy()[:, context_columns] - center)
                    / scale,
                    -5,
                    5,
                ),
            )
        )
        gates = {
            name: OnlineAggregator(4, name, context_dim=4)
            for name in OnlineAggregator.MODES
        }
        instrument = InstrumentKey(
            venue="cached_binance",
            market="linear_perpetual",
            instrument_id=symbol,
            underlying=symbol[:-4],
            quote_currency="USDT",
            settlement_currency="USDT",
        )
        pending = []
        results = []
        weight_rows = []
        for i, (origin, row) in enumerate(eligible.iterrows()):
            now = int(row.decision_time.value // 1000000)
            asof = int(origin.value // 1000000)
            if int(row.feature_available.value // 1000000) > now - 1:
                raise ValueError("features not available before forecast production")
            for key, outcome in tuple(pending):
                if outcome.available_ms < now:
                    for gate in gates.values():
                        gate.update(key, outcome, now)
                    pending.remove((key, outcome))
            f = tuple(
                Forecast(
                    forecast_id=digest((symbol, asof, j, float(predictions[i, j]))),
                    expert_id=REGISTRY[j].expert_id,
                    expert_version=digest(models[j].snapshot()),
                    instrument=instrument,
                    asof_ms=asof,
                    produced_ms=now - 1,
                    target_id="mark_return_4h",
                    horizon_seconds=14400,
                    units="simple_return",
                    distribution=Distribution(
                        family="point", mean=float(predictions[i, j])
                    ),
                    uncertainty=0.0,
                    feature_snapshot_id=digest(
                        (symbol, asof, row[list(COLUMNS)].tolist())
                    ),
                    data_coverage=1.0,
                    valid_until_ms=now + 1,
                )
                for j in range(4)
            )
            values = {
                spec.expert_id: float(predictions[i, j])
                for j, spec in enumerate(REGISTRY)
            }
            for name, gate in gates.items():
                mean, weights = gate.predict(str(asof), f, context[i], now)
                values[name] = mean
                if origin >= pd.Timestamp(config["validation_end"]):
                    weight_rows.append(
                        [
                            origin.isoformat(),
                            name,
                            *[format(v, ".10g") for v in weights],
                        ]
                    )
            values["zero"] = 0.0
            values["best_fixed"] = float(predictions[i, best])
            outcome = Outcome(
                outcome_id=digest((symbol, asof, "mark4h")),
                instrument=instrument,
                target_id="mark_return_4h",
                horizon_seconds=14400,
                start_ms=asof,
                end_ms=asof + 14400000,
                available_ms=int(row.label_available.value // 1000000),
                value=float(row.outcome),
                source_event_ids=(
                    symbol + "-mark-" + str(asof),
                    symbol + "-mark-" + str(asof + 14400000),
                ),
            )
            pending.append((str(asof), outcome))
            if origin >= pd.Timestamp(config["validation_end"]):
                results.append(
                    {
                        "origin": origin.isoformat(),
                        "year": origin.year,
                        "outcome": float(row.outcome),
                        **values,
                    }
                )
        final_clock = int(pd.Timestamp(config["test_end"]).value // 1000000)
        for key, outcome in pending:
            if outcome.available_ms < final_clock:
                for gate in gates.values():
                    gate.update(key, outcome, final_clock)
        with (output / (symbol + "-forecasts.csv")).open("x", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(results[0]))
            writer.writeheader()
            writer.writerows(results)
        with (output / (symbol + "-weights.csv")).open("x", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["origin", "gate", *[s.expert_id for s in REGISTRY]])
            writer.writerows(weight_rows)
        table = pd.DataFrame(results)
        for year in (2025, 2026):
            part = table[table.year == year]
            actual = part.outcome.to_numpy()
            n = len(part)
            starts = rng.integers(0, n, size=(2000, (n + 41) // 42))
            indices = (starts[:, :, None] + np.arange(42)) % n
            indices = indices.reshape(2000, -1)[:, :n]
            for method in values:
                error = (part[method].to_numpy() - actual) ** 2
                for baseline in ("zero", "price_ridge", "equal"):
                    delta = error - (part[baseline].to_numpy() - actual) ** 2
                    interval = np.quantile(delta[indices].mean(axis=1), [0.025, 0.975])
                    summaries.append(
                        {
                            "asset": symbol,
                            "year": year,
                            "method": method,
                            "baseline": baseline,
                            "n": n,
                            "mse": float(error.mean()),
                            "mae": float(
                                np.mean(np.abs(part[method].to_numpy() - actual))
                            ),
                            "sign_accuracy": float(
                                np.mean(
                                    np.sign(part[method].to_numpy()) == np.sign(actual)
                                )
                            ),
                            "paired_mse_difference": float(delta.mean()),
                            "descriptive_95_percent_block_interval": interval.tolist(),
                        }
                    )
        publish(
            output,
            symbol + "-coverage.json",
            {
                "raw_mark_rows": len(raw["mark"]),
                "training_rows": len(training),
                "eligible_cadence_rows_including_validation": len(eligible),
                "test_rows": len(table),
                "features_missing_rows": int((~frame.eligible_features).sum()),
                "outcome_missing_rows": int((~frame.eligible_outcome).sum()),
                "oi": "unavailable",
                "l2": "unavailable",
                "maturity_policy": "strict-before; labels tied at decision wait until next clock",
                "financial_claims": False,
                "point_in_time_historical_availability_verified": False,
            },
        )
        print("completed " + symbol, flush=True)
    import gzip

    for csv_path in output.glob("*.csv"):
        compressed = gzip.compress(csv_path.read_bytes(), mtime=0)
        csv_path.with_suffix(".csv.gz").write_bytes(compressed)
        csv_path.unlink()
    publish(output, "comparisons.json", summaries)
    publish(
        output,
        "manifest.json",
        {
            "config_sha256": digest(config),
            "elapsed_seconds": time.perf_counter() - started,
            "files": {p.name: file_digest(p) for p in sorted(output.iterdir())},
            "cost_usd": 0,
            "binance_network_requests": 0,
            "limitations": [
                "Previously inspected cached periods; exploratory only",
                "Historical availability is modeled",
                "No financial/execution claims",
                "Assets independently evaluated; not joint portfolio",
            ],
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed_root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        compare(args.seed_root, args.output)
