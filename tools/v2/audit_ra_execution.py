"""Audit frozen executions; no model fitting, order admission or PnL changes."""

import argparse
import csv
from decimal import Decimal as D, localcontext
import gzip
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

import pandas as pd

from trading_agents.v2.execution_audit.diagnostics import (
    HOUR,
    fee_charge,
    latest_available_hour,
    notional_flag,
    quantity_flags,
    reduction_compatible,
    scheduled_minimum,
    volume_ratio,
)
from trading_agents.v2.guards import ExecutionMode, offline_runtime


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def load_bars(root):
    bars = {}
    for source in read(root / ".evidence/ef-inputs-001/trade_sources.json"):
        path = root / source["path"]
        if digest(path) != source["sha256"]:
            raise ValueError("native trade source changed")
        with zipfile.ZipFile(path) as archive:
            if len(archive.namelist()) != 1:
                raise ValueError("unexpected archive members")
            rows = csv.reader(io.StringIO(archive.read(archive.namelist()[0]).decode()))
            for row in rows:
                if row[0] == "open_time":
                    continue
                t = int(row[0])
                key = source["symbol"], t
                if key in bars or t % HOUR or int(row[6]) != t + HOUR - 1:
                    raise ValueError("duplicate or malformed native hour")
                bars[key] = dict(
                    open_ms=t,
                    boundary_ms=t + HOUR,
                    open=row[1],
                    high=row[2],
                    low=row[3],
                    volume=row[5],
                    quote_volume=row[7],
                    trades=int(row[8]),
                    source_sha256=source["sha256"],
                )
    return bars


def audit_fill(fill, order, position, scenario, metadata, bars, marks, cost):
    symbol, q = fill["symbol"], D(fill["quantity"])
    created, effective = int(fill["created_ms"]), int(fill["effective_ms"])
    if (
        q != D(order["quantity"])
        or D(order["remaining"]) != 0
        or order["status"] != "filled"
        or order["symbol"] != symbol
        or order["created_ms"] != created
        or effective <= created
    ):
        raise ValueError("expected one complete later fill per frozen order")
    actual = bars[symbol, effective]
    if (
        D(actual["open"]) != D(fill["raw_trade_open"])
        or actual["source_sha256"] != fill["source_hash"]
    ):
        raise ValueError("fill native source mismatch")
    decision_bar = latest_available_hour(symbol, created, bars)
    fill_prior = latest_available_hour(symbol, effective, bars)
    decision_mark = latest_available_hour(symbol, created, marks)
    if decision_mark is None or decision_bar is None or fill_prior is None:
        raise ValueError("missing causal audit input")
    # This is the last model-available native close, not the exchange's instantaneous mark.
    mark = decision_mark["close"]
    reduce = reduction_compatible(q, position)
    hist_notional = notional_flag(q, mark, scenario["min_notional"][symbol])
    sol_min = (
        scheduled_minimum(created, scenario["sol_minimum_quantity"])
        if symbol == "SOLUSDT"
        else None
    )
    filters = metadata[symbol]["filters"]
    current = filters["MARKET_LOT_SIZE"]
    flags = quantity_flags(q, current["minQty"], current["maxQty"], current["stepSize"])
    expected_fee = fee_charge(q, fill["price"], D(".0005") * cost)
    error = abs(expected_fee - D(fill["fee"]))
    if error > D("1e-18"):
        raise ValueError("frozen fee identity failed")
    return dict(
        symbol=symbol,
        order_id=fill["order_id"],
        created_ms=created,
        effective_ms=effective,
        quantity=str(q),
        position_before=str(position),
        original_fee=fill["fee"],
        fee_identity_error=str(error),
        fee_schedule_history="unknown",
        historical_eligibility="unknown",
        historical_notional_scenario_flag=hist_notional,
        historical_quantity_scenario_flag=None
        if sol_min is None
        else abs(q) < D(sol_min),
        sol_scheduled_minimum=sol_min,
        reduction_compatible=reduce,
        actual_reduce_only_flag=False,
        hypothetical_reduce_only_notional_flag=(False if reduce else hist_notional),
        submission_mark_close=mark,
        submission_mark_boundary=decision_mark["boundary_ms"],
        submission_mark_source=decision_mark["source_sha256"],
        current_only_below_minimum=flags["below_minimum"],
        current_only_above_maximum=flags["above_maximum"],
        current_only_off_step=flags["off_step"],
        current_only_notional_flag=notional_flag(
            q, mark, filters["MIN_NOTIONAL"]["notional"]
        ),
        decision_prior_volume_ratio=volume_ratio(q, decision_bar),
        fill_prior_volume_ratio=volume_ratio(q, fill_prior),
        fill_hour_expost_volume_ratio=volume_ratio(q, actual),
        decision_volume_boundary=decision_bar["boundary_ms"],
        fill_prior_volume_boundary=fill_prior["boundary_ms"],
        fill_hour_volume=actual["volume"],
        fill_hour_trade_count=actual["trades"],
        fill_hour_quote_volume=actual["quote_volume"],
        source_sha256=actual["source_sha256"],
        assumed_price_outside_observed_hour_range=(
            D(fill["price"]) < D(actual["low"]) or D(fill["price"]) > D(actual["high"])
        ),
    )


def summarize(rows):
    result = dict(fills=len(rows))
    for field in [
        "historical_notional_scenario_flag",
        "historical_quantity_scenario_flag",
        "hypothetical_reduce_only_notional_flag",
        "reduction_compatible",
        "current_only_below_minimum",
        "current_only_above_maximum",
        "current_only_off_step",
        "current_only_notional_flag",
        "assumed_price_outside_observed_hour_range",
    ]:
        result[field] = dict(
            flagged=sum(r[field] is True for r in rows),
            unknown=sum(r[field] is None for r in rows),
        )
    for field in [
        "decision_prior_volume_ratio",
        "fill_prior_volume_ratio",
        "fill_hour_expost_volume_ratio",
    ]:
        values = pd.Series(
            [r[field] for r in rows if r[field] is not None], dtype=float
        )
        result[field] = dict(
            known=len(values),
            unknown=len(rows) - len(values),
            p50=None if values.empty else float(values.quantile(0.5)),
            p95=None if values.empty else float(values.quantile(0.95)),
            max=None if values.empty else float(values.max()),
        )
    result["fees"] = str(sum((D(r["original_fee"]) for r in rows), D(0)))
    result["historical_eligibility"] = "unknown" if rows else "no orders"
    return result


def run(root, output, artifact):
    inputs = {}
    for name in ["ra_audit_frozen", "ra_order_inputs", "ra_diagnostic_inputs"]:
        inputs.update(read(root / f"configs/v2/{name}.json")["inputs"])
    for name, sha in inputs.items():
        if digest(root / name) != sha:
            raise ValueError("frozen input changed: " + name)
    bars = load_bars(root)
    marks = {
        (r["symbol"], r["open_ms"]): r
        for r in pd.read_parquet(
            root / ".evidence/ef-inputs-001/marks.parquet"
        ).to_dict("records")
    }
    scenario = read(root / "configs/v2/ra_rule_scenarios.json")
    metadata = read(root / "artifacts/v2/ra1-sources-001/sources.json")[
        "exchangeInfo.json"
    ]
    cases = read(root / "artifacts/v2/ef3-replay-001/results.json")
    output.mkdir(parents=True, exist_ok=False)
    artifact.mkdir(parents=True, exist_ok=False)
    summaries, all_rows = [], []
    for case in cases:
        name = case["run_id"]
        prefix = root / ".evidence/ef-replay-001" / name
        fills = pd.read_parquet(str(prefix) + "-fills.parquet").to_dict("records")
        original = json.loads(
            gzip.decompress(Path(str(prefix) + ".json.gz").read_bytes())
        )
        if len({f["order_id"] for f in fills}) != len(fills):
            raise ValueError(
                "partial fills require order aggregation before eligibility audit"
            )
        positions = {s: D(0) for s in ("BTCUSDT", "ETHUSDT", "SOLUSDT")}
        rows = []
        for f in sorted(fills, key=lambda f: (f["effective_ms"], f["order_id"])):
            s = f["symbol"]
            row = audit_fill(
                f,
                original["orders"][f["order_id"]],
                positions[s],
                scenario,
                metadata,
                bars,
                marks,
                case["cost_multiplier"],
            )
            positions[s] += D(f["quantity"])
            rows.append(dict(case=name, **row))
        total = summarize(rows)
        if D(total["fees"]) != D(case["fees"]) or len(rows) != case["fills"]:
            raise ValueError("case fee/count reconciliation failed")
        for s, q in positions.items():
            if q != D(case["final_positions"][s]["q"]):
                raise ValueError("inventory reconstruction failed")
        summaries.append(
            dict(
                case=name,
                total=total,
                assets={
                    s: summarize([r for r in rows if r["symbol"] == s])
                    for s in positions
                },
            )
        )
        all_rows.extend(rows)
    frame = pd.DataFrame(all_rows)
    frame.to_parquet(output / "orders.parquet", index=False)
    frame.to_csv(output / "orders.csv", index=False)
    report = dict(
        cases=summaries,
        total=summarize(all_rows),
        input_hashes=inputs,
        native_hours=len(bars),
        new_models=0,
        new_trades=0,
        network_requests=0,
        usd=0,
        interpretation="Diagnostic scenarios only; no complete 2025 rule/fee history, instantaneous submission mark or order-book replay. Volume ratios are fractions, not percentages.",
        availability="Retrospective boundary plus5min strict-before assumption; not historical receipt evidence",
        output_hashes={p.name: digest(p) for p in output.iterdir()},
    )
    (artifact / "results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path(".evidence/ra-audit-001"))
    parser.add_argument(
        "--artifact", type=Path, default=Path("artifacts/v2/ra2-audit-001")
    )
    args = parser.parse_args()
    env = read(args.root / "configs/v2/ra_envelope.json")
    if shutil.disk_usage(args.root).free - 15_000_000 < env["minimum_free_disk_bytes"]:
        raise BufferError("15MB output reservation would breach free disk reserve")
    for path in [
        "configs/v2/ra_diagnostic_inputs.json",
        "configs/v2/ra_rule_scenarios.json",
    ]:
        if (
            subprocess.check_output(["git", "show", "HEAD:" + path], cwd=args.root)
            != (args.root / path).read_bytes()
        ):
            raise ValueError("commit diagnostic settings before measurement")
    with offline_runtime(ExecutionMode()), localcontext() as ctx:
        ctx.prec = 50
        result = run(args.root, args.output, args.artifact)
    print(
        json.dumps(
            dict(cases=len(result["cases"]), fills=result["total"]["fills"], usd=0)
        )
    )


if __name__ == "__main__":
    main()
