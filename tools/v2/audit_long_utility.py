"""Audit complete long-study exports with a separate cash-flow equity reference."""

import argparse
from collections import defaultdict
from decimal import Decimal as D
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from trading_agents.v2 import contracts as c  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402
from trading_agents.v2.provenance import digest, file_digest, publish  # noqa: E402
from tools.v2.run_long_utility import PERIODS, POLICIES, PROFILES, comparisons  # noqa: E402


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, message, tolerance=D("0.000000000001")):
    require(abs(D(str(actual)) - D(str(expected))) <= tolerance, message)


def read_gzip(path):
    return json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))


def reference_equity(events, fills, states):
    """Self-financing cash plus signed mark notionals; no production ledger calls."""
    timeline = defaultdict(list)
    for e in events:
        timeline[e["clock"]["received_ms"]].append(("event", e))
    for f in fills:
        timeline[f["time_ms"]].append(("fill", f))
    snapshots = {s["asof_ms"]: s for s in states}
    require(len(snapshots) == len(states), "duplicate equity time")
    cash, fees, funding = D("10000"), D("0"), D("0")
    quantity, marks = defaultdict(lambda: D("0")), {}
    maximum_error = D("0")
    checked = 0
    for time, items in sorted(timeline.items()):
        for kind, item in items:
            asset = item["instrument"]["instrument_id"]
            if kind == "fill":
                delta = D(item["quantity_base"]) * (1 if item["side"] == "BUY" else -1)
                fee = D(item["fee_settlement"])
                quantity[asset] += delta
                cash -= delta * D(item["price"]) + fee
                fees += fee
            else:
                p = item["payload"]
                if p["kind"] == "context":
                    marks[asset] = D(p["mark_price"])
                elif p["kind"] == "funding":
                    charge = -quantity[asset] * D(p["reference_price"]) * D(p["rate"])
                    cash += charge
                    funding += charge
        if time in snapshots:
            s = snapshots[time]
            equity = cash + sum((q * marks[a] for a, q in quantity.items()), D("0"))
            maximum_error = max(maximum_error, abs(equity - D(s["equity"])))
            close(equity, s["equity"], "cash-flow equity discrepancy")
            close(fees, s["fees_paid"], "fee discrepancy")
            close(funding, s["funding_pnl"], "settlement discrepancy")
            for position in s["positions"]:
                a = position["asset"]
                require(quantity[a] == D(position["quantity"]), "quantity discrepancy")
                close(
                    quantity[a] * marks[a], position["notional"], "notional discrepancy"
                )
            require(D(s["external_flows"]) == 0, "unexpected external flow")
            checked += 1
    require(checked == len(states), "unreconstructed equity observation")
    return {
        "hourly_states_reconstructed": checked,
        "maximum_equity_error_usdt": str(maximum_error),
        "fees": str(fees),
        "funding_pnl": str(funding),
    }


def audit_trial(value, summary, events):
    allowed = {
        "aggregate",
        "batches",
        "bridge",
        "checkpoint_reference",
        "common_abstentions",
        "equity",
        "fills",
        "forecast_contract_count",
        "forecast_contracts_sha256",
        "joint_stress",
        "margin",
        "matched_risk_budget",
        "method",
        "optimization",
        "outcomes",
        "pending_outcomes",
        "risk_rejects",
        "scored_expert_forecasts",
    }
    require(set(value) == allowed, "unexpected compact record field")
    require(
        value["matched_risk_budget"] and value["method"] == summary["method"],
        "policy identity",
    )
    require(
        summary["identical_repeated_run"] and summary["checkpoint_restored_exactly"],
        "missing replay/restore evidence",
    )
    intents = {}
    targets = {}
    for batch in value["batches"]:
        require(len(batch["targets"]) == len(batch["risk"]) == 3, "joint batch shape")
        for field, cls in (
            ("targets", c.PortfolioTarget),
            ("risk", c.RiskDecision),
            ("intents", c.OrderIntent),
        ):
            for row in batch[field]:
                cls.model_validate_json(json.dumps(row))
        for target in batch["targets"]:
            require(target["decision_id"] not in targets, "duplicate target")
            targets[target["decision_id"]] = target
        for risk in batch["risk"]:
            require(
                risk["approved"]
                and risk["target_sha256"] == digest(targets[risk["target_id"]]),
                "unbound risk approval",
            )
            require(
                risk["account_snapshot_id"] == batch["account_snapshot_id"],
                "mixed account state",
            )
        for intent in batch["intents"]:
            require(intent["intent_id"] not in intents, "duplicate intent")
            intents[intent["intent_id"]] = intent
    for rejected in value["risk_rejects"]:
        for target in rejected["targets"]:
            c.PortfolioTarget.model_validate_json(json.dumps(target))
    trades = {
        (e["clock"]["received_ms"], e["instrument"]["instrument_id"]): e
        for e in events
        if e["payload"]["kind"] == "trade"
    }
    filled = defaultdict(lambda: D("0"))
    ids = set()
    for f in value["fills"]:
        c.Fill.model_validate_json(json.dumps(f))
        require(f["fill_id"] not in ids, "duplicate fill")
        ids.add(f["fill_id"])
        intent = intents[f["intent_id"]]
        trade = trades[(f["time_ms"], f["instrument"]["instrument_id"])]
        latency = 7200000 if summary["profile"] == "late" else 1
        require(
            trade["clock"]["event_ms"] > intent["created_ms"],
            "fill uses old observation",
        )
        require(
            intent["created_ms"] + latency <= f["time_ms"] < intent["expires_ms"],
            "fill latency/expiry",
        )
        require(
            f["side"] == intent["side"] and f["instrument"] == intent["instrument"],
            "fill instrument/side",
        )
        close(
            D(f["quantity_base"]) * D(f["price"]) * D(".0004"),
            f["fee_settlement"],
            "fee rate",
        )
        filled[f["intent_id"]] += D(f["quantity_base"])
        require(filled[f["intent_id"]] <= D(intent["quantity_base"]), "overfill")
    if summary["profile"] == "late":
        require(not value["fills"], "late-profile fill despite expiry")
    for a in value["aggregate"]:
        weights = np.asarray(a["weights"])
        require(
            np.isfinite(weights).all() and np.all(weights >= 0), "aggregate weights"
        )
        require(
            abs(weights.sum() - int(a["prediction_used_for_allocation"])) < 1e-12,
            "aggregate mass",
        )
        require(
            a["asof_ms"] <= a["produced_ms"] < a["asof_ms"] + 14400000,
            "forecast horizon",
        )
    require(
        value["scored_expert_forecasts"] == 4 * len(value["outcomes"]),
        "mature feedback count",
    )
    require(
        value["forecast_contract_count"]
        == 4 * (len(value["outcomes"]) + value["pending_outcomes"]),
        "pending feedback count",
    )
    for r in value["optimization"]:
        w, cov = np.asarray(r["weights"]), np.asarray(r["covariance"])
        require(
            cov.shape == (3, 3) and np.allclose(cov, cov.T), "covariance shape/symmetry"
        )
        require(np.linalg.eigvalsh(cov).min() >= -1e-12, "non-PSD covariance")
        if value["method"] != "passive_long":
            close(
                float(np.sqrt(max(0, w @ cov @ w))),
                r["risk_budget"]["predicted_sd_after"],
                "predicted risk",
            )
            require(np.sqrt(max(0, w @ cov @ w)) <= 0.005 + 1e-12, "risk ceiling")
            require(
                abs(w).sum() <= 0.375 + 1e-12
                and abs(w).max() <= 0.25 + 1e-12
                and abs(w.sum()) <= 0.375 + 1e-12,
                "proposal exposure ceiling",
            )
            require(
                abs(np.asarray([0.3, 0.4, 0.5]) @ w) <= 0.15 + 1e-12,
                "stress-loss ceiling",
            )
    financial = reference_equity(events, value["fills"], value["equity"])
    eq = np.array([float(s["equity"]) for s in value["equity"]])
    times = np.array([s["asof_ms"] for s in value["equity"]])
    require(np.all(np.diff(times) == 3600000), "missing hourly state")
    close(eq[-1] / 10000 - 1, summary["net_return"], "net return")
    close(
        float(np.max(1 - eq / np.maximum.accumulate(eq))),
        summary["max_drawdown"],
        "drawdown",
    )
    close(
        sum(float(D(f["quantity_base"]) * D(f["price"])) for f in value["fills"])
        / 10000,
        summary["turnover_initial_equity_units"],
        "turnover",
    )
    require(
        len(value["fills"]) == summary["fills"] and len(eq) == summary["marked_hours"],
        "summary counts",
    )
    b = value["bridge"]
    close(
        D(b["initial"])
        + D(b["external_flows"])
        + D(b["mark_and_execution_pnl"])
        + D(b["funding_pnl"])
        - D(b["fees"]),
        b["final_equity"],
        "account bridge",
    )
    close(value["equity"][-1]["equity"], b["final_equity"], "terminal equity")
    require(value["bridge"] == summary["bridge"], "summary bridge")
    return financial, eq[4::4] / eq[:-4:4] - 1 if np.all(eq > 0) else None


def audit(directory):
    manifest = json.loads((directory / "manifest.json").read_text())
    require(
        manifest["trial_count"] == 54 and manifest["network_requests"] == 0,
        "incomplete/nonoffline study",
    )
    for name, identity in manifest["files"].items():
        require(
            Path(name).name == name and file_digest(directory / name) == identity,
            "public manifest mismatch: " + name,
        )
    records, rows, returns = [], {}, {}
    for period, _, _ in PERIODS:
        events = read_gzip(directory / (period + "-events.json.gz"))
        for event in events:
            c.MarketEvent.model_validate_json(json.dumps(event))
        identity = json.loads(
            (directory / (period + "-input-manifest.json")).read_text()
        )
        require(digest(events) == identity["events_sha256"], "event identity")
        common_forecasts, common_abstentions = None, None
        for profile, _, _ in PROFILES:
            for method in POLICIES:
                name = f"{period}-{profile}-{method}"
                path = directory / (name + ".json.gz")
                value = read_gzip(path)
                summary = json.loads((directory / (name + "-summary.json")).read_text())
                financial, r = audit_trial(value, summary, events)
                ref = value["checkpoint_reference"]
                require(
                    ref["file"] in manifest["local_checkpoints"],
                    "missing local checkpoint identity",
                )
                require(
                    file_digest(directory / ref["file"])
                    == ref["file_sha256"]
                    == manifest["local_checkpoints"][ref["file"]],
                    "local checkpoint hash",
                )
                if common_forecasts is None:
                    common_forecasts, common_abstentions = (
                        value["forecast_contracts_sha256"],
                        value["common_abstentions"],
                    )
                require(
                    value["forecast_contracts_sha256"] == common_forecasts
                    and value["common_abstentions"] == common_abstentions,
                    "unmatched common inputs",
                )
                key = (period, profile, method)
                rows[key], returns[key] = summary, r
                records.append(
                    {
                        "file": path.name,
                        "sha256": file_digest(path),
                        "bytes": path.stat().st_size,
                        "fully_parsed": True,
                        **financial,
                    }
                )
                print(name + ": audited", flush=True)
    require(
        comparisons(rows, returns)
        == json.loads((directory / "comparisons.json").read_text()),
        "saved paired comparison mismatch",
    )
    return {
        "trial_count": len(records),
        "files": records,
        "total_record_bytes": sum(r["bytes"] for r in records),
        "scope": "public historical inputs and simulated accounts only",
        "independent_cash_flow_reference": True,
        "independent_human_review": False,
        "all_comparisons_reproduced": True,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        result = audit(args.directory)
        publish(args.output.parent, args.output.name, result)
