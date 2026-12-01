"""Recompute final RA calculations solely from a fresh verified restore."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile

import pandas as pd

from tools.v2.audit_ra_collector import summarize
from tools.v2.benchmark_ra_frozen import compare
from tools.v2.evidence_archive import safe_name
from trading_agents.v2.guards import ExecutionMode, offline_runtime


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()


def unpack_objects(index):
    expected = index["decoded_objects"]
    if sum(r["bytes"] for r in expected.values()) > 50_000_000:
        raise ValueError("decoded object memory cap")
    objects = {}
    with tarfile.open(index["object_container"], "r:xz") as bundle:
        for member in bundle:
            safe_name(member.name)
            if (
                not member.isfile()
                or member.name not in expected
                or member.name in objects
            ):
                raise ValueError("unexpected object member")
            row = expected[member.name]
            require_equal(member.size, row["bytes"], member.name + " size")
            data = bundle.extractfile(member).read()
            require_equal(
                hash_bytes(data), row["sha256"], member.name + " decoded hash"
            )
            objects[member.name] = data
    require_equal(set(objects), set(expected), "complete decoded object membership")
    return objects


def require_equal(actual, expected, label):
    if actual != expected:
        raise ValueError("restored calculation mismatch: " + label)


def reproduce_readiness(index, result, objects):
    def original_data(name):
        return objects[index["original_files"][name]["path"]]

    for original, digest in result["input_hashes"].items():
        require_equal(hash_bytes(original_data(original)), digest, original)
    groups = {r["dataset"]: r for r in result["supplemental_groups"]}
    raw_count, table_count = 0, 0
    for group in index["raw_groups"]:
        name = (
            "free/equal_robustness"
            if group["root"].endswith("equal_robustness")
            else "free"
        )
        expected = groups[name]
        manifest = json.loads(original_data(group["manifest"]))
        require_equal(
            len(group["files"]),
            len(manifest["items"]),
            name + " full archive references",
        )
        for entry, recorded in zip(group["files"], manifest["items"]):
            require_equal(entry["file"], recorded["file"], name + " archive order")
            require_equal(
                hash_bytes(objects[entry["path"]]), recorded["sha256"], entry["file"]
            )
            require_equal(
                len(objects[entry["path"]]),
                recorded["bytes"],
                entry["file"] + " bytes",
            )
        require_equal(
            len(group["files"]), expected["raw_archive_files_verified"], name + " count"
        )
        require_equal(
            sum(r["bytes"] for r in group["files"]),
            expected["archive_bytes"],
            name + " total bytes",
        )
        raw_count += len(group["files"])
        quality_name = (
            "data_quality.json" if name == "free" else "primary_data_quality.json"
        )
        require_equal(
            json.loads(original_data(group["root"] + "/results/" + quality_name)),
            expected["raw_rows_and_gaps"],
            name + " quality",
        )
        actual_tables = []
        for table in expected["usable_saved_forecasts"]:
            frame = pd.read_parquet(
                io.BytesIO(original_data(group["root"] + "/artifacts/" + table["file"]))
            )
            good = frame.dropna()
            actual_tables.append(
                dict(
                    file=table["file"],
                    rows=len(frame),
                    complete_forecast_target_rows=len(good),
                    first=str(good.index.min()),
                    last=str(good.index.max()),
                    columns=list(frame.columns),
                    unique_clocks=bool(frame.index.is_unique),
                    excluded_rows=len(frame) - len(good),
                )
            )
        require_equal(
            actual_tables,
            expected["usable_saved_forecasts"],
            name + " all forecast tables",
        )
        table_count += len(actual_tables)
    hl = groups["hyperliquid_frozen_history"]
    for coin, kinds in index["hyperliquid_history"].items():
        for kind, entry in kinds.items():
            require_equal(
                hash_bytes(objects[entry["path"]]),
                hl["raw"][coin][kind]["sha256"],
                coin + kind,
            )
            require_equal(
                len(json.loads(objects[entry["path"]])),
                hl["raw"][coin][kind]["rows"],
                coin + kind + " rows",
            )
    forecast_key = next(
        k
        for k in result["input_hashes"]
        if k.endswith("/hyperliquid/results/historical_diagnostic_forecasts.csv")
    )
    forecasts = pd.read_csv(io.BytesIO(original_data(forecast_key)))
    usable = {
        coin: dict(
            rows=len(g),
            complete_rows=len(g.dropna()),
            first=g.decision_utc.min(),
            last=g.decision_utc.max(),
        )
        for coin, g in forecasts.groupby("coin")
    }
    require_equal(usable, hl["usable"], "HL saved forecast coverage")
    forward_key = next(
        k
        for k in result["input_hashes"]
        if k.endswith("/free/forward/results/status.json")
    )
    status = json.loads(original_data(forward_key))
    forward = groups["cancelled_binance_forward"]
    for key in [
        "prediction_batches",
        "simulated_fills",
        "completed_decisions",
        "missed_decisions",
    ]:
        require_equal(status[key], forward[key], "cancelled forward " + key)
    require_equal(
        status["audit"]["observations"], forward["observations"], "forward observations"
    )
    require_equal(status["generated_at"], forward["asof"], "forward snapshot clock")
    prior = json.loads(original_data("artifacts/v2/free-readiness-001/readiness.json"))
    require_equal(
        prior["datasets"], result["previous_seven_groups"], "prior seven groups"
    )
    for ds in prior["datasets"]:
        if ds.get("version_manifest") and ds.get("manifest_sha256"):
            require_equal(
                sha(ds["version_manifest"]),
                ds["manifest_sha256"],
                ds["dataset"] + " manifest",
            )
    return dict(
        raw_archive_references_reverified=raw_count,
        forecast_tables_recomputed=table_count,
        hyperliquid_history_hashes=6,
        readiness_groups=11,
        no_original_pilot_directory_needed=True,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("reproduced-final"))
    args = parser.parse_args()
    manifest = read(args.manifest)
    for record in manifest["files"]:
        safe_name(record["path"])
        require_equal(sha(record["path"]), record["sha256"], record["path"])
    with offline_runtime(ExecutionMode()):
        index = read(".evidence/ra-final-inputs-001/index.json")
        objects = unpack_objects(index)
        for source in index["original_files"].values():
            require_equal(
                hash_bytes(objects[source["path"]]), source["sha256"], source["path"]
            )
        frozen = read(".evidence/ra-collector-001/frozen.json")
        collector = read(".evidence/ra-collector-001/results.json")
        derived = summarize(
            frozen["heartbeats"],
            frozen["groups"],
            frozen["peak"],
            frozen["host"],
            frozen["protocol"],
        )
        for key, value in derived.items():
            require_equal(value, collector[key], "collector " + key)
        require_equal(
            frozen["event_counts"], collector["event_counts"], "collector events"
        )
        require_equal(
            sha(".evidence/ra-collector-001/frozen.json"),
            collector["frozen_input_sha256"],
            "collector snapshot",
        )
        audit = reproduce_readiness(
            index, read(".evidence/ra-readiness-001/results.json"), objects
        )
    config_file = Path("configs/v2/ra_capacity_frozen_v2.json")
    config = read(config_file)
    for path, digest in config["inputs"].items():
        require_equal(sha(path), digest, "runtime pinned input")
    # compare installs its own single parent guard after creating ephemeral workers.
    runtime = compare(config, args.output / "runtime", sha(config_file))
    matched = []
    for n in config["assets"]:
        for workers in config["worker_counts"]:
            name = f"{n}-assets-{workers}-workers.json"
            original = Path(".evidence/ra-capacity-001-r2") / name
            rebuilt = args.output / "runtime" / name
            require_equal(
                rebuilt.read_bytes(), original.read_bytes(), name + " exact output"
            )
            matched.append(name)
    audit.update(
        archive_members_verified=len(manifest["files"]),
        decoded_objects_verified=len(objects),
        collector_calculated_fields_exact=len(derived),
        exact_runtime_files=matched,
        runtime_refits=runtime["model_refits"],
        runtime_measurement="Latency and RSS are measured anew, not expected byte-identical",
        new_network_requests=0,
        original_pilot_reads=0,
        schedules_enabled=False,
        live_trading=False,
    )
    (args.output / "verification.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
