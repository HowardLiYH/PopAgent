import os
from pathlib import Path
import signal
import subprocess
import sys

from trading_agents.v2.full_pipeline.runtime import Pipeline
from trading_agents.v2.full_pipeline.durable import AtomicStore
from trading_agents.v2.provenance import canonical


def test_killed_writer_preserves_committed_state_and_restart(tmp_path):
    store = AtomicStore(tmp_path / "state.json")
    p = Pipeline(["BTCUSDT"])
    p.apply(
        dict(namespace="test", id="first", kind="decision", known_ms=1, payload={}),
        store,
    )
    before = canonical(p.checkpoint())
    script = """import os,signal,sys
from trading_agents.v2.full_pipeline.runtime import Pipeline
from trading_agents.v2.full_pipeline.durable import AtomicStore
s=AtomicStore(sys.argv[1]);p=Pipeline.from_store(s)
try:p.apply(dict(namespace="test",id="next",kind="decision",known_ms=2,payload={}),s,interrupt=True)
except InterruptedError:os.kill(os.getpid(),signal.SIGKILL)
"""
    result = subprocess.run(
        [sys.executable, "-c", script, str(store.path)],
        cwd=Path(__file__).resolve().parents[2],
        env={**os.environ, "PYTHONPATH": "."},
        capture_output=True,
        timeout=20,
    )
    assert result.returncode == -signal.SIGKILL
    assert canonical(Pipeline.from_store(store).checkpoint()) == before
    assert len(list(tmp_path.glob("*.pending-*"))) == 1
