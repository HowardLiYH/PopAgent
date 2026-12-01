"""Run an audited test suite with Python network operations denied.

This guard covers these in-process Python tests, not arbitrary native programs.
Never use this command to start a collector or an exchange runner.
"""
from __future__ import annotations

import argparse
import contextlib
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import traceback
import unittest

ROOT = Path(__file__).resolve().parents[2]
SUITES = {
    "legacy": "tests",
    "free": "pilots/free",
    "robustness": "pilots/free/equal_robustness",
    "forward": "pilots/free/forward",
    "hyperliquid": "pilots/hyperliquid",
    "migration": "tests/migration",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=SUITES)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    log = args.output.with_suffix(".log")
    report = {
        "suite": args.suite,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "python": sys.version,
        "seed": 20261130,
        "network_attempts": [],
        "command": "python tools/audit/offline_tests.py " + args.suite,
    }
    # The parent commit alone does not identify uncommitted code under test.
    tested_paths = [path for directory in ("trading_agents", "data_pipeline", "pilots", "tests", "tools/audit")
                    for path in (ROOT / directory).rglob("*.py")]
    tested_paths += list((ROOT / "configs/v2/experiments").glob("*.json"))
    mapping = ROOT / "docs/v2/migration_map.json"
    if mapping.exists():
        tested_paths.append(mapping)
    report["tested_files_sha256"] = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                     for path in sorted(tested_paths)}

    def deny_network(event, _args):
        if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto",
                     "socket.gethostbyname", "socket.gethostbyaddr"}:
            report["network_attempts"].append(event)
            raise RuntimeError("Network disabled for M0 audit: " + event)

    sys.addaudithook(deny_network)
    sys.path.insert(0, str(ROOT))
    os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    os.environ["MPLCONFIGDIR"] = str(args.output.parent / "matplotlib-cache")
    random.seed(report["seed"])
    exit_code = 1
    with log.open("w") as stream, contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
        try:
            import numpy as np
            np.random.seed(report["seed"])
            if args.suite in {"legacy", "migration"}:
                import pytest

                class Counts:
                    def __init__(self):
                        self.passed = self.failed = self.skipped = self.errors = 0
                        self.failures = []

                    def pytest_runtest_logreport(self, report):
                        if report.when == "call":
                            self.passed += int(report.passed)
                            self.failed += int(report.failed)
                            self.skipped += int(report.skipped)
                        elif report.failed:
                            self.errors += 1
                        if report.failed:
                            self.failures.append(report.nodeid)

                    def pytest_collectreport(self, report):
                        if report.failed:
                            self.errors += 1
                            self.failures.append(report.nodeid)

                counts = Counts()
                targets = ([str(path) for path in sorted((ROOT / "tests").glob("test_*.py"))]
                           if args.suite == "legacy" else [str(ROOT / SUITES[args.suite])])
                exit_code = int(pytest.main(targets + ["-q", "--tb=short"], plugins=[counts]))
                report.update(vars(counts))
            else:
                suite = unittest.defaultTestLoader.discover(str(ROOT / SUITES[args.suite]), pattern="test_*.py")
                result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
                report.update(tests_run=result.testsRun, passed=result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped),
                              failed=len(result.failures), errors=len(result.errors), skipped=len(result.skipped),
                              failures=[str(test) for test, _ in result.failures + result.errors])
                exit_code = int(not result.wasSuccessful())
        except Exception:
            traceback.print_exc()
            report["runner_error"] = traceback.format_exc()
    report["exit_code"] = exit_code or int(bool(report["network_attempts"]))
    report["log_sha256"] = hashlib.sha256(log.read_bytes()).hexdigest()
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "tested_files_sha256"}, indent=2))
    return report["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
