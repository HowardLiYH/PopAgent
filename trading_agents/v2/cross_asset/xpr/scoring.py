"""Complete matched risk tables; no performance-driven selection or promotion."""

import itertools

import numpy as np
import pandas as pd

from ..models import normalized_qlike, qlike
from ..statistics import block_interval


def score_group(frame):
    out = {
        "rows": len(frame),
        "dates": int(frame.origin.nunique()),
        "instruments": sorted(frame.symbol.unique().tolist()),
        "policies": {},
        "pairs": [],
    }
    for policy in ("R0", "R1", "R2"):
        g = frame[
            np.isfinite(frame[policy]) & np.isfinite(frame.target) & (frame.target >= 0)
        ]

        def mean(values):
            return float(
                pd.Series(np.asarray(values), index=g.origin)
                .groupby(level=0)
                .mean()
                .mean()
            )

        positive = g[g.target > 0]
        out["policies"][policy] = {
            "available_predictions": int(np.isfinite(frame[policy]).sum()),
            "scored_rows": len(g),
            "dates": int(g.origin.nunique()),
            "raw_qlike": mean(qlike(g[policy], g.target)) if len(g) else None,
            "normalized_qlike": float(
                pd.Series(
                    normalized_qlike(positive[policy], positive.target),
                    index=positive.origin,
                )
                .groupby(level=0)
                .mean()
                .mean()
            )
            if len(positive)
            else None,
            "calibration_realized_over_predicted": mean(g.target / g[policy])
            if len(g)
            else None,
            "annual_predicted_risk": float(np.sqrt(365 * mean(g[policy])))
            if len(g)
            else None,
            "annual_realized_proxy_risk": float(np.sqrt(365 * mean(g.target)))
            if len(g)
            else None,
            "variance_exceedance": {
                str(k): mean(g.target > k * g[policy]) if len(g) else None
                for k in (1, 2, 4)
            },
        }
    for control, candidate in itertools.combinations(("R0", "R1", "R2"), 2):
        for mask in ("pair", "triple_common"):
            eligible = np.isfinite(frame[[candidate, control, "target"]]).all(
                axis=1
            ) & (frame.target >= 0)
            if mask == "triple_common":
                eligible &= np.isfinite(frame[["R0", "R1", "R2"]]).all(axis=1)
            g = frame[eligible]
            difference = qlike(g[candidate], g.target) - qlike(g[control], g.target)
            positive = g[g.target > 0]
            norm = {}
            for p in (candidate, control):
                norm[p] = (
                    float(
                        pd.Series(
                            normalized_qlike(positive[p], positive.target),
                            index=positive.origin,
                        )
                        .groupby(level=0)
                        .mean()
                        .mean()
                    )
                    if len(positive)
                    else None
                )
            out["pairs"].append(
                {
                    "candidate": candidate,
                    "control": control,
                    "mask": mask,
                    "rows": len(g),
                    "dates": int(g.origin.nunique()),
                    "positive_rows": len(positive),
                    "absolute_qlike_difference": float(
                        pd.Series(np.asarray(difference), index=g.origin)
                        .groupby(level=0)
                        .mean()
                        .mean()
                    )
                    if len(g)
                    else None,
                    "normalized_qlike": norm,
                    "intervals": {
                        str(b): block_interval(g.origin, difference, block=b)
                        for b in (7, 14, 28)
                    },
                }
            )
    return out
