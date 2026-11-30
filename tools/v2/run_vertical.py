"""Four-expert BTC financial integration with explicit low-fidelity fills."""

import argparse
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import pandas as pd  # noqa: E402
import numpy as np  # noqa: E402
from trading_agents.v2.cached import features, load_cached, COLUMNS  # noqa: E402
from trading_agents.v2.contracts import (  # noqa: E402
    EventClock,
    MarketEvent,
    PerpContext,
    Trade,
    FundingEvent,
    InstrumentKey,
    InstrumentMetadata,
)
from trading_agents.v2.experts import FittedExpert, REGISTRY  # noqa: E402
from trading_agents.v2.integration import ExpertProvider  # noqa: E402
from trading_agents.v2.learning import OnlineAggregator  # noqa: E402
from trading_agents.v2.metrics import equity_metrics, forecast_metrics  # noqa: E402
from trading_agents.v2.replay import replay  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import digest, canonical, file_digest, publish  # noqa: E402
from trading_agents.v2.structural_study import gates  # noqa: E402


def run(seed_root, funding_path, output, structural=False):
    if output.exists():
        raise ValueError("new output directory required")
    raw, source = load_cached(
        seed_root, ROOT / "pilots/free/forward/results/seed_manifest.json", "BTCUSDT"
    )
    frame = features(raw)
    training = frame[
        (frame.label_available < pd.Timestamp("2024-01-01", tz="UTC"))
        & frame.eligible_features
        & frame.eligible_outcome
    ]
    models = tuple(
        FittedExpert(s).fit(
            training[list(COLUMNS)].to_numpy(), training.outcome.to_numpy()
        )
        for s in REGISTRY
    )
    selected = frame[
        (frame.index >= pd.Timestamp("2025-01-01", tz="UTC"))
        & (frame.index < pd.Timestamp("2025-01-08", tz="UTC"))
    ]
    context_rows = None
    if structural:
        cols = [0, 3, 5]
        train = training[list(COLUMNS)].to_numpy()[:, cols]
        scaled = np.clip(
            (selected[list(COLUMNS)].to_numpy()[:, cols] - train.mean(axis=0))
            / np.maximum(train.std(axis=0), 1e-12),
            -5,
            5,
        )
        context_rows = {
            int(origin.value // 1000000): np.r_[1.0, scaled[j]]
            for j, origin in enumerate(selected.index)
        }
    instrument = InstrumentKey(
        venue="binance",
        market="linear_perpetual",
        instrument_id="BTCUSDT",
        underlying="BTC",
        quote_currency="USDT",
        settlement_currency="USDT",
    )
    first = int(selected.index[0].value // 1000000)
    metadata = InstrumentMetadata(
        instrument=instrument,
        version="engineering-linear-1",
        effective_ms=first - 1,
        available_ms=first - 1,
        tick_size="0.1",
        quantity_step="0.001",
        min_quantity="0.001",
        min_notional="5",
        max_leverage=1,
        maintenance_fraction=0.005,
        provenance="conservative engineering rules; historical tier schedule unverified",
    )
    events = []
    rows = {}
    for origin, row in selected.iterrows():
        ms = int(origin.value // 1000000)
        bar = origin - pd.Timedelta(hours=1)
        rows[ms] = row[list(COLUMNS)].to_numpy(dtype=float)
        clock = EventClock(
            event_ms=ms,
            available_ms=ms + 300000,
            received_ms=ms + 300000,
            availability_basis="estimated",
        )
        for kind, payload in [
            ("mark", PerpContext(mark_price=str(raw["mark"].loc[bar, "close"]))),
            (
                "trade",
                Trade(
                    trade_id="bar-proxy-" + str(ms),
                    side="BUY",
                    price=str(raw["trade"].loc[bar, "close"]),
                    quantity_base=str(raw["trade"].loc[bar, "volume"]),
                ),
            ),
        ]:
            events.append(
                MarketEvent(
                    event_id=digest((kind, ms, payload)),
                    instrument=instrument,
                    clock=clock,
                    source="bar-" + kind,
                    metadata_version=metadata.version,
                    payload=payload,
                    quality_flags=("modeled_historical_bar_proxy",),
                )
            )
    receipt = json.loads(funding_path.read_text())
    for row in receipt["response"]:
        ms = row["fundingTime"]
        if row["symbol"] != "BTCUSDT" or not first <= ms < int(
            pd.Timestamp("2025-01-08", tz="UTC").value // 1000000
        ):
            raise ValueError("unexpected funding sample")
        events.append(
            MarketEvent(
                event_id=digest(("funding", row)),
                instrument=instrument,
                clock=EventClock(
                    event_ms=ms,
                    available_ms=ms,
                    received_ms=ms,
                    availability_basis="estimated",
                ),
                source="funding-settlement",
                metadata_version=metadata.version,
                payload=FundingEvent(
                    settlement_id=str(ms),
                    rate=row["fundingRate"],
                    reference_price=row["markPrice"],
                    reference_kind="mark",
                    interval_seconds=28800,
                ),
            )
        )
    protocol = "M4_RUN_PROTOCOL.md" if structural else "M2_VERTICAL_PROTOCOL.md"
    config = {
        "run_id": "m4-financial-001" if structural else "v2-integrated-btc-week-001",
        "protocol_sha256": file_digest(ROOT / "docs/v2" / protocol),
        "seed_files": source,
        "funding_receipt_sha256": file_digest(funding_path),
        "source_sha256": {
            str(p.relative_to(ROOT)): file_digest(p)
            for p in sorted((ROOT / "trading_agents/v2").glob("*.py"))
        },
        "methods": ["no_trade", "equal", "fixed_share", "contextual", "hierarchical"]
        if structural
        else ["no_trade", "equal", "hedge", "fixed_share"],
        "assumptions": [
            {"slippage": "0.0002", "latency_ms": 1},
            {"slippage": "0.0006", "latency_ms": 1},
            {"slippage": "0.0002", "latency_ms": 7200000},
        ],
        "frozen_models": [m.snapshot() for m in models],
        "financial_efficacy_claim": False,
    }
    publish(output, "config.json", config)
    (output / "protocol.md").write_bytes((ROOT / "docs/v2" / protocol).read_bytes())
    publish(
        output,
        "source_snapshot.json",
        {
            str(p.relative_to(ROOT)): p.read_text()
            for directory in ("trading_agents/v2", "tools/v2")
            for p in sorted((ROOT / directory).glob("*.py"))
        },
    )
    publish(output, "funding_receipt.json", receipt)
    publish(output, "events.json", events)
    publish(output, "metadata.json", metadata)
    summaries = []
    for method in config["methods"]:
        for assumptions in config["assumptions"]:

            def execute():
                gate = None
                if method != "no_trade":
                    gate = (
                        gates(tuple(m.spec.domain for m in models), 4)[method]
                        if structural
                        else OnlineAggregator(4, method)
                    )
                return replay(
                    events,
                    metadata,
                    fee_rate="0.0004",
                    order_ttl_ms=7200000,
                    decision_cadence_ms=14400000,
                    expert_provider=ExpertProvider(models, rows, context_rows)
                    if method != "no_trade"
                    else None,
                    gate=gate,
                    **assumptions,
                )

            result = execute()
            if digest(result) != digest(execute()):
                raise ArithmeticError("non-deterministic integration replay")
            name = (
                method
                + "-"
                + assumptions["slippage"]
                + "-"
                + str(assumptions["latency_ms"])
            )
            with (output / (name + ".json.gz")).open("xb") as handle:
                handle.write(gzip.compress(canonical(result).encode(), mtime=0))
            # Marks after all events of each receipt clock include same-clock fills.
            by_time = {
                s.asof_ms: s for s in result["equity"] if s.asof_ms % 3600000 == 300000
            }
            marked = [by_time[t] for t in sorted(by_time)]
            outcomes = {o.start_ms: o for o in result["outcomes"]}
            scored = [f for f in result["forecasts"] if f.asof_ms in outcomes]
            metrics = forecast_metrics(
                [f.distribution.mean for f in scored],
                [outcomes[f.asof_ms].value for f in scored],
            )
            summaries.append(
                {
                    "name": name,
                    "identical_runs": True,
                    "forecasts": len(result["forecasts"]),
                    "expert_evidence": len(result["expert_evidence"]),
                    "fills": len(result["fills"]),
                    "funding_settlements": len(receipt["response"]),
                    "forecast_metrics": metrics,
                    "equity_metrics": equity_metrics(marked, 3600000),
                    "turnover_notional": str(
                        sum(f.quantity_base * f.price for f in result["fills"])
                    ),
                    "risk_rejects": sum(not r.approved for r in result["risk"]),
                    "bridge": result["bridge"],
                    "artifact_sha256": file_digest(output / (name + ".json.gz")),
                }
            )
    publish(output, "summary.json", summaries)
    publish(
        output,
        "manifest.json",
        {
            "config_sha256": digest(config),
            "files": {p.name: file_digest(p) for p in output.iterdir()},
            "cost_usd": 0,
            "limitations": [
                "One engineering week, not efficacy evidence",
                "Estimated historical availability",
                "Next completed-hour bar fill proxy",
                "Unsupported liquidation/margin tiers",
                "No joint portfolio",
            ],
        },
    )
    print(canonical(summaries))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("seed_root", type=Path)
    p.add_argument("funding", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--structural", action="store_true")
    args = p.parse_args()
    with offline_runtime(ExecutionMode()):
        run(args.seed_root, args.funding, args.output, structural=args.structural)
