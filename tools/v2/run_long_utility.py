"""Frozen 54-trial, two-period portfolio study on already cached public history."""

import argparse
import gzip
import json
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from tools.v2.run_joint import inputs, replay  # noqa: E402
from trading_agents.v2.joint import JointPaperEngine  # noqa: E402
from trading_agents.v2.utility import compact_result, unpack_checkpoint  # noqa: E402
from trading_agents.v2.provenance import canonical, digest, publish, file_digest  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402

POLICIES = (
    "cash",
    "passive_long",
    "static_risk",
    "momentum",
    "single_model",
    "equal",
    "fixed_share",
    "contextual",
    "hierarchical",
)
PROFILES = (
    ("base", "0.0002", 1),
    ("high_cost", "0.0006", 1),
    ("late", "0.0002", 7200000),
)
PERIODS = (
    ("2025", "2025-01-01", "2026-01-01"),
    ("2026_to_oct", "2026-01-01", "2026-11-01"),
)


def metrics(result, data):
    states = result["equity"]
    times = np.array([s.asof_ms for s in states], dtype=np.int64)
    eq = np.array([float(s.equity) for s in states])
    if len(states) < 2 or not np.all(np.diff(times) == 3600000):
        raise ValueError("complete hourly marked equity required")
    if any(s.external_flows != states[0].external_flows for s in states):
        raise ValueError("external flows not part of frozen utility protocol")
    positive = bool(np.all(eq > 0))
    turnover = sum(float(f.quantity_base * f.price) for f in result["fills"]) / 10000
    exposures = np.array(
        [
            [
                float(p.margin_reserved) * (1 if p.quantity_base >= 0 else -1)
                for p in s.positions
            ]
            for s in states
        ]
    )
    normalized = exposures / eq[:, None] if positive else np.full_like(exposures, 0.0)
    times_index = pd.to_datetime(times, unit="ms", utc=True)
    series = pd.Series(eq, index=times_index)
    four = eq[::4]
    returns4 = four[1:] / four[:-1] - 1 if positive else None
    hourly = eq[1:] / eq[:-1] - 1 if positive else None
    wealth = eq / eq[0]
    drawdown = float(-(wealth / np.maximum.accumulate(wealth) - 1).min())
    days = (times[-1] - times[0]) / 86400000
    sd = float(np.std(hourly, ddof=1)) if positive else None
    origins = times_index.floor("h")
    frames = data[2]
    # The BTC feature is an exact trailing mark return at each hourly origin.
    btc_hourly = pd.Series(
        frames["BTCUSDT"].loc[origins, "return_1h"].to_numpy(), index=times_index
    )
    btc_level = (1 + btc_hourly.fillna(0)).cumprod()
    daily_equity = series.resample("1D").last().pct_change().dropna()
    daily_btc = btc_level.resample("1D").last().pct_change().reindex(daily_equity.index)
    regression = None
    if (
        positive
        and len(daily_equity) >= 3
        and np.isfinite(daily_btc).all()
        and daily_btc.var() > 0
    ):
        design = np.column_stack((np.ones(len(daily_equity)), daily_btc.to_numpy()))
        coef = np.linalg.lstsq(design, daily_equity.to_numpy(), rcond=None)[0]
        regression = {
            "daily_intercept": float(coef[0]),
            "btc_beta": float(coef[1]),
            "observations": len(daily_equity),
            "causal_alpha_claim": False,
        }
    monthly = series.resample("ME").last()
    previous = np.r_[eq[0], monthly.to_numpy()[:-1]]
    monthly_returns = {
        k.strftime("%Y-%m"): float(v / start - 1)
        for (k, v), start in zip(monthly.items(), previous)
    }
    order_states = [
        status
        for o in result["checkpoint"]["state"]["oms"]
        for status in o["state"]["status"].values()
    ]
    summary = {
        "net_return": float(eq[-1] / 10000 - 1),
        "max_drawdown": drawdown,
        "positive_equity_throughout": positive,
        "marked_hours": len(states),
        "days": days,
        "cagr_365": float(np.expm1(np.log(eq[-1] / eq[0]) * 365 / days))
        if positive and days >= 30
        else None,
        "annualized_volatility_365": sd * np.sqrt(365 * 24)
        if positive and days >= 30
        else None,
        "annualized_sharpe_365": float(np.mean(hourly) / sd * np.sqrt(365 * 24))
        if positive and sd > 0 and days >= 30
        else None,
        "turnover_initial_equity_units": turnover,
        "fills": len(result["fills"]),
        "batches": len(result["batches"]),
        "risk_rejects": len(result["risk_rejects"]),
        "common_abstentions": result.get("common_abstentions", []),
        "pending_outcomes": result["pending_outcomes"],
        "mature_outcomes": len(result["outcomes"]),
        "mean_gross_exposure": float(np.mean(abs(normalized).sum(axis=1)))
        if positive
        else None,
        "max_gross_exposure": float(np.max(abs(normalized).sum(axis=1)))
        if positive
        else None,
        "mean_net_exposure": float(np.mean(normalized.sum(axis=1)))
        if positive
        else None,
        "mean_long_exposure": float(np.mean(np.maximum(normalized, 0).sum(axis=1)))
        if positive
        else None,
        "mean_short_exposure": float(np.mean(-np.minimum(normalized, 0).sum(axis=1)))
        if positive
        else None,
        "max_abs_net_exposure": float(np.max(abs(normalized.sum(axis=1))))
        if positive
        else None,
        "max_asset_exposure": float(np.max(abs(normalized))) if positive else None,
        "monthly_returns": monthly_returns,
        "btc_daily_regression": regression,
        "order_status_counts": {
            k: order_states.count(k) for k in sorted(set(order_states))
        },
        "bridge": result["bridge"],
        "margin": result["margin"],
        "joint_stress": result["joint_stress"],
        "four_hour_return_count": len(returns4) if positive else 0,
        "terminal_hours_outside_complete_four_hour_bins": (len(eq) - 1) % 4,
    }
    if result["method"] != "passive_long":
        caps = [r["risk_budget"] for r in result["optimization"]]
        if any(
            r["predicted_sd_after"] > 0.005 + 1e-12
            or r["scale_down"] > 1
            or r["scenario_loss_after"] > 0.15 + 1e-12
            for r in caps
        ):
            raise ValueError("predicted risk ceiling violated")
        summary["max_target_predicted_sd"] = max(r["predicted_sd_after"] for r in caps)
    return summary, returns4


def comparisons(rows, returns):
    results = []
    rng = np.random.default_rng(20261204)
    predictive = ("single_model", "equal", "fixed_share", "contextual", "hierarchical")
    pairs = list(
        dict.fromkeys(
            (
                ("hierarchical", "fixed_share"),
                ("hierarchical", "contextual"),
                ("fixed_share", "equal"),
                ("contextual", "equal"),
                *(
                    (m, b)
                    for m in predictive
                    for b in ("cash", "static_risk", "single_model")
                    if m != b
                ),
            )
        )
    )
    for period, _, _ in PERIODS:
        for profile, _, _ in PROFILES:
            for method, baseline in pairs:
                key, basekey = (period, profile, method), (period, profile, baseline)
                candidate, base = returns[key], returns[basekey]
                row = {
                    "period": period,
                    "profile": profile,
                    "method": method,
                    "baseline": baseline,
                }
                if candidate is None or base is None:
                    results.append(
                        row | {"assessable": False, "reason": "nonpositive equity"}
                    )
                    continue
                if candidate.shape != base.shape or len(base) < 42:
                    raise ValueError("matched complete four-hour comparison required")
                n = len(base)
                starts = rng.integers(0, n, (2000, (n + 41) // 42))
                ix = ((starts[:, :, None] + np.arange(42)) % n).reshape(2000, -1)[:, :n]
                difference = candidate - base
                interval = np.quantile(
                    difference[ix].mean(axis=1), [0.025, 0.975]
                ).tolist()
                a, b = rows[key], rows[basekey]
                turnover = (
                    a["turnover_initial_equity_units"]
                    / b["turnover_initial_equity_units"]
                    if b["turnover_initial_equity_units"]
                    else None
                )
                cpu = (
                    a["replay_cpu_seconds"] / b["replay_cpu_seconds"]
                    if b["replay_cpu_seconds"]
                    else None
                )
                criteria = {
                    "meaningful_net_gain": interval[0] > 0.000025,
                    "drawdown_bound": a["max_drawdown"] <= b["max_drawdown"] + 0.02,
                    "turnover_bound": turnover is not None and turnover <= 2,
                    "cpu_bound": cpu is not None and cpu <= 2,
                }
                results.append(
                    row
                    | {
                        "assessable": True,
                        "n": n,
                        "mean_net_return_difference": float(difference.mean()),
                        "paired_95_percent_interval": interval,
                        "turnover_ratio": turnover,
                        "cpu_ratio": cpu,
                        "criteria": criteria,
                        "all_criteria_pass": all(criteria.values()),
                        "confirmatory": False,
                    }
                )
    return results


def run(seed_root, output):
    if output.exists():
        raise ValueError("new result directory required")
    output.mkdir(parents=True)
    checkpoint_dir = output / "checkpoints"
    checkpoint_dir.mkdir()
    started = time.perf_counter()
    publish(
        output,
        "config.json",
        {
            "run_id": "m7-long-utility-001",
            "periods": PERIODS,
            "policies": POLICIES,
            "profiles": PROFILES,
            "protocol_sha256": file_digest(
                ROOT / "docs/v2/M7_LONG_UTILITY_PROTOCOL.md"
            ),
            "funding_manifest_sha256": file_digest(
                ROOT / "artifacts/v2/binance-funding-history-001/manifest.json"
            ),
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "confirmation": False,
        },
    )
    publish(
        output,
        "source_snapshot.json",
        {
            str(p.relative_to(ROOT)): p.read_text()
            for d in ("trading_agents/v2", "tools/v2")
            for p in sorted((ROOT / d).glob("*.py"))
        },
    )
    (output / "protocol.md").write_bytes(
        (ROOT / "docs/v2/M7_LONG_UTILITY_PROTOCOL.md").read_bytes()
    )
    rows, returns = {}, {}
    for period, start, end in PERIODS:
        data = inputs(
            seed_root, start, end, ROOT / "artifacts/v2/binance-funding-history-001"
        )
        publish(
            output,
            period + "-input-manifest.json",
            {
                "provenance": data[-1],
                "event_count": len(data[1]),
                "events_sha256": digest(data[1]),
                "metadata": data[0],
            },
        )
        with (output / (period + "-events.json.gz")).open("xb") as handle:
            handle.write(gzip.compress(canonical(data[1]).encode(), mtime=0))
        for profile, slip, latency in PROFILES:
            for method in POLICIES:
                name = period + "-" + profile + "-" + method
                before = time.process_time()
                result = replay(data, method, slip, latency, matched=True)
                cpu = time.process_time() - before
                before = time.process_time()
                identity = digest(result)
                repeated = replay(data, method, slip, latency, matched=True)
                if identity != digest(repeated):
                    raise ValueError("non-deterministic " + name)
                del repeated
                compact = compact_result(result)
                restored = JointPaperEngine.restore(
                    unpack_checkpoint(compact["checkpoint"])
                )
                if digest(restored.checkpoint()) != digest(result["checkpoint"]):
                    raise ValueError("restore mismatch " + name)
                del restored
                summary, r = metrics(result, data)
                summary |= {
                    "period": period,
                    "profile": profile,
                    "method": method,
                    "replay_cpu_seconds": cpu,
                    "repeat_restore_validation_cpu_seconds": time.process_time()
                    - before,
                    "full_result_sha256": identity,
                    "identical_repeated_run": True,
                    "checkpoint_restored_exactly": True,
                }
                key = (period, profile, method)
                rows[key], returns[key] = summary, r
                del result
                checkpoint_path = checkpoint_dir / (name + ".json.gz")
                packed = compact.pop("checkpoint")
                with checkpoint_path.open("xb") as handle:
                    handle.write(gzip.compress(canonical(packed).encode(), mtime=0))
                compact["checkpoint_reference"] = {
                    "file": "checkpoints/" + checkpoint_path.name,
                    "file_sha256": file_digest(checkpoint_path),
                    "original_checkpoint_sha256": packed["original_checkpoint_sha256"],
                    "restored_exactly": True,
                    "publication": "local reproducibility checkpoint; hash and all compact financial records public",
                }
                del packed
                with (output / (name + ".json.gz")).open("xb") as handle:
                    handle.write(gzip.compress(canonical(compact).encode(), mtime=0))
                del compact
                publish(output, name + "-summary.json", summary)
                print(name + ": " + summary["bridge"]["final_equity"], flush=True)
    comparison = comparisons(rows, returns)
    publish(output, "summary.json", list(rows.values()))
    publish(output, "comparisons.json", comparison)
    primary = [
        r
        for r in comparison
        if r["method"] == "hierarchical"
        and r["baseline"] in ("fixed_share", "contextual")
        and r["profile"] in ("base", "high_cost")
    ]
    decision = {
        "worth_independent_confirmation_under_frozen_rule": all(
            r.get("all_criteria_pass", False) for r in primary
        ),
        "required_comparisons": len(primary),
        "promotion": False,
        "reason": "exploratory reused history; earlier M4/M5 decisions remain unchanged",
    }
    publish(output, "decision.json", decision)
    publish(
        output,
        "manifest.json",
        {
            "files": {
                p.name: file_digest(p) for p in sorted(output.iterdir()) if p.is_file()
            },
            "local_checkpoints": {
                str(p.relative_to(output)): file_digest(p)
                for p in sorted(checkpoint_dir.iterdir())
            },
            "elapsed_seconds": time.perf_counter() - started,
            "external_cost_usd": 0,
            "network_requests": 0,
            "trial_count": len(rows),
            "limitations": [
                "historical bar execution and arrival proxies",
                "risk-budget ceilings do not equalize realized exposure",
                "examined assets/periods are not untouched confirmation",
                "conservative engineering margin metadata",
            ],
        },
    )
    print(json.dumps(decision), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed_root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        run(args.seed_root, args.output)
