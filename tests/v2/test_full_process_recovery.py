import subprocess
import sys

import pytest

from trading_agents.v2.guards import ExecutionMode, offline_runtime


def test_offline_runtime_forbids_process_launch_even_for_recovery():
    # The separate black-box process-kill drill must run outside this protected runtime.
    with offline_runtime(ExecutionMode()):
        with pytest.raises(PermissionError, match="subprocess.Popen"):
            subprocess.run([sys.executable, "-c", "raise SystemExit(0)"], check=True)
