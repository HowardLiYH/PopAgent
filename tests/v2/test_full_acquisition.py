import copy
import json
from pathlib import Path

import pytest

from tools.v2.fetch_full_batch import remaining, validate_plan


def test_budgets_count_failed_and_pending_attempts():
    envelope = json.loads(Path("configs/v2/full_envelope.json").read_text())
    rows = [{"group": "options", "charged_bytes": 1000, "status": "error"}] * 180
    assert remaining(envelope, rows, "options")[0] == 0
    assert remaining(envelope, rows, "positioning")[0] == 100
    rows += [{"group": "positioning", "charged_bytes": 1000}] * 100
    rows += [{"group": "settlement_crossmarket", "charged_bytes": 1000}] * 120
    assert remaining(envelope, rows, "positioning")[0] == 0


def test_source_manifest_cannot_enable_private_or_requester_pays():
    envelope = json.loads(Path("configs/v2/full_envelope.json").read_text())
    plan = json.loads(Path("configs/v2/full_options_catalog_001.json").read_text())
    validate_plan(plan, envelope)
    for url in [
        "https://fapi.binance.com/fapi/v1/order",
        "https://example.com/data/x",
        "http://data.binance.vision/data/x",
        "https://s3-ap-northeast-1.amazonaws.com/private-bucket",
        "https://data.binance.vision/data/x?requestPayer=requester",
    ]:
        changed = copy.deepcopy(plan)
        changed["requests"][0]["url"] = url
        with pytest.raises(ValueError):
            validate_plan(changed, envelope)
