"""Static local evidence view. No hosted service or live transport."""

from dataclasses import asdict
from decimal import Decimal
import html
import json

from ..provenance import canonical


def evidence_view(runtime):
    account = runtime.engine.account
    reserve = Decimal(0)
    for symbol, position in account.positions.items():
        quantities = [position["q"]] + [
            position["q"] + order["remaining"]
            for order in runtime.engine.pending.values()
            if order["symbol"] == symbol
        ]
        if symbol in account.prices:
            reserve += max(abs(q) for q in quantities) * account.prices[symbol]
    buffered = reserve * (1 + Decimal(".02") + runtime.engine.fee + runtime.engine.slip)
    forecasts = [
        dict(
            id=k,
            **asdict(p),
            mature=k in runtime.outcomes,
            uncertainty="point risk forecast; no calibrated learned distribution enabled",
        )
        for k, p in runtime.forecasts.items()
    ]
    return dict(
        schema=1,
        mode="offline research; logger disabled; no orders transmitted",
        universe=list(runtime.engine.account.symbols),
        registry=runtime.registry.state(),
        coverage=runtime.masks(max(0, runtime.last_ms)),
        forecasts=forecasts,
        features=runtime.features,
        aggregate_fragility={
            "status": "unavailable",
            "reason": "no eligible contemporaneous liquidation zones/depth",
        },
        expert_competence={
            "status": "no learned router enabled",
            "risk_scores": list(runtime.outcomes.values()),
            "note": "synthetic outcomes are engineering checks, not market competence",
        },
        expert_weights={
            "price_ewma": 1.0,
            "scope": "single risk control; no directional aggregate",
        },
        margin={
            "basis": "modeled XP account and full pending-order reserves",
            "venue_accurate": False,
            "reserved_notional": str(reserve),
            "buffered_reserve": str(buffered),
            "equity_headroom": str(account.equity - buffered),
        },
        risk_decisions=[
            row for row in runtime.events if row["event"]["kind"] == "decision"
        ],
        pending_outcomes=len(forecasts) - len(runtime.outcomes),
        mature_outcomes=list(runtime.outcomes.values()),
        positions=runtime.engine.account.state(),
        pending_orders=runtime.engine.pending,
        costs=dict(
            fees=runtime.engine.account.fees, funding=runtime.engine.account.funding
        ),
        reconciliation_error=str(runtime.engine.account.reconcile()),
        metrics=runtime.metrics,
        research_decisions=[
            "O1 closed: no demonstrated incremental information",
            "Flow-risk closed: inconclusive small improvement",
            "Learning expansion deferred",
            "Scientific R11 and prospective confirmation not authorized",
        ],
        warnings=[
            "Native trade proxy valuation and modeled execution; no venue-accurate TradFi P&L",
            "Missing domains are unavailable, not zero",
            "Synthetic enabled sources exist only in fixture mode",
            "No large-capital trading capacity or alpha claim",
        ],
    )


def write_report(runtime, path):
    view = evidence_view(runtime)
    text = json.dumps(json.loads(canonical(view)), indent=2)
    path.write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>PopAgent offline evidence</title><style>body{font:16px system-ui;margin:3rem;max-width:1100px;color:#182634}pre{white-space:pre-wrap;background:#edf2f6;padding:1rem;border-radius:8px}h1{color:#164e63}</style><h1>PopAgent offline research evidence</h1><p>Scope-limited replay. No live execution or scientific promotion.</p><pre>'
        + html.escape(text)
        + "</pre></html>"
    )
    return view
