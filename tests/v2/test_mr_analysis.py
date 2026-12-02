import json
from pathlib import Path
import math

import pandas as pd
import pytest

from trading_agents.v2.moe_research.analysis import contrast


def test_date_equal_loss_and_zero_targets_are_not_row_equal_or_dropped():
    config = json.loads(Path("configs/v2/mr_frozen.json").read_text())
    frame = pd.DataFrame(
        dict(
            symbol=["A", "B", "A"],
            origin=[0, 0, 86400000],
            target=[0.0, 4.0, 0.0],
            target_valid=[True] * 3,
            candidate=[1.0] * 3,
            control=[2.0] * 3,
        )
    )
    result = contrast(frame, "candidate", "control", config)
    assert result["difference"] == pytest.approx(0.5 - math.log(2))
    assert result["zero_targets"] == 2 and result["rows"] == 3 and result["dates"] == 2
    assert result["q_candidate"] == pytest.approx(3 - math.log(4))
    assert result["q_comparator"] == pytest.approx(1 - math.log(2))
    assert result["intervals"]["14"]["interval"] is None


def test_pair_mask_excludes_unavailable_comparator_without_zero_imputation():
    config = json.loads(Path("configs/v2/mr_frozen.json").read_text())
    frame = pd.DataFrame(
        dict(
            symbol=["A", "B"],
            origin=[0, 0],
            target=[1.0, 1000.0],
            target_valid=[True, True],
            candidate=[1.0, 1.0],
            control=[1.0, float("nan")],
        )
    )
    result = contrast(frame, "candidate", "control", config)
    assert result["rows"] == 1 and result["difference"] == 0
