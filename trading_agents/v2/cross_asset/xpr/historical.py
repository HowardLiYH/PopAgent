"""Frozen daily decisions, later hourly first prints, explicit settlement accounting."""

from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
import gzip
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd

from ...provenance import canonical
from ..panel import DAY, HOUR, DELAY
from .allocation import ResearchEngine, allocate
from .data import FundingRecord, NativePrices
from .fixtures import independent_equity_states
from .risk import ArchivedProvider, NativeRiskPanel, covariance

D = Decimal


def prepare():
    config = json.loads(Path("configs/v2/xpr_frozen.json").read_text())
    admission = json.loads(Path("configs/v2/xpr_replay_sources.json").read_text())
    instruments = json.loads(
        Path("artifacts/v2/xv-data-001/instruments.json").read_text()
    )
    if any(
        m["venue"] != "binance" or m["namespace"] != "usdsm" or m["currency"] != "USDT"
        for m in instruments.values()
    ):
        raise ValueError("mixed venue/account currency")
    prices = NativePrices(
        json.loads(Path("artifacts/v2/xv-data-001/sources.json").read_text()),
        instruments,
    )
    risk = NativeRiskPanel(
        pd.read_parquet(".evidence/xv-model-001/normalized.parquet"), instruments
    )
    provider = ArchivedProvider(".evidence/xv-model-001", instruments)
    records = [
        FundingRecord(**r)
        for r in pd.read_parquet(".evidence/xpr-funding-001/events.parquet").to_dict(
            "records"
        )
    ]
    decisions = {}
    coverage = []
    for sample in ("cross", "crypto2025"):
        universe = (
            config["symbols"] if sample == "cross" else config["baskets"]["crypto3"]
        )
        prepared = {}
        for t in sorted({t for s, t in provider.rows[sample]}):
            forecasts = {
                s: {p: provider.forecast(sample, s, t, p) for p in ("R0", "R1", "R2")}
                for s in universe
            }
            eligible = []
            omissions = {}
            for s in universe:
                reasons = []
                if t < admission["eligibility_start_ms"][sample][s]:
                    reasons.append("funding_source_suffix")
                if any(f.variance is None for f in forecasts[s].values()):
                    reasons.append("common_forecast_unavailable")
                if risk.correlation([s], t)[0] is None:
                    reasons.append("own_covariance_warmup")
                if prices.close(s, t - HOUR) is None:
                    reasons.append("valuation_missing")
                if reasons:
                    omissions[s] = reasons
                else:
                    eligible.append(s)
                coverage.append(
                    {
                        "sample": sample,
                        "origin": t,
                        "symbol": s,
                        "reasons": ";".join(reasons),
                        **{
                            p: forecasts[s][p].variance is not None
                            for p in forecasts[s]
                        },
                    }
                )
            correlation, mature = (
                risk.correlation(eligible, t) if eligible else (None, [])
            )
            prepared[t] = {
                "symbols": eligible,
                "omissions": omissions,
                "correlation": correlation,
                "mature_dates": mature,
                "variances": {
                    p: [forecasts[s][p].variance for s in eligible]
                    for p in ("R0", "R1", "R2")
                },
                "signs": risk.signs(eligible, t) if eligible else np.array([]),
            }
        decisions[sample] = prepared
    return config, admission, prices, records, decisions, pd.DataFrame(coverage)


def settlement(record, mode, prices):
    proxy = prices.funding_proxy(record.symbol, record.effective_ms)
    if mode == "native_trade_proxy":
        if proxy is None:
            return None
        boundary, reference = proxy
        kind = "proxy_settlement"
        basis = "native_trade_close_proxy"
    else:
        if record.reference is None or record.classification != "Regular":
            return None
        boundary = None
        reference = record.reference
        kind = "verified_settlement"
        basis = "observed_funding_reference"
    e = {
        "id": record.source_event_id,
        "schema": mode,
        "kind": kind,
        "known_ms": record.effective_ms + DELAY,
        "effective_ms": record.effective_ms,
        "symbol": record.symbol,
        "reference": reference,
        "rate": record.rate,
        "basis": basis,
        "classification": record.classification,
        "source_hash": record.source_hash,
        "source_event_id": record.source_event_id,
    }
    if boundary is not None:
        e["reference_boundary_ms"] = boundary
    return e


def simulate(sample, mode, policy, risk_policy, cost, prepared, output, deadline):
    config, admission, prices, records, decisions, _ = prepared
    universe = config["symbols"] if sample == "cross" else config["baskets"]["crypto3"]
    start = int(pd.Timestamp(config["samples"][sample][0], tz="UTC").timestamp() * 1000)
    end = (
        int(pd.Timestamp(config["samples"][sample][1], tz="UTC").timestamp() * 1000)
        + DAY
    )
    run_id = f"{sample}-{mode}-{policy}-{risk_policy}-c{cost}"
    engine = ResearchEngine(universe, mode, cost_multiplier=cost)
    events = []
    for t in range(start - HOUR, end + HOUR, HOUR):
        events.append((t + DELAY, 1, "valuation", t))
    for r in records:
        if r.symbol in universe and start <= r.effective_ms < end:
            events.append((r.effective_ms + DELAY, 0, "funding", r))
    for t in range(start, end, DAY):
        events.extend(
            [
                (t, 2, "decision", t),
                (t + HOUR, 3, "fills", t),
                (t + 2 * HOUR, 4, "expiry", t),
            ]
        )
    events.sort(
        key=lambda x: (
            x[0],
            x[1],
            x[3].source_event_id if x[2] == "funding" else str(x[3]),
        )
    )
    states = []
    decision_log = []
    funding_log = []
    skips = []

    def capture(identity, kind, t, boundary=None):
        a = engine.account
        equity = a.equity
        notionals = [p["q"] * a.prices[s] for s, p in a.positions.items() if p["q"]]
        states.append(
            {
                "action": identity,
                "kind": kind,
                "known_ms": t,
                "boundary": boundary,
                "state": {"equity": str(equity)},
                "cash": str(a.cash),
                "fees": str(a.fees),
                "funding": str(a.funding),
                "gross": float(sum(map(abs, notionals), D("0")) / equity)
                if equity > 0
                else None,
                "net": float(sum(notionals, D("0")) / equity) if equity > 0 else None,
                "held_assets": sum(p["q"] != 0 for p in a.positions.values()),
                "pending": len(engine.pending),
            }
        )

    for k, (known, _, kind, payload) in enumerate(events):
        if k % 500 == 0 and time.monotonic() > deadline:
            raise TimeoutError("45-minute execution phase exceeded")
        if kind == "valuation":
            native = {s: prices.close(s, payload) for s in universe}
            absent = [
                s
                for s, p in native.items()
                if p is None and engine.account.positions[s]["q"]
            ]
            if absent:
                raise ValueError("missing exposed valuation: " + str(absent))
            native = {s: p for s, p in native.items() if p is not None}
            if not native:
                continue
            identity = f"valuation-{payload}"
            engine.act(
                {
                    "id": identity,
                    "kind": "valuation",
                    "schema": mode,
                    "known_ms": known,
                    "boundary_ms": payload,
                    "prices": native,
                }
            )
            capture(identity, kind, known, payload)
        elif kind == "funding":
            r = payload
            held = engine.account.quantity_at(r.symbol, r.effective_ms)
            e = settlement(r, mode, prices)
            if e is None:
                if held:
                    raise ValueError("missing exposed funding price/classification")
                skips.append(
                    {
                        "source_event_id": r.source_event_id,
                        "reason": "no_eligible_settlement_input_zero_position",
                    }
                )
                continue
            e["held_quantity"] = str(held)
            engine.act(e)
            capture(e["id"], kind, known)
            proxy = prices.funding_proxy(r.symbol, r.effective_ms)
            cashflow = -held * D(e["reference"]) * D(r.rate)
            actual = (
                -held * D(r.reference) * D(r.rate) if r.reference is not None else None
            )
            proxyflow = -held * D(proxy[1]) * D(r.rate) if proxy else None
            funding_log.append(
                {
                    "id": r.source_event_id,
                    "symbol": r.symbol,
                    "effective_ms": r.effective_ms,
                    "held_quantity": str(held),
                    "reference": e["reference"],
                    "rate": r.rate,
                    "classification": r.classification,
                    "cashflow": str(cashflow),
                    "actual_same_quantity": None if actual is None else str(actual),
                    "proxy_same_quantity": None
                    if proxyflow is None
                    else str(proxyflow),
                }
            )
        elif kind == "decision":
            entry = decisions[sample].get(payload)
            symbols = entry["symbols"] if entry else []
            held = {s for s, p in engine.account.positions.items() if p["q"]}
            reason = None
            if policy == "P0":
                reason = "cash_control"
            elif not entry or entry["correlation"] is None:
                reason = "joint_covariance_unavailable"
            elif held - set(symbols):
                reason = "held_asset_ineligible_hold_whole_book"
            if reason:
                decision_log.append(
                    {"origin": payload, "reason": reason, "symbols": symbols}
                )
                continue
            variance = entry["variances"][risk_policy]
            sigma = covariance(variance, entry["correlation"])
            signs = np.ones(len(symbols)) if policy == "P1" else entry["signs"]
            weights = allocate(signs, variance, sigma)
            if weights is None:
                decision_log.append(
                    {
                        "origin": payload,
                        "reason": "safe_zero_or_invalid_risk_abstention",
                        "symbols": symbols,
                    }
                )
                continue
            identity = f"decision-{payload}"
            result = engine.propose_weights(
                identity, payload, dict(zip(symbols, weights))
            )
            capture(identity, kind, known)
            decision_log.append(
                {
                    "origin": payload,
                    "symbols": symbols,
                    "weights": weights.tolist(),
                    "forecast_annual_risk": float(
                        np.sqrt(weights @ sigma @ weights * 365)
                    ),
                    "forecast_hashes_source": "xpr-risk-001-r2/forecasts.parquet",
                    "reason": ";".join(result["reasons"]) or "admitted",
                    "orders": result["orders"],
                }
            )
        elif kind == "fills":
            # Decisions and immutable order IDs already exist before opening-price lookup.
            orders = sorted(
                list(engine.pending.values()),
                key=lambda o: (
                    abs(engine.account.positions[o["symbol"]]["q"] + o["remaining"])
                    >= abs(engine.account.positions[o["symbol"]]["q"]),
                    o["symbol"],
                ),
            )
            for order in orders:
                price = prices.open(order["symbol"], known)
                if price is None:
                    skips.append(
                        {"order_id": order["id"], "reason": "no_eligible_later_open"}
                    )
                    continue
                identity = "print-" + order["id"]
                engine.act(
                    {
                        "id": identity,
                        "kind": "print",
                        "known_ms": known,
                        "order_id": order["id"],
                        "price": price,
                        "available_quantity": str(abs(order["remaining"])),
                    }
                )
                capture(identity, "print", known)
        else:
            identity = f"expiry-{known}"
            engine.act({"id": identity, "kind": "expiry", "known_ms": known})
            capture(identity, kind, known)
    external_error = independent_equity_states(engine, states)
    checkpoint = engine.checkpoint()
    restored = ResearchEngine.restore(checkpoint)
    if restored.checkpoint() != checkpoint:
        raise ValueError("restore mismatch")
    # The restored engine re-executes every declared event and independently admits every order.
    reference_state = engine.account.state()
    bundle = {
        "init": {
            "symbols": universe,
            "mode": mode,
            "initial": "10000",
            "cost_multiplier": cost,
        },
        "actions": engine.actions,
        "final_account_state": reference_state,
        "final_chain": engine.actions[-1]["chain"],
        "orders": engine.orders,
    }
    with gzip.open(output / (run_id + ".json.gz"), "wt") as handle:
        handle.write(canonical(bundle) + "\n")
    pd.DataFrame(decision_log).to_parquet(
        output / (run_id + "-decisions.parquet"), index=False
    )
    pd.DataFrame(funding_log).to_parquet(
        output / (run_id + "-funding.parquet"), index=False
    )
    flat = [
        {**{k: v for k, v in s.items() if k != "state"}, "equity": s["state"]["equity"]}
        for s in states
    ]
    state_frame = pd.DataFrame(flat)
    state_frame.to_parquet(output / (run_id + "-states.parquet"), index=False)
    (output / (run_id + "-skips.json")).write_text(json.dumps(skips, indent=2) + "\n")
    equity = np.array([float(s["state"]["equity"]) for s in states])
    peaks = np.maximum.accumulate(equity)
    hourly = state_frame[
        (state_frame.kind == "valuation") & (state_frame.boundary >= start)
    ].copy()
    daily = hourly[hourly.boundary.mod(DAY) == 0].copy()
    daily["equity"] = daily.equity.astype(float)
    daily["return"] = daily.equity.pct_change()
    daily["fees"] = daily.fees.astype(float)
    daily["funding"] = daily.funding.astype(float)
    daily["exposure_price_return"] = (
        daily.equity.diff() + daily.fees.diff() - daily.funding.diff()
    ) / daily.equity.shift(1)
    daily = daily[daily["return"].notna()]
    daily["origin"] = daily.boundary.astype("int64") - DAY
    daily[["origin", "return", "exposure_price_return", "equity"]].to_parquet(
        output / (run_id + "-daily.parquet"), index=False
    )
    fills = [
        r
        for r in engine.actions
        if r["command"]["kind"] == "print" and r["result"].get("fill")
    ]
    slip = sum((D(r["result"]["slippage_cost"]) for r in fills), D("0"))
    fixed_extra = D("0")
    if cost == 1:
        for r in fills:
            q = D(r["result"]["quantity"])
            raw = D(r["command"]["price"])
            px = D(r["result"]["price"])
            twice = (raw * (1 + D(".0002") * (1 if q > 0 else -1))).quantize(
                D(".00000001"), rounding=ROUND_CEILING if q > 0 else ROUND_FLOOR
            )
            fixed_extra += (
                q * (twice - px) + abs(q * twice) * D(".001") - D(r["result"]["fee"])
            )
    funding_actual_proxy = {}
    for s in universe:
        g = [
            r
            for r in funding_log
            if r["symbol"] == s
            and r["actual_same_quantity"] is not None
            and r["proxy_same_quantity"] is not None
        ]
        if g:
            funding_actual_proxy[s] = {
                "events": len(g),
                "held_events": sum(D(r["held_quantity"]) != 0 for r in g),
                "actual_minus_proxy": str(
                    sum(
                        (
                            D(r["actual_same_quantity"]) - D(r["proxy_same_quantity"])
                            for r in g
                        ),
                        D("0"),
                    )
                ),
                "max_abs_event_difference": str(
                    max(
                        abs(D(r["actual_same_quantity"]) - D(r["proxy_same_quantity"]))
                        for r in g
                    )
                ),
            }
    stats = {
        "run_id": run_id,
        "sample": sample,
        "mode": mode,
        "policy": policy,
        "risk_policy": risk_policy,
        "cost_multiplier": cost,
        "start_ms": start,
        "end_ms": end,
        "days": len(daily),
        "final_equity": float(engine.account.equity),
        "return_pct": 100 * (float(engine.account.equity) / 10000 - 1),
        "max_drawdown_pct": 100 * float(np.min(equity / peaks - 1)),
        "annualized_equity_vol": float(daily["return"].std(ddof=1) * np.sqrt(365)),
        "annualized_exposure_price_vol": float(
            daily.exposure_price_return.std(ddof=1) * np.sqrt(365)
        ),
        "mean_gross": float(hourly.gross.mean()),
        "max_gross": float(hourly.gross.max()),
        "mean_net": float(hourly.net.mean()),
        "max_held_assets": int(hourly.held_assets.max()),
        "exposed_hours": int((hourly.held_assets > 0).sum()),
        "gross_over_one_hours": int((hourly.gross > 1).sum()),
        "turnover_notional": str(engine.account.turnover),
        "fees": str(engine.account.fees),
        "funding": str(engine.account.funding),
        "slippage_cost": str(slip),
        "cash": str(engine.account.cash),
        "final_positions": reference_state["positions"],
        "fills": len(fills),
        "rejected_proposals": sum(
            r.get("reason") not in ("admitted", "cash_control") for r in decision_log
        ),
        "expired_orders": sum(o["status"] == "expired" for o in engine.orders.values()),
        "states": len(states),
        "max_internal_error": str(engine.account.max_error),
        "max_external_error": external_error,
        "restored_and_reexecuted": "exact",
        "chain": engine.actions[-1]["chain"],
        "unknown_classification_events": sum(
            r["classification"] == "UNKNOWN" for r in funding_log
        ),
        "unknown_classification_held_events": sum(
            r["classification"] == "UNKNOWN" and D(r["held_quantity"]) != 0
            for r in funding_log
        ),
        "funding_price_stress_equity": {
            str(m): float(engine.account.equity + engine.account.funding * D(str(m)))
            for m in (-0.05, -0.01, 0.01, 0.05)
        },
        "actual_vs_proxy_same_quantities": funding_actual_proxy,
        "fixed_intent_double_cost_equity": float(engine.account.equity - fixed_extra)
        if cost == 1
        else None,
        "mean_proposed_annual_risk": float(
            np.mean(
                [
                    r["forecast_annual_risk"]
                    for r in decision_log
                    if "forecast_annual_risk" in r
                ]
            )
        )
        if any("forecast_annual_risk" in r for r in decision_log)
        else 0.0,
        "zero_reinitializations": True,
        "terminal_inventory": "unliquidated native trade valuation",
        "coverage_limit": "funding complete suffix, not full-period thirteen simultaneous contracts"
        if sample == "cross"
        else "verified funding inputs do not establish venue margin fidelity",
    }
    return stats
