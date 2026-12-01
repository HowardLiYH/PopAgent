"""Predeclared common risk budgets and compact reversible research evidence."""

from copy import deepcopy
import math
import numpy as np
from .portfolio import PortfolioLimits
from .provenance import digest

MATCHED_LIMITS = PortfolioLimits(gross=0.375, net=0.375, per_asset=0.25)


def cap_predicted_risk(weights, cov, volatility=0.005):
    weights, cov = np.asarray(weights, dtype=float), np.asarray(cov, dtype=float)
    if (
        weights.shape != (3,)
        or cov.shape != (3, 3)
        or not np.isfinite(weights).all()
        or not np.isfinite(cov).all()
        or not np.isfinite(volatility)
        or volatility <= 0
        or not np.allclose(cov, cov.T, atol=1e-12, rtol=0)
        or np.linalg.eigvalsh(cov).min() < -1e-12
    ):
        raise ValueError("invalid risk-budget inputs")
    before = math.sqrt(max(0.0, float(weights @ cov @ weights)))
    gross, asset, net = (
        float(abs(weights).sum()),
        float(abs(weights).max()),
        float(abs(weights.sum())),
    )
    scenario_loss = max(
        0.0, float(np.max(-np.array([[-0.3, -0.4, -0.5], [0.3, 0.4, 0.5]]) @ weights))
    )
    scale = min(
        1.0,
        volatility / before if before else 1.0,
        MATCHED_LIMITS.gross / gross if gross else 1.0,
        MATCHED_LIMITS.net / net if net else 1.0,
        MATCHED_LIMITS.per_asset / asset if asset else 1.0,
        MATCHED_LIMITS.stress_loss / scenario_loss if scenario_loss else 1.0,
    )
    result = weights * scale
    return result, {
        "scale_down": scale,
        "predicted_sd_before": before,
        "predicted_sd_after": math.sqrt(max(0.0, float(result @ cov @ result))),
        "predicted_sd_cap": volatility,
        "gross_cap": MATCHED_LIMITS.gross,
        "per_asset_cap": MATCHED_LIMITS.per_asset,
        "actual_risk_equalized": False,
        "scenario_loss_after": scenario_loss * scale,
        "scenario_loss_cap": MATCHED_LIMITS.stress_loss,
    }


def pack_checkpoint(checkpoint):
    """Store the shared ledger once; retain and verify every original hash."""
    state = deepcopy(checkpoint)
    ledgers = [o["state"]["ledger"] for o in state["state"]["oms"]]
    ledger = ledgers[0]
    identity = digest(ledger)
    if len(ledgers) != 3 or any(digest(v) != identity for v in ledgers):
        raise ValueError("three identical shared ledgers required")
    for oms in state["state"]["oms"]:
        oms["state"]["ledger"] = {"shared_ledger_sha256": identity}
    return {
        "format": "shared-ledger-reference-v1",
        "shared_ledger": ledger,
        "joint_checkpoint": state,
        "original_checkpoint_sha256": digest(checkpoint),
    }


def unpack_checkpoint(packed):
    if packed["format"] != "shared-ledger-reference-v1":
        raise ValueError("unknown packed checkpoint format")
    identity = digest(packed["shared_ledger"])
    result = deepcopy(packed["joint_checkpoint"])
    for oms in result["state"]["oms"]:
        if oms["state"]["ledger"] != {"shared_ledger_sha256": identity}:
            raise ValueError("shared ledger reference mismatch")
        oms["state"]["ledger"] = deepcopy(packed["shared_ledger"])
    if digest(result) != packed["original_checkpoint_sha256"]:
        raise ValueError("packed checkpoint corruption")
    return result


def compact_result(result):
    """Lossless checkpoint; reference common expert forecasts and compact states."""
    compact = {
        k: v
        for k, v in result.items()
        if k not in ("forecasts", "equity", "outcomes", "checkpoint")
    }
    compact["checkpoint"] = pack_checkpoint(result["checkpoint"])
    compact["forecast_contracts_sha256"] = digest(result["forecasts"])
    compact["forecast_contract_count"] = len(result["forecasts"])
    compact["equity"] = [
        {
            "asof_ms": s.asof_ms,
            "snapshot_id": s.snapshot_id,
            "equity": str(s.equity),
            "collateral": str(s.collateral),
            "fees_paid": str(s.fees_paid),
            "funding_pnl": str(s.funding_pnl),
            "external_flows": str(s.external_flows),
            "positions": [
                {
                    "asset": p.instrument.instrument_id,
                    "quantity": str(p.quantity_base),
                    "notional": str(
                        p.margin_reserved * (1 if p.quantity_base >= 0 else -1)
                    ),
                }
                for p in s.positions
            ],
        }
        for s in result["equity"]
    ]
    compact["outcomes"] = [
        {
            "asset": r["asset"],
            "start_ms": r["outcome"].start_ms,
            "available_ms": r["outcome"].available_ms,
            "value": r["outcome"].value,
            "outcome_id": r["outcome"].outcome_id,
            "aggregate_prediction": r["aggregate_prediction"],
        }
        for r in result["outcomes"]
    ]
    return compact
