"""Publish all frozen memory follow-up contrasts and descriptive case summaries."""

import argparse
import json
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.provenance import file_digest, publish  # noqa: E402
from tools.v2.run_memory_resource import CONDITIONS, METHODS  # noqa: E402
from trading_agents.v2.synthetic import FAMILIES  # noqa: E402


def report(directory, audit_path, output, document):
    audit = json.loads(audit_path.read_text())
    rows = json.loads((directory / "summary.json").read_text())
    analysis = json.loads((directory / "analysis.json").read_text())
    if (
        audit["cases_fully_decoded"] != 384
        or not audit["all_sources_inputs_identities_and_metrics_reproduced"]
        or audit["study_manifest_sha256"] != file_digest(directory / "manifest.json")
    ):
        raise ValueError("complete audit required")
    if output.exists() or document.exists():
        raise ValueError("exclusive new report required")
    lines = [
        "# Competence-memory follow-up: faster implementation, continuation criteria fail",
        "",
        "All **384 cases and 7,680 method episodes** completed with exact original/fast-memory prediction, snapshot and evidence equivalence. An additional **1,536 untimed-for-acceptance reproductions** match the saved identities and metrics. The implementation reduces CPU by **17.14%** relative to original memory, but **does not pass the frozen continuation rule**: discounted-control CPU and remapped-context protection fail. No model or pilot is promoted; the original M5 decision remains unchanged.",
        "",
        "[Frozen protocol](M5_MEMORY_RESOURCE_PROTOCOL.md) · [development-only profile](M5_MEMORY_IMPLEMENTATION_VALIDATION.md) · [all original observations](../../artifacts/v2/m5-memory-resource-002/summary.json) · [all contrasts](../../artifacts/v2/m5-memory-resource-002/analysis.json) · [audit and publication hashes](../../artifacts/v2/m5-memory-resource-audit-002/audit.json)",
        "",
        "The candidate, fresh seeds and criteria were published in [Stage 18](https://github.com/HowardLiYH/PopAgent/commit/c1ac914f0f2661b79758a57f4ac23a540a64d370) before execution. No candidate, setting, comparison, seed or threshold was changed after outcomes became available. Eight synthetic families × 12 seeds × four context conditions; six fixed experts, 512 origins, evaluation at origins 128–511 and strictly mature four-hour feedback. Original and optimized memory have identical accuracy by construction; speed is the optimization endpoint.",
        "",
        "## Required resource comparisons",
        "",
        "Each case contributes its median of five complete episode CPU measurements, averaged within seed over all families and conditions. Paired seed-cluster bootstrap intervals use 2,000 draws. Candidate/control ratios below 1 favor the candidate. These are process CPU costs, not end-to-end market latency.",
        "",
        "| Control | Fast/control CPU | Pointwise 95% interval | Upper-bound criterion | Pass |",
        "|---|---:|---:|---|---|",
    ]
    for row in analysis["resources"]:
        if row["condition"] == "all":
            low, high = row["paired_95_percent_interval"]
            threshold = "<1" if row["baseline"] == "memory" else "≤2"
            lines.append(
                f"| {row['baseline']} | {row['ratio']:.4f}× | [{low:.4f}, {high:.4f}] | {threshold} | {row['passes']} |"
            )
    lines += [
        "",
        "## All 16 required accuracy/protection comparisons",
        "",
        "Relative MSE change = candidate/control − 1. Negative favors memory. Clean recurrence must have its upper bound below −1%; every stationary and perturbed-context comparison must have its upper bound below +1%. Recurrence averages the seven nonstationary families; stationary is a separate protected family. **15/16 pass.** Remapping context gives +1.041% recurrence MSE versus fixed-share, interval [+0.835%, +1.310%], failing protection.",
        "",
        "| Context | Control | Endpoint | Relative MSE | Pointwise 95% interval | Upper-bound criterion | Pass |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for row in analysis["accuracy"]:
        low, high = row["paired_95_percent_interval"]
        endpoint = "stationary" if row["stationary"] else "recurrence"
        lines.append(
            f"| {row['condition']} | {row['baseline']} | {endpoint} | {row['ratio'] - 1:+.3%} | [{low - 1:+.3%}, {high - 1:+.3%}] | <{row['upper_ratio_threshold'] - 1:+.1%} | {row['passes']} |"
        )
    lines += [
        "",
        "The irrelevant-context recurrence comparison is slightly worse than fixed-share but remains inside the prespecified +1% protection margin. A protection pass does not establish improvement. Clean context helps on this generator; context remapping exposes a limitation. No noisy condition was removed or relabeled after inspection.",
        "",
        "## Descriptive CPU phases and repeat variability",
        "",
        "Phase cells are means over all 1,920 recorded episodes for each method. Total CPU distributions are over complete episodes, so phase means sum to the total mean. These descriptive numbers do not replace the frozen median-per-case gate. Construction, warm-up, learning/prediction, feedback drain and serialization/hashing are retained. Shared synthetic generation/contracts, compression, disk I/O and analysis are outside the gate measurement. The complete run took 528.41 seconds, with zero network requests or external data/API spend.",
        "",
        "| Method | Construct ms | Warm-up ms | Evaluation ms | Drain ms | Export/hash ms | Mean total ms | Total p10 / p50 / p90 ms |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    diagnostics = []
    for method in METHODS:
        times = [t for row in rows for t in row["methods"][method]["timings"]]
        totals = [t["total_cpu_seconds"] for t in times]
        quantiles = statistics.quantiles(totals, n=10, method="inclusive")
        phases = {
            phase: statistics.mean(t["cpu_phases"][phase] for t in times)
            for phase in (
                "construct",
                "warmup",
                "evaluation",
                "drain",
                "export_hashing",
            )
        }
        values = " | ".join(f"{1000 * v:.3f}" for v in phases.values())
        lines.append(
            f"| {method} | {values} | {1000 * statistics.mean(totals):.3f} | {1000 * quantiles[0]:.3f} / {1000 * statistics.median(totals):.3f} / {1000 * quantiles[8]:.3f} |"
        )
        diagnostics.append(
            {
                "method": method,
                "mean_cpu_phases": phases,
                "mean_total_cpu": statistics.mean(totals),
            }
        )
    lines += [
        "",
        "## Every family and condition",
        "",
        "Cells show mean evaluation MSE / recurrence MSE over all 12 seeds, in units of 10⁻⁵. Fast and original memory share the same values; neither is omitted from the raw export. Family summaries are descriptive, not additional selected promotion tests.",
        "",
        "| Family | Context | Fixed-share | Discounted | Original memory = fast memory |",
        "|---|---|---:|---:|---:|",
    ]
    for family in FAMILIES:
        for condition in CONDITIONS:
            group = [
                r for r in rows if r["family"] == family and r["condition"] == condition
            ]
            cells = [family, condition]
            for method in ("fixed_share", "discounted", "fast_memory"):
                values = [
                    statistics.mean(
                        r["methods"][method]["metrics"][metric] for r in group
                    )
                    * 1e5
                    for metric in ("mse", "recurrence_mse")
                ]
                cells.append(f"{values[0]:.4f} / {values[1]:.4f}")
            lines.append("| " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Audit, publication and remaining limits",
        "",
        f"All **{len(audit['publication_files'])} files ({audit['publication_bytes']:,} bytes)** were decoded, JSON parsed where applicable and SHA-256 checked. Synthetic generation/context transforms reproduce exactly. The audit independently reconstructs every weighted prediction, availability mask, evaluation/recurrence MSE, CPU phase total and median; all 31 bootstrap contrasts and the conjunctive decision reproduce. It also reruns all four learners in all 384 cases to verify terminal memory/evidence hashes. These extra runs do not replace any original timing. Complete compact traces contain **{audit['stored_trace_rows']:,} saved rows**; fast memory references the original only after equality checks. Files contain synthetic numbers, CPU measurements and public code, with no account or credential input. Pattern scanning supplements this provenance check.",
        "",
        "This is a same-agent audit and deterministic reproduction, not independent human replication. Only 12 seed clusters underpin pointwise intervals; they do not guarantee simultaneous coverage or robustness to arbitrary market drift. The instrument-identity shortcut benefits shared immutable objects in this synthetic path; deserialized objects use value comparison, so production speed need not match. Process CPU on this host does not certify a capacity tier. Validation, learning and evidence bookkeeping remain combined within loop phases; the separate profiling action remains partial.",
        "",
        "The fixed candidate has failed the continuation rule. Keep its implementation and negative evidence for reproducibility; do not tune it repeatedly on these fresh-but-now-examined seeds. Real recurrence confirmation (L56), held-out generalization (P76), capacity certification and prospective efficacy remain open. An additional candidate needs a separately justified protocol and untouched sample, not a relabeling of this result.",
        "",
        "```sh",
        "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tools/v2/audit_memory_resource.py artifacts/v2/m5-memory-resource-002 /tmp/popagent-memory-audit-new",
        "```",
        "",
    ]
    document.write_text("\n".join(lines))
    publish(output, "cpu_diagnostics.json", diagnostics)
    publish(
        output,
        "manifest.json",
        {
            "study_manifest_sha256": file_digest(directory / "manifest.json"),
            "audit_sha256": file_digest(audit_path),
            "report_sha256": file_digest(document),
            "source_sha256": file_digest(Path(__file__)),
            "cpu_diagnostics_sha256": file_digest(output / "cpu_diagnostics.json"),
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("audit", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("document", type=Path)
    args = parser.parse_args()
    report(args.directory, args.audit, args.output, args.document)
