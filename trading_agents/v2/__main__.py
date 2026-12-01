"""Offline configuration/manifest validation; no hidden live run route."""

import argparse
from pathlib import Path
from .config import ExperimentConfig, RunManifest
from .guards import ExecutionMode, offline_runtime
from .provenance import digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate-config", "verify-manifest"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    with offline_runtime(ExecutionMode()):
        kind = ExperimentConfig if args.command == "validate-config" else RunManifest
        model = kind.model_validate_json(args.path.read_bytes())
        if isinstance(model, RunManifest):
            model.verify(args.root)
        print(digest(model))


if __name__ == "__main__":
    main()
