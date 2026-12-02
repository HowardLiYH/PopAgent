"""Score the already-frozen complete market predictions, without fitting."""

import argparse
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
from trading_agents.v2.cross_asset.runner import offline  # noqa: E402
from trading_agents.v2.moe_research.analysis import evaluate  # noqa: E402
from trading_agents.v2.moe_research.study import write_json  # noqa: E402
from trading_agents.v2.moe_research.resources import guard  # noqa: E402
from trading_agents.v2.provenance import file_digest  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=".evidence/mr-market-001")
    parser.add_argument("--output", default="artifacts/v2/mr-market-001/results.json")
    args = parser.parse_args()
    offline()
    start = time.monotonic()
    guard(ROOT)
    config = json.loads(Path("configs/v2/mr_frozen.json").read_text())
    instruments = json.loads(
        Path("artifacts/v2/xv-data-001/instruments.json").read_text()
    )
    paths = [
        Path(args.input) / (s + "-predictions.parquet") for s in ["cross", "legacy"]
    ]
    frames = [pd.read_parquet(p) for p in paths]
    result = evaluate(*frames, config, instruments)
    result["prediction_hashes"] = {str(p): file_digest(p) for p in paths}
    result["config_hash"] = file_digest("configs/v2/mr_frozen.json")
    result["scoring_seconds"] = time.monotonic() - start
    write_json(args.output, result)
    print(json.dumps({k: result[k] for k in ["decision", "primary", "common_table"]}))


if __name__ == "__main__":
    main()
