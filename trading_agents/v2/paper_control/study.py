"""Fixed analysis, calendar eligibility and complete operational tracking."""

from decimal import Decimal, localcontext

import numpy as np
import pandas as pd

from ..cross_asset.models import qlike, normalized_qlike
from ..cross_asset.statistics import block_interval
from ..provenance import digest
from .archive import START, END, DAY, SYMBOLS
from .diagnostic import BASKET, MODELS, allocations, diagnostic


def eligible_origins(frame, panel):
    """Compute the common mask before outcomes are scored; keep every calendar day."""
    days = panel.daily(SYMBOLS)
    result = []
    for t in range(START, END, DAY):
        group = frame[frame.origin.eq(t)].set_index("symbol").reindex(SYMBOLS)
        r, times = panel.correlation(SYMBOLS, t)
        v = group[list(MODELS)].to_numpy(float)
        eligible = (
            len(group) == 3 and np.isfinite(v).all() and (v > 0).all() and r is not None
        )
        target_ok = t in days and bool(group.target_valid.fillna(False).all())
        if target_ok and not np.allclose(
            np.diag(days[t]), group.target, rtol=1e-11, atol=1e-14
        ):
            raise ValueError("synchronized realized covariance differs from XV target")
        result.append(
            dict(
                origin=t,
                operational_eligible=bool(eligible),
                diagnostic_eligible=bool(eligible and target_ok),
                correlation_days=times,
                correlation=None if r is None else r.tolist(),
                reason=None if eligible else "common_forecast_or_correlation_missing",
            )
        )
    return result


def analyze(frame, panel, eligibility):
    rows, tapes = [], {m: [] for m in MODELS}
    daily = panel.daily(SYMBOLS)
    for e in eligibility:
        t = e["origin"]
        g = frame[frame.origin.eq(t)].set_index("symbol").reindex(SYMBOLS)
        for m in MODELS:
            tape = dict(origin=t, symbols=SYMBOLS, weights=None, reason=e["reason"])
            if e["operational_eligible"]:
                a = allocations(g[m].to_numpy(float), np.asarray(e["correlation"]))
                tape.update(
                    a, reason="eligible", correlation_hash=digest(e["correlation"])
                )
                if e["diagnostic_eligible"]:
                    rows.append(
                        dict(
                            origin=t,
                            model=m,
                            **diagnostic(a["h"], float(BASKET @ daily[t] @ BASKET)),
                        )
                    )
            tapes[m].append(tape)
    frame_d = pd.DataFrame(rows)
    if frame_d.empty:
        return tapes, frame_d, dict(primary=None, reason="no common diagnostic dates")
    summary = {}
    for m, g in frame_d.groupby("model"):
        summary[m] = dict(
            dates=len(g),
            **{
                k: float(g[k].mean())
                for k in (
                    "regret",
                    "J",
                    "oracle_J",
                    "capped",
                    "oracle_capped",
                    "scale",
                    "risk_gap",
                    "realized_risk",
                    "over_target",
                    "absolute_qlike",
                )
            },
            normalized_qlike=float(g.normalized_qlike.dropna().mean()),
            positive_y_dates=int(g.y.gt(0).sum()),
        )
    mr = frame_d[frame_d.model.eq("MR-S")].set_index("origin")
    b4 = frame_d[frame_d.model.eq("B4")].set_index("origin")
    if not mr.index.equals(b4.index):
        raise ValueError("nonpaired diagnostic dates")
    delta = mr.regret - b4.regret
    primary = dict(
        difference=float(delta.mean()),
        dates=len(delta),
        intervals={
            str(b): block_interval(
                delta.index, delta, block=b, draws=2000, seed=20261202
            )
            for b in (7, 14, 28)
        },
        cap_both=float((mr.capped & b4.capped).mean()),
        cap_one=float((mr.capped ^ b4.capped).mean()),
        cap_neither=float((~mr.capped & ~b4.capped).mean()),
        identical_scales=int(mr.scale.eq(b4.scale).sum()),
        absolute_scale_difference_quantiles={
            str(q): float((mr.scale - b4.scale).abs().quantile(q))
            for q in (0, 0.25, 0.5, 0.75, 0.95, 1)
        },
    )
    common_dates = mr.index
    f = frame[frame.origin.isin(common_dates)]
    marginal = {}
    for m in (*MODELS, "B3"):
        mask = f.target_valid & f[m].gt(0) & np.isfinite(f[m]) & f.target.ge(0)
        g = f[mask]
        positive = g.target.gt(0)
        marginal[m] = dict(
            rows=len(g),
            dates=int(g.origin.nunique()),
            absolute_qlike=float(qlike(g[m], g.target).mean()),
            normalized_qlike=float(
                normalized_qlike(g.loc[positive, m], g.loc[positive, "target"]).mean()
            ),
            positive_rows=int(positive.sum()),
        )
    return tapes, frame_d, dict(primary=primary, diagnostic=summary, marginal=marginal)


def tracking(bundle, tape, marks):
    """At t+1h after the complete fill batch, use only then-known mark/account state.

    State equity is reconciled independently by ER; this reconstructs positions from
    fills, checks gross exposure against its ledger, and exposes residual inventory.
    """
    with localcontext() as ctx:
        ctx.prec = 40
        quantities = {s: Decimal(0) for s in SYMBOLS}
        fills = sorted(bundle["fills"], key=lambda x: x["effective_ms"])
        states = bundle["states"]
        fi, si, rows = 0, 0, []
        for day in tape:
            t = day["origin"] + 3600000
            while fi < len(fills) and fills[fi]["effective_ms"] <= t:
                f = fills[fi]
                quantities[f["symbol"]] += Decimal(f["quantity"])
                fi += 1
            while si + 1 < len(states) and states[si + 1]["known_ms"] <= t:
                si += 1
            state = states[si]
            if state["known_ms"] > t:
                raise ValueError("future tracking account")
            equity = Decimal(state["equity"])
            # Mark at t itself is not available until t+5min: use preceding boundary.
            weights = [
                float(
                    quantities[s]
                    * Decimal(marks.at(s, t - 3600000, t)["close"])
                    / equity
                )
                for s in SYMBOLS
            ]
            if not np.isclose(
                sum(abs(w) for w in weights), state["gross"], atol=1e-12, rtol=1e-12
            ):
                raise ValueError("independent tracking quantities/gross mismatch")
            target = day.get("weights")
            error = (
                None
                if target is None
                else float(np.abs(np.asarray(weights) - target).sum())
            )
            rows.append(
                dict(
                    origin=day["origin"],
                    observed_ms=t,
                    quantities={s: str(q) for s, q in quantities.items()},
                    actual_weights=weights,
                    target_weights=target,
                    tracking_l1=error,
                    gross=sum(abs(w) for w in weights),
                    net=sum(weights),
                    cash=state["cash"],
                    equity=state["equity"],
                    variance_before_cap=day.get("variance_before_cap"),
                    variance_after_cap=day.get("variance_after_cap"),
                    predicted_actual_variance=None
                    if day.get("covariance") is None
                    else float(
                        np.asarray(weights) @ np.asarray(day["covariance"]) @ weights
                    ),
                )
            )
        if {s: str(q) for s, q in quantities.items()} != {
            s: p["q"] for s, p in bundle["final_account_state"]["positions"].items()
        }:
            # Decimal textual exponents can differ; compare numeric values instead.
            if any(
                q != Decimal(bundle["final_account_state"]["positions"][s]["q"])
                for s, q in quantities.items()
            ):
                raise ValueError("final residual inventory mismatch")
        return rows
