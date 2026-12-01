"""Forward-only generated-research artifact budgets; sizes are decimal bytes."""

import argparse
import json
from pathlib import Path
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args])


def inventory(ref):
    rows = {}
    for entry in git("ls-tree", "-rlz", ref, "--", "artifacts/").split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, kind, sha, size = meta.decode().split()
        if kind != "blob" or mode != "100644":
            raise ValueError("research artifacts must be ordinary files")
        rows[name.decode()] = {"git_blob": sha, "bytes": int(size)}
    return rows


def run_id(path):
    parts = Path(path).parts
    if len(parts) < 4 or parts[:2] != ("artifacts", "v2"):
        raise ValueError(
            f"new generated evidence requires artifacts/v2/<run_id>/: {path}"
        )
    return "/".join(parts[:3])


def evaluate(current, grandfather, changed, policy):
    """Count the complete new run, preventing small incremental commits bypassing it."""
    affected, errors, totals = set(), [], {}
    for path in changed:
        if path in current and current[path] != grandfather.get(path):
            affected.add(run_id(path))
    exceptions = policy.get("approved_exceptions", {})
    for path, item in current.items():
        if item == grandfather.get(path):
            continue
        run = run_id(path)
        if run not in affected:
            continue
        exception = exceptions.get(path, {})
        approved = (
            exception.get("git_blob") == item["git_blob"]
            and exception.get("bytes") == item["bytes"]
            and bool(exception.get("user_approval_reference"))
        )
        if item["bytes"] > policy["per_file_bytes"] and not approved:
            errors.append(f"{path}: {item['bytes']} > {policy['per_file_bytes']} bytes")
        totals[run] = totals.get(run, 0) + item["bytes"]
    for run, size in totals.items():
        exception = policy.get("approved_run_exceptions", {}).get(run, {})
        # Whole-run exceptions pin the complete path/blob inventory, not a wildcard.
        actual = {p: v for p, v in current.items() if p.startswith(run + "/")}
        approved = (
            exception.get("files") == actual
            and bool(exception.get("user_approval_reference"))
            and size <= exception.get("max_bytes", 0)
        )
        if size > policy["per_run_bytes"] and not approved:
            errors.append(f"{run}: {size} > {policy['per_run_bytes']} bytes")
    return {"passed": not errors, "errors": errors, "affected_run_bytes": totals}


def check(base, head, policy):
    merge_base = git("merge-base", base, head).decode().strip()
    changed = (
        git(
            "diff",
            "--name-only",
            "--no-renames",
            "--diff-filter=AM",
            "-z",
            merge_base,
            head,
            "--",
            "artifacts/",
        )
        .decode()
        .split("\0")
    )
    result = evaluate(
        inventory(head),
        inventory(policy["grandfather_commit"]),
        [p for p in changed if p],
        policy,
    )
    return {"base": merge_base, "head": head, "units": "decimal bytes", **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", default="HEAD")
    parser.add_argument(
        "--policy", type=Path, default=Path("configs/v2/artifact_policy.json")
    )
    args = parser.parse_args()
    result = check(args.base, args.head, json.loads(args.policy.read_text()))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
