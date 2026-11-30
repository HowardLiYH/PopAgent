"""Run the frozen M4 synthetic-first and matched cached-market comparisons."""

import argparse
import csv
import gzip
import io
import json
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from trading_agents.v2.cached import COLUMNS, features, load_cached  # noqa: E402
from trading_agents.v2.contracts import Forecast, Outcome, InstrumentKey, Distribution  # noqa: E402
from trading_agents.v2.experts import REGISTRY  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import publish, file_digest, digest  # noqa: E402
from trading_agents.v2.structural_study import gates, synthetic_case, relative_interval  # noqa: E402
from trading_agents.v2.synthetic import FAMILIES  # noqa: E402


def synthetic(output):
    rows = []
    for family in FAMILIES:
        for seed in range(5100, 5112):
            row = synthetic_case(
                seed, family, trace=family == "abrupt" and seed == 5100
            )
            if "trace" in row:
                publish(output, "abrupt-5100-trace.json", row.pop("trace"))
            rows.append(row)
        print("synthetic completed " + family, flush=True)
    publish(output, "synthetic-trials.json", rows)
    rng = np.random.default_rng(20261201)
    comparisons = []
    for family in (*FAMILIES, "macro_all"):
        selected = (
            rows
            if family == "macro_all"
            else [r for r in rows if r["family"] == family]
        )
        by_seed = [
            [r for r in selected if r["seed"] == seed] for seed in range(5100, 5112)
        ]
        for method in rows[0]["metrics"]:
            for baseline in ("fixed_share", "contextual"):
                # Resample seed clusters; all families for a seed stay together.
                a = [
                    np.mean([r["metrics"][method]["mse"] for r in group])
                    for group in by_seed
                ]
                b = [
                    np.mean([r["metrics"][baseline]["mse"] for r in group])
                    for group in by_seed
                ]
                comparisons.append(
                    {
                        "family": family,
                        "method": method,
                        "baseline": baseline,
                        **relative_interval(a, b, rng),
                    }
                )
    primary = [
        r
        for r in comparisons
        if r["family"] == "macro_all" and r["method"] == "hierarchical"
    ]
    stationary = [
        r
        for r in comparisons
        if r["family"] == "stationary" and r["method"] == "hierarchical"
    ]
    ratio = sum(r["metrics"]["hierarchical"]["cpu_seconds"] for r in rows) / sum(
        r["metrics"]["contextual"]["cpu_seconds"] for r in rows
    )
    passed = (
        all(r["paired_95_percent_interval"][1] < -0.01 for r in primary)
        and all(r["paired_95_percent_interval"][1] < 0.01 for r in stationary)
        and ratio <= 2
    )
    # Clear degradation against a required baseline disproves this frozen
    # candidate's promotion claim; a broad interval alone is inconclusive.
    worsened = any(r["paired_95_percent_interval"][0] > 0 for r in primary)
    decision = {
        "promotion": passed,
        "classification": "supported"
        if passed
        else ("not supported" if worsened or ratio > 2 else "inconclusive"),
        "primary": primary,
        "stationary": stationary,
        "cpu_ratio_vs_contextual": ratio,
        "synthetic_only": True,
        "default_changed": False,
    }
    publish(output, "synthetic-comparisons.json", comparisons)
    publish(output, "decision.json", decision)
    return decision


def market(seed_root, output):
    previous = ROOT / "artifacts/v2/m2-cached-001-r4"
    hashes = json.loads((previous / "manifest.json").read_text())["files"]
    summaries = []
    rng = np.random.default_rng(20261202)
    for symbol in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
        for name in (symbol + "-forecasts.csv.gz", symbol + "-models.json"):
            if file_digest(previous / name) != hashes[name]:
                raise ValueError("M2 frozen forecast/model hash mismatch")
        prior = pd.read_csv(
            previous / (symbol + "-forecasts.csv.gz"), float_precision="round_trip"
        )
        prior.index = pd.to_datetime(prior.origin, utc=True)
        model_record = json.loads((previous / (symbol + "-models.json")).read_text())
        raw, provenance = load_cached(
            seed_root, ROOT / "pilots/free/forward/results/seed_manifest.json", symbol
        )
        frame = features(raw)
        training = frame[
            (frame.label_available < pd.Timestamp("2024-01-01", tz="UTC"))
            & frame.eligible_features
            & frame.eligible_outcome
        ]
        cols = [0, 3, 5]
        train = training[list(COLUMNS)].to_numpy()[:, cols]
        center, scale = train.mean(axis=0), np.maximum(train.std(axis=0), 1e-12)
        context = np.column_stack(
            (
                np.ones(len(prior)),
                np.clip(
                    (frame.loc[prior.index, list(COLUMNS)].to_numpy()[:, cols] - center)
                    / scale,
                    -5,
                    5,
                ),
            )
        )
        instrument = InstrumentKey(
            venue="cached_binance",
            market="linear_perpetual",
            instrument_id=symbol,
            underlying=symbol[:-4],
            quote_currency="USDT",
            settlement_currency="USDT",
        )
        models = gates(tuple(s.domain for s in REGISTRY), 4)
        pending, records = [], []
        for i, (origin, row) in enumerate(prior.iterrows()):
            feature = frame.loc[origin]
            now = int(feature.decision_time.value // 1000000)
            asof = int(origin.value // 1000000)
            if feature.feature_available.value // 1000000 > now - 1:
                raise ValueError("noncausal production")
            if not np.isclose(row.outcome, feature.outcome, atol=1e-15, rtol=0):
                raise ValueError("M2 outcome mismatch")
            for key, outcome in tuple(pending):
                if outcome.available_ms < now:
                    for gate in models.values():
                        gate.update(key, outcome, now)
                    pending.remove((key, outcome))
            forecasts = tuple(
                Forecast(
                    forecast_id=digest(
                        (symbol, asof, spec.expert_id, float(row[spec.expert_id]))
                    ),
                    expert_id=spec.expert_id,
                    expert_version=digest(model_record["models"][j]),
                    instrument=instrument,
                    asof_ms=asof,
                    produced_ms=now - 1,
                    target_id="mark_return_4h",
                    horizon_seconds=14400,
                    units="simple_return",
                    distribution=Distribution(
                        family="point", mean=float(row[spec.expert_id])
                    ),
                    uncertainty=0.0,
                    feature_snapshot_id=digest((symbol, asof, context[i].tolist())),
                    data_coverage=1.0,
                    valid_until_ms=now + 1,
                )
                for j, spec in enumerate(REGISTRY)
            )
            result = {
                "origin": origin.isoformat(),
                "year": origin.year,
                "outcome": row.outcome,
                "zero": 0.0,
                **{s.expert_id: row[s.expert_id] for s in REGISTRY},
            }
            for name, gate in models.items():
                mean, weights = gate.predict(str(asof), forecasts, context[i], now)
                result[name] = mean
                result.update(
                    {
                        name + "_weight_" + str(j): float(w)
                        for j, w in enumerate(weights)
                    }
                )
            pending.append(
                (
                    str(asof),
                    Outcome(
                        outcome_id=digest((symbol, asof, "mark4h")),
                        instrument=instrument,
                        target_id="mark_return_4h",
                        horizon_seconds=14400,
                        start_ms=asof,
                        end_ms=asof + 14400000,
                        available_ms=int(feature.label_available.value // 1000000),
                        value=float(row.outcome),
                        source_event_ids=(
                            symbol + "-mark-" + str(asof),
                            symbol + "-mark-" + str(asof + 14400000),
                        ),
                    ),
                )
            )
            records.append(result)
        final_clock = int(pd.Timestamp("2026-11-01", tz="UTC").value // 1000000)
        for key, outcome in pending:
            if outcome.available_ms < final_clock:
                for gate in models.values():
                    gate.update(key, outcome, final_clock)
        if any(g.pending for g in models.values()):
            raise ValueError("unscored mature forecasts")
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
        (output / (symbol + "-forecasts-weights.csv.gz")).write_bytes(
            gzip.compress(buffer.getvalue().encode(), mtime=0)
        )
        table = pd.DataFrame(records)
        for year in (2025, 2026):
            part = table[table.year == year]
            n = len(part)
            starts = rng.integers(0, n, (2000, (n + 41) // 42))
            ix = ((starts[:, :, None] + np.arange(42)) % n).reshape(2000, -1)[:, :n]
            for method in (*models, "zero", *(s.expert_id for s in REGISTRY)):
                errors = (part[method].to_numpy() - part.outcome.to_numpy()) ** 2
                for baseline in (
                    "fixed_share",
                    "contextual",
                    "equal",
                    "zero",
                    "perp_ridge",
                ):
                    base = (part[baseline].to_numpy() - part.outcome.to_numpy()) ** 2
                    boot = (errors - base)[ix].mean(axis=1)
                    summaries.append(
                        {
                            "asset": symbol,
                            "year": year,
                            "n": n,
                            "method": method,
                            "baseline": baseline,
                            "mse": float(errors.mean()),
                            "paired_mse_difference": float((errors - base).mean()),
                            "relative_mse_difference": float(
                                errors.mean() / base.mean() - 1
                            ),
                            "paired_95_percent_block_interval": np.quantile(
                                boot, [0.025, 0.975]
                            ).tolist(),
                        }
                    )
        publish(
            output,
            symbol + "-coverage.json",
            {
                "source": provenance,
                "rows": len(prior),
                "all_forecasts_scored_once": True,
                "forecast_file_sha256": hashes[symbol + "-forecasts.csv.gz"],
                "context_center": center.tolist(),
                "context_scale": scale.tolist(),
                "models_cold_start": "2025-01-01",
                "confirmation": False,
            },
        )
        print("market completed " + symbol, flush=True)
    publish(output, "market-comparisons.json", summaries)


def run(seed_root, output):
    if output.exists():
        raise ValueError("new output directory required")
    output.mkdir(parents=True)
    started = time.perf_counter()
    publish(
        output,
        "config.json",
        {
            "run_id": "m4-structural-001",
            "seeds": list(range(5100, 5112)),
            "families": FAMILIES,
            "synthetic_length": 512,
            "test_start": 128,
            "protocol_sha256": file_digest(ROOT / "docs/v2/LEARNING_SPEC.md"),
            "runner_protocol_sha256": file_digest(ROOT / "docs/v2/M4_RUN_PROTOCOL.md"),
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "source_sha256": {
                str(p.relative_to(ROOT)): file_digest(p)
                for d in ("trading_agents/v2", "tools/v2")
                for p in sorted((ROOT / d).glob("*.py"))
            },
        },
    )
    for name in ("LEARNING_SPEC.md", "M4_RUN_PROTOCOL.md"):
        (output / name).write_bytes((ROOT / "docs/v2" / name).read_bytes())
    publish(
        output,
        "source_snapshot.json",
        {
            str(p.relative_to(ROOT)): p.read_text()
            for d in ("trading_agents/v2", "tools/v2")
            for p in sorted((ROOT / d).glob("*.py"))
        },
    )
    decision = synthetic(output)
    print(json.dumps(decision), flush=True)
    market(seed_root, output)
    publish(
        output,
        "manifest.json",
        {
            "files": {p.name: file_digest(p) for p in sorted(output.iterdir())},
            "elapsed_seconds": time.perf_counter() - started,
            "external_cost_usd": 0,
            "network_requests": 0,
            "limitations": [
                "Synthetic hypothesis test; cached real data exploratory",
                "Historical availability modeled",
                "Parameter counts differ; measured CPU ceiling",
                "No financial results in this run",
            ],
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed_root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        run(args.seed_root, args.output)
