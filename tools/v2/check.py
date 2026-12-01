"""Network-denied, deterministic V2 test entry point used locally and in CI."""

import os
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
random.seed(20261130)
from trading_agents.v2.guards import ExecutionMode, offline_runtime  # noqa: E402

if __name__ == "__main__":
    import pytest

    with offline_runtime(ExecutionMode()):
        raise SystemExit(pytest.main(["tests/v2", "-q", *sys.argv[1:]]))
