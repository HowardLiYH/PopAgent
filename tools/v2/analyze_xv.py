"""All frozen XV cells, matched losses and date-block intervals; no tuning."""

import argparse
import datetime as dt
from itertools import combinations
import json
from pathlib import Path
import resource
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from trading_agents.v2.cross_asset.models import normalized_qlike, qlike  # noqa: E402
from trading_agents.v2.cross_asset.runner import MODELS, offline  # noqa: E402
from trading_agents.v2.cross_asset.statistics import compare, loss_table  # noqa: E402
from trading_agents.v2.provenance import file_digest  # noqa: E402


def write(path, value):
    # Compact but complete tables, not selective trial removal.
    data = (
        json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
    )
    if len(data.encode()) > 1_000_000:
        raise ValueError("single public file budget exceeded")
    path.write_text(data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=".evidence/xv-model-001")
    parser.add_argument("--artifact", default="artifacts/v2/xv-model-001")
    parser.add_argument(
        "--reproduce",
        action="store_true",
        help="Verify immutable restored inputs and start a fresh analysis-only time budget",
    )
    args = parser.parse_args()
    root, artifact = Path(args.input), Path(args.artifact)
    if args.reproduce and artifact.exists():
        raise ValueError("reproduction needs a new output directory")
    artifact.mkdir(parents=True, exist_ok=True)
    offline()
    begin, cpu = time.monotonic(), time.process_time()
    run_start = dt.datetime.fromisoformat(
        json.loads((root / "run_inputs.json").read_text())["start_utc"]
    )
    phase_deadline = run_start + dt.timedelta(minutes=45)
    if args.reproduce:
        manifest = json.loads((root / "complete_manifest.json").read_text())
        for name, record in manifest.items():
            relative = Path(name)
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("unsafe restored member path")
            path = root / relative
            if (
                path.stat().st_size != record["bytes"]
                or file_digest(path) != record["sha256"]
            ):
                raise ValueError("restored input hash/size mismatch")
        # Re-analysis never refits or opens new data. A historical run timestamp
        # must not make future verification of its frozen forecasts impossible.
        phase_deadline = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=45)
    frames = {
        p.stem: pd.read_parquet(p)
        for p in sorted(root.glob("*.parquet"))
        if p.stem in ("legacy", "cross") or p.stem.startswith("emulated_")
    }
    if len(frames) != 14:
        raise ValueError("incomplete frozen suite")
    pairs = [(b, a) for a, b in combinations(MODELS, 2)]
    for name, frame in frames.items():
        for model in MODELS:
            mask = frame.target_valid & np.isfinite(frame[model])
            frame[model + "_L"] = np.nan
            frame[model + "_Q"] = np.nan
            frame.loc[mask, model + "_L"] = qlike(
                frame.loc[mask, model], frame.loc[mask, "target"]
            )
            frame.loc[mask, model + "_Q"] = normalized_qlike(
                frame.loc[mask, model].to_numpy(), frame.loc[mask, "target"].to_numpy()
            )
        for a, b in pairs:
            frame["pair_" + a + "_" + b] = frame.target_valid & np.isfinite(
                frame[[a, b]]
            ).all(axis=1)
        frame["primary_triple"] = (
            frame.age_bucket.eq("60-120")
            & frame.target_valid
            & np.isfinite(frame[["V1", "V3", "V4"]]).all(axis=1)
        )
        frame.to_parquet(root / ("losses_" + name + ".parquet"), index=False)
    cross = frames["cross"]
    cells = {
        "legacy_all": frames["legacy"],
        "cross_all": cross,
        "cross_core": cross[cross.cohort.eq("core")],
        "cross_extension": cross[cross.cohort.eq("extension")],
        "cross_genuine": cross[cross.age_bucket.ne("UNKNOWN")],
    }
    for age in ("0-60", "60-120", "120-240", "240+", "UNKNOWN"):
        cells["cross_age_" + age] = cross[cross.age_bucket.eq(age)]
        for cohort in ("core", "extension"):
            cells[f"cross_{cohort}_age_{age}"] = cross[
                cross.cohort.eq(cohort) & cross.age_bucket.eq(age)
            ]
    for cls in sorted(cross.asset_class.unique()):
        cells["cross_class_" + cls] = cross[cross.asset_class.eq(cls)]
    for cap in (60, 120, 240, 480):
        cells["emulated_" + str(cap)] = pd.concat(
            [f for n, f in frames.items() if n.startswith(f"emulated_{cap}_")],
            ignore_index=True,
        )
    tables = []
    for name, frame in cells.items():
        if dt.datetime.now(dt.timezone.utc) > phase_deadline:
            raise TimeoutError("analysis phase deadline")
        comparisons = [compare(frame, a, b) for a, b in pairs]
        write(
            artifact / (name + ".json"),
            {
                "cell": name,
                "origin_rows": len(frame),
                "losses": loss_table(frame),
                "comparisons": comparisons,
                "venues": sorted(frame.venue.unique()),
            },
        )
        tables.append({"cell": name, "file": name + ".json", "rows": len(frame)})
        print(name, len(frame), flush=True)
    write(
        artifact / "per_symbol.json",
        {
            name: {
                symbol: {
                    "losses": loss_table(g),
                    "comparisons": [
                        compare(g, a, b, bootstrap=False) for a, b in pairs
                    ],
                }
                for symbol, g in frame.groupby("symbol")
            }
            for name, frame in frames.items()
        },
    )
    instruments = json.loads(
        Path("artifacts/v2/xv-data-001/instruments.json").read_text()
    )
    primary = cross[cross.age_bucket.eq("60-120")]
    a = compare(primary, "V4", "V1", triple=True)
    b = compare(primary, "V4", "V3", triple=True)
    supported = primary[primary.primary_triple]
    symbols = sorted(supported.symbol.unique())
    launches = sorted(
        {
            dt.datetime.fromtimestamp(
                instruments[s]["launch_ms"] / 1000, dt.timezone.utc
            )
            .date()
            .isoformat()
            for s in symbols
        }
    )
    ci = a["intervals"].get("14", {}).get("interval")
    inc = b["intervals"].get("14", {}).get("interval")
    useful = len(symbols) >= 3 and len(launches) >= 2 and ci is not None
    favorable = (
        a["q_reduction_pct"] is not None
        and a["q_reduction_pct"] > 3
        and ci is not None
        and ci[1] < 0
    )
    decision = (
        "PROMISING_EXPLORATORY_LEAD"
        if useful and favorable
        else "PROMISING_INCONCLUSIVE"
        if a["q_reduction_pct"] is not None and a["q_reduction_pct"] > 3
        else "CLOSE_OR_DEFER_THIS_CANDIDATE"
    )
    result = {
        "V4_minus_V1": a,
        "V4_minus_V3": b,
        "symbols": symbols,
        "listing_dates": launches,
        "useful_coverage": useful,
        "decision": decision,
        "specialization_increment_supported": inc is not None and inc[1] < 0,
        "interpretation": "pointwise exploratory; no independent confirmation or financial efficacy",
    }
    write(artifact / "primary.json", result)
    fits = [json.loads(line) for line in (root / "fits.jsonl").read_text().splitlines()]
    fit_rows = []
    for study in sorted({f["study"] for f in fits}):
        for model in MODELS[2:]:
            group = [f for f in fits if f["study"] == study and f["model"] == model]
            if not group:
                fit_rows.append({"study": study, "model": model, "fits": 0})
                continue
            counts = [
                f["asset_counts"].get(f["target"], 0) for f in group if f["target"]
            ]
            fit_rows.append(
                {
                    "study": study,
                    "model": model,
                    "fits": len(group),
                    "min_train_rows": min(f["rows"] for f in group),
                    "max_train_rows": max(f["rows"] for f in group),
                    "min_target_rows": min(counts) if counts else None,
                    "max_target_rows": max(counts) if counts else None,
                    "min_parameters": min(len(f["coefficients"]) for f in group),
                    "max_parameters": max(len(f["coefficients"]) for f in group),
                    "smear_clips": sum(f["residual_clips"] for f in group),
                }
            )
    write(artifact / "fit_budgets.json", fit_rows)
    write(
        artifact / "tables.json",
        {
            "tables": tables,
            "pairs_per_cell": len(pairs),
            "analysis_seconds": time.monotonic() - begin,
            "analysis_cpu_seconds": time.process_time() - cpu,
            "peak_rss_platform_units": resource.getrusage(
                resource.RUSAGE_SELF
            ).ru_maxrss,
            "analysis_source_sha256": file_digest(Path(__file__)),
            "known_venue": "Binance only; no cross-venue inference",
            "mask_archive": "losses_*.parquet contains every paired boolean mask and row loss",
        },
    )
    if sum(p.stat().st_size for p in artifact.rglob("*") if p.is_file()) > 5_000_000:
        raise ValueError("public run budget exceeded; retain local complete output")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
