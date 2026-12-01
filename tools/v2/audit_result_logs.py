"""Fully parse exported numerical/simulated logs before public publication."""

import argparse
import csv
import gzip
import io
import json
import math
from datetime import datetime
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2 import contracts as c  # noqa: E402
from trading_agents.v2.execution import SimulatedOMS  # noqa: E402
from trading_agents.v2.joint import JointPaperEngine  # noqa: E402
from trading_agents.v2.provenance import file_digest, publish  # noqa: E402
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402


def audit_joint(value):
    engine = JointPaperEngine.restore(value["checkpoint"])
    assert engine.ledger.currency == "USDT" and engine.ledger.initial == 10000
    assert {i.instrument_id for i in engine.metadata} == {
        "BTCUSDT",
        "ETHUSDT",
        "SOLUSDT",
    }
    for key, cls in (
        ("forecasts", c.Forecast),
        ("equity", c.AccountState),
        ("fills", c.Fill),
    ):
        for row in value[key]:
            cls.model_validate_json(json.dumps(row))
    for row in value["outcomes"]:
        c.Outcome.model_validate_json(json.dumps(row["outcome"]))
        assert math.isfinite(row["aggregate_prediction"])
    assert value["scored_expert_forecasts"] == 4 * len(value["outcomes"])
    assert (
        len(value["forecasts"]) - value["scored_expert_forecasts"]
        == 4 * value["pending_outcomes"]
    )
    for batch in value["batches"]:
        for key, cls in (
            ("targets", c.PortfolioTarget),
            ("risk", c.RiskDecision),
            ("intents", c.OrderIntent),
        ):
            for row in batch[key]:
                cls.model_validate_json(json.dumps(row))
        assert len(batch["targets"]) == len(batch["risk"]) == 3
        for row in batch["target_summary"]:
            assert row["direction"] in ("long", "short", "flat")
            assert (
                row["margin_mode"] == "cross" and row["exchange_leverage_setting"] == 1
            )
            for key in (
                "signed_quantity",
                "signed_notional",
                "allocation",
                "expected_funding_cost_usdt",
                "expected_execution_cost_usdt",
            ):
                assert math.isfinite(float(row[key]))
    for row in value["aggregate"]:
        assert math.isfinite(row["mean"])
        assert all(math.isfinite(w) and 0 <= w <= 1 for w in row["weights"])
        assert (
            abs(
                sum(row["weights"])
                - (1 if row["prediction_used_for_allocation"] else 0)
            )
            < 1e-12
        )
    return {
        "type": "simulated_public_joint_replay",
        "schema_and_checkpoint_validated": True,
        "records": {
            key: len(value[key])
            for key in ("forecasts", "equity", "fills", "batches", "outcomes")
        },
    }


def audit(directories):
    records = []
    for directory in directories:
        directory = directory.resolve()
        manifest = json.loads((directory / "manifest.json").read_text())
        for name, expected in manifest["files"].items():
            if file_digest(directory / name) != expected:
                raise ValueError("manifest hash mismatch: " + name)
        for path in sorted(directory.glob("*.gz")):
            raw = gzip.decompress(path.read_bytes()).decode("utf-8")
            if path.name.endswith(".csv.gz"):
                rows = list(csv.DictReader(io.StringIO(raw)))
                for row in rows:
                    assert datetime.fromisoformat(row["origin"]).tzinfo is not None
                    for key, value in row.items():
                        if key != "origin":
                            assert math.isfinite(float(value)), (key, value)
                    gates = {k.split("_weight_")[0] for k in row if "_weight_" in k}
                    for gate in gates:
                        weights = [
                            float(v)
                            for k, v in row.items()
                            if k.startswith(gate + "_weight_")
                        ]
                        assert all(0 <= v <= 1 for v in weights)
                        assert abs(sum(weights) - 1) < 1e-12
                details = {
                    "type": "numerical_forecasts_weights",
                    "rows": len(rows),
                    "columns": list(rows[0]),
                    "all_cells_validated": True,
                }
            else:
                value = json.loads(raw)
                if "oms" in value["checkpoint"]["state"]:
                    details = audit_joint(value)
                    records.append(
                        {
                            "path": str(path.relative_to(ROOT)),
                            "bytes": path.stat().st_size,
                            "sha256": file_digest(path),
                            **details,
                        }
                    )
                    continue
                types = {
                    "decisions": c.PortfolioTarget,
                    "equity": c.AccountState,
                    "expert_evidence": c.ExpertEvidence,
                    "expert_forecasts": c.Forecast,
                    "fills": c.Fill,
                    "forecasts": c.Forecast,
                    "orders": c.OrderIntent,
                    "outcomes": c.Outcome,
                    "risk": c.RiskDecision,
                }
                for key, cls in types.items():
                    for row in value[key]:
                        cls.model_validate_json(json.dumps(row))
                oms = SimulatedOMS.restore(value["checkpoint"])
                assert oms.ledger.currency == "USDT" and oms.ledger.initial == 10000
                assert all(i.instrument_id == "BTCUSDT" for i in oms.metadata)
                details = {
                    "type": "simulated_public_btc_replay",
                    "records": {k: len(value[k]) for k in types},
                    "schema_and_checkpoint_validated": True,
                }
            records.append(
                {
                    "path": str(path.relative_to(ROOT)),
                    "bytes": path.stat().st_size,
                    "sha256": file_digest(path),
                    **details,
                }
            )
    return {
        "files": records,
        "total_bytes": sum(r["bytes"] for r in records),
        "scope": "Public historical forecasts and simulated-account logs only; no real account or credentials",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        result = audit(args.directories)
        publish(args.output.parent, args.output.name, result)
        print(
            json.dumps({"files": len(result["files"]), "bytes": result["total_bytes"]})
        )
