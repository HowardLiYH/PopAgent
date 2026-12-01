"""Deterministic shared BTC/ETH/SOL replay on the frozen engineering week."""

import argparse
import gzip
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from trading_agents.v2.cached import COLUMNS, features, load_cached  # noqa: E402
from trading_agents.v2.contracts import (  # noqa: E402
    InstrumentKey,
    InstrumentMetadata,
    MarketEvent,
    EventClock,
    PerpContext,
    Trade,
    FundingEvent,
    Forecast,
    Distribution,
    Outcome,
    PortfolioTarget,
)
from trading_agents.v2.experts import REGISTRY  # noqa: E402
from trading_agents.v2.joint import JointPaperEngine  # noqa: E402
from trading_agents.v2.learning import OnlineAggregator  # noqa: E402
from trading_agents.v2.hierarchy import HierarchicalAggregator  # noqa: E402
from trading_agents.v2.utility import cap_predicted_risk, MATCHED_LIMITS  # noqa: E402
from trading_agents.v2.metrics import equity_metrics, forecast_metrics  # noqa: E402
from trading_agents.v2.portfolio import covariance, optimize  # noqa: E402
from trading_agents.v2.provenance import digest, canonical, publish, file_digest  # noqa: E402
from trading_agents.v2.guards import offline_runtime, ExecutionMode  # noqa: E402

D = Decimal
SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")
METHODS = (
    "cash",
    "passive_long",
    "static_risk",
    "single_model",
    "equal",
    "fixed_share",
    "contextual",
)


def inputs(seed_root, beginning="2025-01-01", ending="2025-01-08", funding_root=None):
    beginning = pd.Timestamp(beginning, tz="UTC")
    ending = pd.Timestamp(ending, tz="UTC")
    hours = int((ending - beginning).total_seconds() // 3600)
    if hours <= 0 or hours > 366 * 24 or beginning.hour != 0 or ending.hour != 0:
        raise ValueError("bounded UTC day-aligned window required")
    previous = ROOT / "artifacts/v2/m2-cached-001-r4"
    manifest = json.loads((previous / "manifest.json").read_text())["files"]
    frames, contexts, predictions, versions, metadata, events, provenance = (
        {},
        {},
        {},
        {},
        [],
        [],
        {},
    )
    for symbol, tick, step in zip(
        SYMBOLS, ("0.1", "0.01", "0.001"), ("0.001", "0.001", "0.1")
    ):
        raw, source = load_cached(
            seed_root, ROOT / "pilots/free/forward/results/seed_manifest.json", symbol
        )
        frame = features(raw)
        training = frame[
            (frame.label_available < pd.Timestamp("2024-01-01", tz="UTC"))
            & frame.eligible_features
            & frame.eligible_outcome
        ]
        selected = frame[(frame.index >= beginning) & (frame.index < ending)]
        if len(selected) != hours or not selected.eligible_features.all():
            raise ValueError("incomplete joint input coverage")
        for suffix in ("-forecasts.csv.gz", "-models.json"):
            if file_digest(previous / (symbol + suffix)) != manifest[symbol + suffix]:
                raise ValueError("frozen M2 forecast/model mismatch")
        p = pd.read_csv(
            previous / (symbol + "-forecasts.csv.gz"), float_precision="round_trip"
        )
        p.index = pd.to_datetime(p.origin, utc=True)
        predictions[symbol] = p.loc[(p.index >= beginning) & (p.index < ending)]
        model = json.loads((previous / (symbol + "-models.json")).read_text())
        versions[symbol] = [digest(m) for m in model["models"]]
        train = training[list(COLUMNS)].to_numpy()[:, [0, 3, 5]]
        scaled = np.clip(
            (selected[list(COLUMNS)].to_numpy()[:, [0, 3, 5]] - train.mean(axis=0))
            / np.maximum(train.std(axis=0), 1e-12),
            -5,
            5,
        )
        contexts[symbol] = {
            origin: np.r_[1.0, scaled[j]] for j, origin in enumerate(selected.index)
        }
        frames[symbol] = frame
        instrument = InstrumentKey(
            venue="binance",
            market="linear_perpetual",
            instrument_id=symbol,
            underlying=symbol[:-4],
            quote_currency="USDT",
            settlement_currency="USDT",
        )
        first = int(beginning.value // 1000000)
        meta = InstrumentMetadata(
            instrument=instrument,
            version="joint-engineering-1",
            effective_ms=first - 1,
            available_ms=first - 1,
            tick_size=tick,
            quantity_step=step,
            min_quantity=step,
            min_notional="5",
            max_leverage=1,
            maintenance_fraction=0.005,
            provenance="conservative engineering precision/margin; historical venue tiers unverified",
        )
        metadata.append(meta)
        for origin in selected.index:
            ms = int(origin.value // 1000000)
            bar = origin - pd.Timedelta(hours=1)
            clock = EventClock(
                event_ms=ms,
                available_ms=ms + 300000,
                received_ms=ms + 300000,
                availability_basis="estimated",
            )
            for kind, payload in (
                ("0-mark", PerpContext(mark_price=str(raw["mark"].loc[bar, "close"]))),
                (
                    "1-trade",
                    Trade(
                        trade_id=symbol + "-bar-" + str(ms),
                        side="BUY",
                        price=str(raw["trade"].loc[bar, "close"]),
                        quantity_base=str(raw["trade"].loc[bar, "volume"]),
                    ),
                ),
            ):
                events.append(
                    MarketEvent(
                        event_id=digest((symbol, kind, ms, payload)),
                        instrument=instrument,
                        clock=clock,
                        source=kind,
                        metadata_version=meta.version,
                        payload=payload,
                        quality_flags=("modeled_historical_bar_proxy",),
                    )
                )
        receipt_path = ROOT / (
            "artifacts/v2/binance-funding-sample-20261130/btc-2025-01-funding.json"
            if symbol == "BTCUSDT"
            else "artifacts/v2/binance-joint-funding-20261130/"
            + symbol[:-4].lower()
            + "-2025-01-funding.json"
        )
        if funding_root is None:
            receipt = json.loads(receipt_path.read_text())
            if (
                len(receipt["response"]) != 21
                or len({r["fundingTime"] for r in receipt["response"]}) != 21
            ):
                raise ValueError("incomplete funding sample")
        else:
            funding_root = Path(funding_root)
            funding_manifest = json.loads((funding_root / "manifest.json").read_text())[
                "files"
            ]
            funding_rows = []
            receipt_hashes = {}
            for path in sorted(funding_root.glob(symbol + "-*.json")):
                if file_digest(path) != funding_manifest[path.name]:
                    raise ValueError("funding receipt hash mismatch")
                receipt_hashes[path.name] = file_digest(path)
                funding_rows.extend(json.loads(path.read_text())["response"])
            selected_funding = [
                r
                for r in funding_rows
                if first <= r["fundingTime"] < ending.value // 1000000
            ]
            nominal = [
                (r["fundingTime"] + 14400000) // 28800000 * 28800000
                for r in selected_funding
            ]
            if nominal != list(range(first, int(ending.value // 1000000), 28800000)):
                raise ValueError("incomplete eight-hour settlement grid")
            receipt = {"response": selected_funding}
        for row in receipt["response"]:
            ms = row["fundingTime"]
            if row["symbol"] != symbol or not first <= ms < ending.value // 1000000:
                raise ValueError("unexpected settlement")
            events.append(
                MarketEvent(
                    event_id=digest((symbol, "funding", row)),
                    instrument=instrument,
                    clock=EventClock(
                        event_ms=ms,
                        available_ms=ms,
                        received_ms=ms,
                        availability_basis="estimated",
                    ),
                    source="funding",
                    metadata_version=meta.version,
                    payload=FundingEvent(
                        settlement_id=str(ms),
                        rate=row["fundingRate"],
                        reference_price=row["markPrice"],
                        reference_kind="mark",
                        interval_seconds=28800,
                    ),
                )
            )
        provenance[symbol] = {
            "seed": source,
            "funding_receipt_sha256": file_digest(receipt_path)
            if funding_root is None
            else digest(receipt_hashes),
            "forecasts_sha256": manifest[symbol + "-forecasts.csv.gz"],
            "models_sha256": manifest[symbol + "-models.json"],
        }
    events.sort(
        key=lambda e: (e.clock.known_ms, e.clock.event_ms, e.source, e.event_id)
    )
    clocks = tuple(
        frames["BTCUSDT"]
        .loc[
            (frames["BTCUSDT"].index >= beginning) & (frames["BTCUSDT"].index < ending)
        ]
        .index
    )
    returns = pd.DataFrame(
        {symbol: frames[symbol].outcome for symbol in SYMBOLS}
    ).dropna()
    returns = returns[returns.index.hour % 4 == 0]
    joint_cov = {}
    for origin in clocks[::4]:
        # Outcome at t is available at t+4h+5m; never estimate from the current label.
        available = returns.index + pd.Timedelta(hours=4, minutes=5)
        decision_ms = int(
            (origin + pd.Timedelta(minutes=5, milliseconds=1)).value // 1000000
        )
        eligible = returns[available.asi8 // 1000000 < decision_ms].tail(180)
        cov, count = covariance(
            eligible.to_numpy(),
            (eligible.index + pd.Timedelta(hours=4, minutes=5)).asi8 // 1000000,
            decision_ms,
        )
        joint_cov[origin] = (cov, count)
    return (
        metadata,
        events,
        frames,
        contexts,
        predictions,
        versions,
        joint_cov,
        provenance,
    )


def replay(data, method, slippage="0.0002", latency_ms=1, matched=False):
    metadata, events, frames, contexts, predictions, versions, joint_cov, _ = data
    engine = JointPaperEngine(
        metadata,
        fee_rate="0.0004",
        slippage=slippage,
        latency_ms=latency_ms,
        participation="0.01",
    )
    instruments = {m.instrument.instrument_id: m.instrument for m in metadata}
    modes = {
        symbol: (
            HierarchicalAggregator(tuple(s.domain for s in REGISTRY), context_dim=4)
            if method == "hierarchical"
            else OnlineAggregator(
                4,
                method if method in ("equal", "fixed_share", "contextual") else "equal",
                context_dim=4,
            )
        )
        for symbol in SYMBOLS
    }
    grouped = defaultdict(list)
    for event in events:
        grouped[event.clock.known_ms].append(event)
    pending, forecasts, aggregate, outcomes, batches, rejects, equity, optimization = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    common_abstentions = []
    for clock, group in sorted(grouped.items()):
        for event in group:
            engine.ingest(event)
        if any(e.payload.kind == "context" for e in group):
            equity.append(engine.ledger.snapshot())
        now = clock + 1
        for symbol, key, outcome, prediction in tuple(pending):
            if outcome.available_ms < now:
                modes[symbol].update(key, outcome, now)
                outcomes.append(
                    {
                        "asset": symbol,
                        "outcome": outcome,
                        "aggregate_prediction": prediction,
                    }
                )
                pending.remove((symbol, key, outcome, prediction))
        if clock % 14400000 != 300000:
            continue
        origin = pd.Timestamp(clock - 300000, unit="ms", tz="UTC")
        if origin not in joint_cov:
            continue
        if not all(origin in predictions[s].index for s in SYMBOLS):
            if not matched:
                raise ValueError("missing engineering forecast")
            common_abstentions.append(
                {
                    "origin": origin.isoformat(),
                    "reason": "missing immutable common forecast row",
                }
            )
            continue
        means, funding = [], []
        for symbol in SYMBOLS:
            row = predictions[symbol].loc[origin]
            asof = clock - 300000
            fs = tuple(
                Forecast(
                    forecast_id=digest(
                        (symbol, asof, s.expert_id, float(row[s.expert_id]))
                    ),
                    expert_id=s.expert_id,
                    expert_version=versions[symbol][j],
                    instrument=instruments[symbol],
                    asof_ms=asof,
                    produced_ms=clock,
                    target_id="mark_return_4h",
                    horizon_seconds=14400,
                    units="simple_return",
                    distribution=Distribution(
                        family="point", mean=float(row[s.expert_id])
                    ),
                    uncertainty=0.0,
                    feature_snapshot_id=digest(
                        (symbol, asof, contexts[symbol][origin].tolist())
                    ),
                    data_coverage=1.0,
                    valid_until_ms=now + 1,
                )
                for j, s in enumerate(REGISTRY)
            )
            forecasts.extend(fs)
            mean, weights = modes[symbol].predict(
                str(asof), fs, contexts[symbol][origin], now
            )
            if method == "single_model":
                mean = float(row.perp_ridge)
                weights = np.array(
                    [float(s.expert_id == "perp_ridge") for s in REGISTRY]
                )
            if method in ("cash", "passive_long", "static_risk", "momentum"):
                mean = 0.0
                weights = np.zeros(4)
            aggregate.append(
                {
                    "asset": symbol,
                    "asof_ms": asof,
                    "produced_ms": clock,
                    "mean": mean,
                    "weights": weights.tolist(),
                    "prediction_used_for_allocation": method
                    not in ("cash", "passive_long", "static_risk", "momentum"),
                }
            )
            means.append(mean)
            feature = frames[symbol].loc[origin]
            if feature.feature_available.value // 1000000 > clock:
                raise ValueError("future feature")
            funding.append(float(feature.funding_per_hour) * 4)
            outcome = Outcome(
                outcome_id=digest((symbol, asof, "mark4h")),
                instrument=instruments[symbol],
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
            )
            pending.append((symbol, str(asof), outcome, mean))
        state = engine.snapshot()
        account = state["account"]
        current = np.array(
            [
                float(
                    engine.ledger.positions.get(instruments[s], {"quantity": D("0")})[
                        "quantity"
                    ]
                    * engine.ledger.marks[instruments[s]]
                    / account.equity
                )
                for s in SYMBOLS
            ]
        )
        cov, count = joint_cov[origin]
        if method == "cash":
            weights, report = np.zeros(3), {"policy": "cash"}
        elif method == "passive_long":
            weights = np.full(3, 0.125) if not batches else current.copy()
            report = {"policy": "buy initial equal notionals then hold quantities"}
        elif method == "static_risk":
            inverse = 1 / np.sqrt(np.diag(cov))
            weights = np.minimum(0.375 * inverse / inverse.sum(), 0.25)
            report = {
                "policy": "past covariance inverse-volatility long, gross at most .375"
            }
        elif method == "momentum":
            weights = 0.125 * np.sign(
                [float(frames[s].loc[origin, "return_24h"]) for s in SYMBOLS]
            )
            report = {
                "policy": "sign of causal 24-hour mark return, .125 each before caps"
            }
        else:
            weights, report = optimize(
                means,
                cov,
                current,
                funding=funding,
                cost=0.0004 + float(slippage),
                scenarios=[[-0.3, -0.4, -0.5], [0.3, 0.4, 0.5]],
                limits=MATCHED_LIMITS if matched else None,
            )
        if matched and method != "passive_long":
            weights, capped = cap_predicted_risk(weights, cov)
            report = {
                "pre_cap_policy": report,
                "risk_budget": capped,
                "expected_return_final": float(np.asarray(means) @ weights),
                "expected_funding_final": float(np.asarray(funding) @ weights),
                "expected_execution_cost_final": float(
                    (0.0004 + float(slippage)) * np.abs(weights - current).sum()
                ),
            }
        optimization.append(
            {
                "decision_ms": now,
                "covariance": cov.tolist(),
                "past_rows": count,
                "expected_funding": funding,
                "weights": weights.tolist(),
                **report,
            }
        )
        targets = []
        for j, symbol in enumerate(SYMBOLS):
            i = instruments[symbol]
            mark = engine.ledger.marks[i]
            quantity = D(str(weights[j])) * account.equity / mark
            if method == "passive_long" and batches:
                quantity = engine.ledger.positions.get(i, {"quantity": D("0")})[
                    "quantity"
                ]
            targets.append(
                PortfolioTarget(
                    decision_id=digest((method, now, symbol)),
                    asof_ms=now,
                    instrument=i,
                    target_quantity_base=quantity,
                    target_notional_usd=quantity * mark,
                    target_weight=float(quantity * mark / account.equity),
                    leverage_setting=1,
                    margin_mode="cross",
                    forecast_ids=tuple(
                        f.forecast_id for f in forecasts[-12:] if f.instrument == i
                    ),
                    risk_snapshot_id=account.snapshot_id,
                )
            )
        try:
            batch = engine.admit(targets, state["version"], now + 7200000)
            batch["target_summary"] = [
                {
                    "asset": t.instrument.instrument_id,
                    "direction": "long"
                    if t.target_quantity_base > 0
                    else ("short" if t.target_quantity_base < 0 else "flat"),
                    "signed_quantity": str(t.target_quantity_base),
                    "signed_notional": str(t.target_notional_usd),
                    "allocation": t.target_weight,
                    "exchange_leverage_setting": t.leverage_setting,
                    "margin_mode": t.margin_mode,
                    "expected_funding_cost_usdt": str(
                        t.target_notional_usd * D(str(funding[j]))
                    ),
                    "expected_execution_cost_usdt": str(
                        abs(t.target_notional_usd - D(str(current[j])) * account.equity)
                        * (D("0.0004") + D(slippage))
                    ),
                    "risk_decision_id": next(
                        r.decision_id
                        for r in batch["risk"]
                        if r.target_id == t.decision_id
                    ),
                }
                for j, t in enumerate(targets)
            ]
            batches.append(batch)
        except PermissionError as error:
            rejects.append(
                {"decision_ms": now, "reason": str(error), "targets": targets}
            )
    # The last four-hour prediction has no endpoint inside this week; retain it
    # pending, without using the cached future label to manufacture feedback.
    fills = sorted(
        (f for oms in engine.oms.values() for f in oms.fills),
        key=lambda f: (f.time_ms, f.fill_id),
    )
    result = {
        "method": method,
        "forecasts": forecasts,
        "aggregate": aggregate,
        "outcomes": outcomes,
        "pending_outcomes": len(pending),
        "scored_expert_forecasts": 4 * sum(len(g.scored) for g in modes.values()),
        "batches": batches,
        "risk_rejects": rejects,
        "fills": fills,
        "equity": equity,
        "optimization": optimization,
        "checkpoint": engine.checkpoint(),
        "bridge": engine.ledger.bridge(),
        "margin": engine.stress(),
        "joint_stress": engine.stress(
            {
                instruments[s]: shock
                for s, shock in zip(SYMBOLS, ("-0.3", "-0.4", "-0.5"))
            },
            fee_cost="5",
            funding_cost="5",
        ),
    }
    if matched:
        result["common_abstentions"] = common_abstentions
        result["matched_risk_budget"] = True
    return result


def run(seed_root, output):
    if output.exists():
        raise ValueError("new output directory required")
    output.mkdir(parents=True)
    started = time.perf_counter()
    data = inputs(seed_root)
    config = {
        "run_id": "m7-joint-week-001",
        "protocol_sha256": file_digest(ROOT / "docs/v2/M7_JOINT_PROTOCOL.md"),
        "methods": METHODS,
        "source": data[-1],
        "event_count": len(data[1]),
        "metadata": data[0],
        "assumptions": [
            {"slippage": "0.0002", "latency_ms": 1},
            {"slippage": "0.0006", "latency_ms": 1},
            {"slippage": "0.0002", "latency_ms": 7200000},
        ],
        "financial_efficacy_claim": False,
    }
    publish(output, "config.json", config)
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
        (ROOT / "docs/v2/M7_JOINT_PROTOCOL.md").read_bytes()
    )
    publish(output, "events.json", data[1])
    rows = []
    for method in METHODS:
        for assumptions in config["assumptions"]:
            result = replay(data, method, **assumptions)
            if digest(result) != digest(replay(data, method, **assumptions)):
                raise ArithmeticError("non-deterministic joint replay")
            restored = JointPaperEngine.restore(result["checkpoint"])
            if digest(restored.checkpoint()) != digest(result["checkpoint"]):
                raise ArithmeticError("joint restore mismatch")
            name = (
                method
                + "-"
                + assumptions["slippage"]
                + "-"
                + str(assumptions["latency_ms"])
            )
            (output / (name + ".json.gz")).write_bytes(
                gzip.compress(canonical(result).encode(), mtime=0)
            )
            row = {
                "name": name,
                "identical_runs": True,
                "restored_identically": True,
                "fills": len(result["fills"]),
                "batches": len(result["batches"]),
                "risk_rejects": len(result["risk_rejects"]),
                "pending_outcomes": result["pending_outcomes"],
                "mature_aggregate_outcomes": len(result["outcomes"]),
                "bridge": result["bridge"],
                "equity_metrics": equity_metrics(result["equity"], 3600000),
                "margin": result["margin"],
                "joint_stress": result["joint_stress"],
                "turnover": str(
                    sum((f.quantity_base * f.price for f in result["fills"]), D("0"))
                ),
            }
            row["forecast_metrics"] = {
                symbol: forecast_metrics(
                    [
                        o["aggregate_prediction"]
                        for o in result["outcomes"]
                        if o["asset"] == symbol
                    ],
                    [
                        o["outcome"].value
                        for o in result["outcomes"]
                        if o["asset"] == symbol
                    ],
                )
                for symbol in SYMBOLS
            }
            rows.append(row)
            print(name + ": " + result["bridge"]["final_equity"], flush=True)
    publish(output, "summary.json", rows)
    publish(
        output,
        "manifest.json",
        {
            "files": {p.name: file_digest(p) for p in sorted(output.iterdir())},
            "elapsed_seconds": time.perf_counter() - started,
            "external_cost_usd": 0,
            "new_public_requests": 2,
            "limitations": [
                "one engineering week",
                "modeled historical availability and bar execution",
                "conservative cross 1x envelope, no venue liquidation/tier claims",
                "not efficacy, generalization or capacity acceptance",
            ],
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("seed_root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    with offline_runtime(ExecutionMode()):
        run(args.seed_root, args.output)
