"""M0 isolation and provenance checks; these do not certify a V2 runtime."""
import builtins
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import subprocess
import sys

import pandas as pd
import pytest

from trading_agents import cli
from trading_agents.backtesting.engine import BacktestEngine
from trading_agents.legacy_guard import LegacyExperimentError, require_legacy_opt_in

ROOT = Path(__file__).resolve().parents[2]


def test_cli_help_and_denied_command_need_only_standard_library():
    # -S excludes third-party packages; the child also denies Python networking.
    code = """
import sys
def deny(event, args):
    if event in {'socket.connect', 'socket.getaddrinfo', 'socket.sendto'}:
        raise RuntimeError('Network disabled in CLI boundary check')
sys.addaudithook(deny)
from trading_agents.cli import main
main()
"""
    for args, expected in [(["--help"], 0), (["backtest"], 2)]:
        result = subprocess.run([sys.executable, "-S", "-c", code, *args], cwd=ROOT, capture_output=True, text=True)
        assert result.returncode == expected, result.stderr
        assert "ModuleNotFoundError" not in result.stderr


@pytest.mark.parametrize("command", ["backtest", "selector", "population"])
def test_default_cli_rejects_before_workflow_or_handler(monkeypatch, capsys, command):
    seen = []
    original = builtins.__import__

    def checked_import(name, *args, **kwargs):
        if name == "workflow" or name.endswith(".workflow"):
            seen.append(name)
            raise AssertionError("Legacy workflow must not load on denied command")
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", checked_import)
    monkeypatch.setattr(cli, "_run_" + command + "_mode", lambda args: pytest.fail("handler reached"))
    monkeypatch.setattr("sys.argv", ["popagent", command])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 2
    assert "synthetic/proxy" in capsys.readouterr().err
    assert not seen


@pytest.mark.parametrize("command", ["backtest", "selector", "population"])
def test_explicit_cli_reproduction_labels_and_routes_only_selected_handler(monkeypatch, capsys, command):
    seen = []
    monkeypatch.setattr(cli, "_run_" + command + "_mode", lambda args: seen.append(args.legacy_synthetic))
    monkeypatch.setattr("sys.argv", ["popagent", command, "--legacy-synthetic"])
    cli.main()
    assert seen == [True]
    assert "not validated financial performance" in capsys.readouterr().out


@pytest.mark.parametrize("command", ["backtest", "selector", "population"])
def test_internal_cli_helpers_also_require_explicit_opt_in(command):
    with pytest.raises(LegacyExperimentError):
        getattr(cli, "_run_" + command + "_mode")(SimpleNamespace())


@pytest.mark.parametrize("method", ["run_backtest", "run_population_backtest", "run_multi_asset_backtest"])
def test_library_defaults_reject_before_touching_inputs(method):
    with pytest.raises(LegacyExperimentError):
        getattr(BacktestEngine(), method)(None, None)


@pytest.mark.parametrize("value", [None, False, "true", 1])
def test_truthy_values_are_not_explicit_boolean_opt_in(value):
    with pytest.raises(LegacyExperimentError):
        require_legacy_opt_in(value)


def test_explicit_local_cash_reproduction_is_labelled():
    frame = pd.DataFrame({"open": [100.], "high": [100.], "low": [100.], "close": [100.]},
                         index=pd.date_range("2026-01-01", periods=1, tz="UTC"))
    engine = BacktestEngine(allow_legacy_synthetic=True)
    result = engine.run_backtest(frame, {role: object() for role in ("analyst", "researcher", "trader", "risk")})
    assert result["total_trades"] == 0
    assert result["evidence_kind"] == "legacy_synthetic_proxy"
    assert result["financial_performance_validated"] is False


def test_frozen_pilot_sources_configs_and_reports_are_unchanged():
    from tools.audit.checkpoint_exports import verify_forward_exports
    baseline = json.loads((ROOT / "artifacts/v2/m0-audit-20261130/baseline/source_snapshot.json").read_text())
    for item in baseline["files"]:
        # Runtime exports grow under the frozen protocol. Verify their old prefix,
        # full hash chain and derived status below; source and static reports stay exact.
        if item["path"].startswith("pilots/free/forward/results/daily/") or item["path"] in {
            "pilots/free/forward/results/status.json",
            "pilots/free/forward/results/predictions.csv",
            "pilots/free/forward/results/simulated_trades.csv",
        }:
            continue
        if item["path"].startswith(("pilots/", "configs/single/")) or item["path"] == "configs/multi_asset.yaml":
            assert hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"], item["path"]
    verify_forward_exports(ROOT, baseline["files"])


@pytest.mark.parametrize("corruption", ("journal_prefix", "status_count", "csv_row"))
def test_checkpoint_validation_rejects_history_or_export_changes(tmp_path, corruption):
    import shutil
    from tools.audit.checkpoint_exports import verify_forward_exports
    prefix = Path("pilots/free/forward")
    target = tmp_path / prefix
    target.mkdir(parents=True)
    for name in ("source_lock.json", "protocol.json"):
        shutil.copyfile(ROOT / prefix / name, target / name)
    shutil.copytree(ROOT / prefix / "results", target / "results")
    baseline = json.loads((ROOT / "artifacts/v2/m0-audit-20261130/baseline/source_snapshot.json").read_text())
    verify_forward_exports(tmp_path, baseline["files"])
    if corruption == "journal_prefix":
        path = target / "results/daily/2026-11-30.jsonl"
        path.write_text(path.read_text().replace("initial_flat_paper_balance", "changed_initial_balance", 1))
    elif corruption == "status_count":
        path = target / "results/status.json"
        value = json.loads(path.read_text()); value["prediction_batches"] += 1
        path.write_text(json.dumps(value))
    else:
        path = target / "results/predictions.csv"
        path.write_text(path.read_text() + "fake,now,BTCUSDT,0,0,0,0,0,0,fit,forged\n")
    with pytest.raises(ValueError):
        verify_forward_exports(tmp_path, baseline["files"])


def test_registry_reserves_separate_disabled_run_and_journal_identities():
    registry = json.loads((ROOT / "configs/v2/experiments/run_registry.json").read_text())
    entries = registry["experiments"]
    for key in ("experiment_id", "journal_namespace", "artifact_namespace"):
        assert len({row[key] for row in entries}) == len(entries), key
    assert {"engineering_replay", "exploratory_development", "confirmatory_historical", "existing_frozen_forward", "prospective_shadow"} <= {row["purpose"] for row in entries}
    for row in entries:
        assert row["execution_enabled"] is False
        assert row["network_allowed"] is False
        assert row["real_orders_allowed"] is False
        assert row["legacy_imports_allowed"] is False
        if "source_protocol_path" in row:
            source = ROOT / row["source_protocol_path"]
            assert (ROOT / row["source_artifact_root"]).is_dir()
            assert hashlib.sha256(source.read_bytes()).hexdigest() == row["source_protocol_sha256"]
            protocol = json.loads(source.read_text())
            assert protocol.get("experiment_id", protocol.get("pilot_id")) == row["original_protocol_id"]
            if row["source_subsection"]:
                for key, value in row["frozen_reference_settings"].items():
                    assert protocol[row["source_subsection"]][key] == value
        else:
            assert row["status"] == "RESERVED_NOT_RUNNABLE"
            assert row["protocol_sha256"] is None


def test_component_map_covers_every_pilot_module_without_claiming_it_is_ported():
    import ast
    import re
    mapping = json.loads((ROOT / "docs/v2/migration_map.json").read_text())
    seen = set()
    tests = {node.name for path in (ROOT / "pilots").rglob("test_*.py")
             for node in ast.walk(ast.parse(path.read_text())) if isinstance(node, ast.FunctionDef)}
    for row in mapping["components"]:
        assert row["decision"] in {"reuse unchanged", "wrap", "port + test", "retain only as pilot", "reject"}
        assert row["implementation_status"] == "MAPPING_ONLY_NOT_PORTED"
        assert row["destination_contract"] and row["required_before_promotion"]
        for source in row["sources"]:
            assert (ROOT / source).is_file(), source
            seen.add(source)
        for name in re.findall(r"\btest_[a-z0-9_]+\b", row["existing_evidence"]):
            if name.endswith(("statistics", "transfer")):
                continue  # File names are references to a suite.
            assert name in tests, name
    assert {str(p.relative_to(ROOT)) for p in (ROOT / "pilots").rglob("*.py")} <= seen
