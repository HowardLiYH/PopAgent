"""One explicitly permitted public funding-history request for integration QC."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trading_agents.v2.public_data import PublicDataClient, PublicReadPermission  # noqa: E402
from trading_agents.v2.provenance import publish  # noqa: E402

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--allow-binance-read", action="store_true")
    p.add_argument("--cafile")
    p.add_argument(
        "--symbol", choices=("BTCUSDT", "ETHUSDT", "SOLUSDT"), default="BTCUSDT"
    )
    args = p.parse_args()
    client = PublicDataClient(
        PublicReadPermission(binance_allowed=args.allow_binance_read),
        request_budget=1,
        cafile=args.cafile,
    )
    result = client.get(
        "/fapi/v1/fundingRate",
        symbol=args.symbol,
        startTime=1735689600000,
        endTime=1736294399999,
        limit=100,
    )
    publish(args.output, args.symbol[:-4].lower() + "-2025-01-funding.json", result)
    print(
        {
            "rows": len(result["response"]),
            "received_ms": result["received_ms"],
            "response_sha256": result["raw_sha256"],
        }
    )
