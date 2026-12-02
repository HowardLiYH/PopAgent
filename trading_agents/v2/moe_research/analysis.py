"""Frozen paired, date-equal exploratory scores and dependence-aware diagnostics."""

import numpy as np
import pandas as pd

from ..cross_asset.models import qlike, normalized_qlike
from ..cross_asset.statistics import block_interval

MODELS = ("B0", "B1", "B2", "B3", "B4", "B5", "MR-S")


def date_mean(frame, values):
    return (
        float(
            pd.Series(np.asarray(values), index=frame.origin.to_numpy())
            .groupby(level=0)
            .mean()
            .mean()
        )
        if len(frame)
        else None
    )


def contrast(frame, candidate, comparator, config):
    good = frame[
        frame.target_valid & np.isfinite(frame[[candidate, comparator]]).all(axis=1)
    ]
    info = dict(
        candidate=candidate,
        comparator=comparator,
        rows=len(good),
        dates=int(good.origin.nunique()),
        assets=int(good.symbol.nunique()),
        zero_targets=int(good.target.eq(0).sum()),
        difference=None,
        q_candidate=None,
        q_comparator=None,
        q_reduction_pct=None,
        intervals={},
    )
    if not len(good):
        return info
    diff = qlike(good[candidate], good.target) - qlike(good[comparator], good.target)
    info["difference"] = date_mean(good, diff)
    positive = good[good.target > 0]
    if len(positive):
        a = date_mean(
            positive,
            normalized_qlike(
                positive[candidate].to_numpy(), positive.target.to_numpy()
            ),
        )
        b = date_mean(
            positive,
            normalized_qlike(
                positive[comparator].to_numpy(), positive.target.to_numpy()
            ),
        )
        info.update(
            q_candidate=a,
            q_comparator=b,
            q_reduction_pct=100 * (b - a) / b if b > 0 else None,
        )
    info["intervals"] = {
        str(k): block_interval(
            good.origin,
            diff,
            block=k,
            draws=config["bootstrap_draws"],
            seed=config["bootstrap_seed"],
        )
        for k in config["bootstrap_blocks"]
    }
    return info


def model_table(frame):
    table = []
    for model in MODELS:
        available = frame[frame.target_valid & np.isfinite(frame[model])]
        positive = available[available.target > 0]
        table.append(
            dict(
                model=model,
                rows=len(available),
                dates=int(available.origin.nunique()),
                assets=int(available.symbol.nunique()),
                absolute_qlike=date_mean(
                    available, qlike(available[model], available.target)
                )
                if len(available)
                else None,
                normalized_qlike=date_mean(
                    positive,
                    normalized_qlike(
                        positive[model].to_numpy(), positive.target.to_numpy()
                    ),
                )
                if len(positive)
                else None,
                zero_targets=int(available.target.eq(0).sum()),
            )
        )
    return table


def routing(frame, config):
    result = {}
    good = frame[frame.common_mask]
    for seed in config["fit_seeds"]:
        weights = good[[f"gate{h}_{seed}" for h in range(3)]].to_numpy()
        heads = good[[f"head{h}_{seed}" for h in range(3)]].to_numpy()
        if not len(good):
            continue
        entropy = -(weights * np.log(np.maximum(weights, 1e-300))).sum(axis=1)
        groups = {}
        for field in ["asset_class", "age_bucket", "symbol"]:
            groups[field] = {}
            for value, g in good.groupby(field):
                groups[field][str(value)] = dict(
                    rows=len(g),
                    dates=int(g.origin.nunique()),
                    head_absolute_qlike=[
                        date_mean(g, qlike(g[f"head{h}_{seed}"], g.target))
                        for h in range(3)
                    ],
                    gate_mean=[float(g[f"gate{h}_{seed}"].mean()) for h in range(3)],
                )
        result[str(seed)] = dict(
            mean_weights=weights.mean(axis=0).tolist(),
            mean_entropy=float(entropy.mean()),
            max_mean_weight=float(weights.mean(axis=0).max()),
            correction_dispersion=float(
                np.std(np.log(heads / good.B2.to_numpy()[:, None]), axis=1).mean()
            ),
            conditional_skill=groups,
        )
    return result


def evaluate(cross, legacy, config, instruments):
    primary = cross[cross.common_mask]
    primary_result = contrast(primary, "MR-S", "B4", config)
    comparisons = {
        model: contrast(primary, "MR-S", model, config)
        for model in MODELS
        if model != "MR-S"
    }
    slices = {}
    protection = []
    for field in ["symbol", "asset_class", "age_bucket"]:
        slices[field] = {}
        # Retain even unavailable cells; do not omit a slice with no common data.
        for value in sorted(cross[field].unique()):
            result = contrast(primary[primary[field].eq(value)], "MR-S", "B4", config)
            slices[field][str(value)] = result
            if field != "age_bucket" or value == "60-120":
                protection.append((field + ":" + str(value), result))
    legacy_result = contrast(legacy[legacy.common_mask], "MR-S", "B4", config)
    protection.append(("legacy_crypto", legacy_result))
    safeguards = []
    for name, result in protection:
        interval = result["intervals"].get("14", {})
        supported = (
            result["dates"] >= config["protection_min_dates"]
            and interval.get("observed_blocks", 0) >= config["protection_min_blocks"]
            and interval.get("interval") is not None
        )
        harm = (
            supported
            and interval["interval"][0] > 0
            and result["q_reduction_pct"] is not None
            and result["q_reduction_pct"] < -config["protection_harm_pct"]
        )
        safeguards.append(
            dict(
                slice=name, supported=bool(supported), adverse=bool(harm), result=result
            )
        )
    ci = primary_result["intervals"].get("14", {}).get("interval")
    passes = (
        ci is not None
        and ci[1] < 0
        and primary_result["q_reduction_pct"] is not None
        and primary_result["q_reduction_pct"] >= config["primary_q_improvement_pct"]
        and comparisons["B2"]["difference"] is not None
        and comparisons["B2"]["difference"] < 0
        and comparisons["B5"]["difference"] is not None
        and comparisons["B5"]["difference"] < 0
    )
    if passes and all(r["supported"] and not r["adverse"] for r in safeguards):
        decision = "PROMISING_EXPLORATORY_CANDIDATE_NOT_PROMOTED"
    elif any(r["adverse"] for r in safeguards):
        decision = "DO_NOT_CONTINUE_EXACT_CANDIDATE_ADVERSE_PROTECTION"
    elif (
        ci is None
        or ci[0] <= 0 <= ci[1]
        or (passes and not all(r["supported"] for r in safeguards))
    ):
        decision = "INCONCLUSIVE_NO_PROMOTION_NO_SEARCH"
    else:
        decision = "CLOSE_EXACT_CANDIDATE_RETAIN_SIMPLER_CONTROLS"
    symbols = sorted(primary.symbol.unique())
    launches = {s: instruments[s].get("launch_ms") for s in symbols}
    return dict(
        primary=primary_result,
        comparisons=comparisons,
        decision=decision,
        primary_mask="target valid and all seven models/all fixed seeds finite; dates equal, assets averaged within date",
        common_table=model_table(primary),
        natural_table=model_table(cross),
        legacy=dict(
            common_table=model_table(legacy[legacy.common_mask]),
            natural_table=model_table(legacy),
            contrast=legacy_result,
            comparisons={
                m: contrast(legacy[legacy.common_mask], "MR-S", m, config)
                for m in MODELS
                if m != "MR-S"
            },
        ),
        seed_variability={
            str(seed): contrast(primary, f"MR-S_{seed}", f"B4_{seed}", config)
            for seed in config["fit_seeds"]
        },
        slices=slices,
        protections=safeguards,
        routing=routing(cross, config),
        support=dict(
            observed_dates=int(primary.origin.nunique()),
            assets=len(symbols),
            asset_rows=len(primary),
            verified_launch_ms=launches,
            distinct_verified_launches=len(
                {v for v in launches.values() if v is not None}
            ),
            note="Rows and assets are not independent replications; one venue and selected 2026 launch cohort.",
        ),
        new_hypothesis_tests="none confirmatory; pointwise exploratory intervals only; no seed/window selection",
    )
