import numpy as np
import pandas as pd

from tools.v2.plan_xpr_confirmation import required_blocks, block_summary
from trading_agents.v2.cross_asset.panel import DAY


def test_power_uses_effect_minus_boundary_not_total_effect():
    sd = 0.39236732332147034
    effect = 0.19316819782102143
    boundary = 0.02617252441014974
    assert required_blocks(sd, boundary) == 1765
    assert required_blocks(sd, effect) == 33
    assert required_blocks(sd, effect, boundary) == 44
    assert required_blocks(sd, boundary, boundary) is None
    assert required_blocks(1.5 * sd, effect, boundary) == 98


def test_calendar_blocks_do_not_count_asset_rows_as_independent():
    dates = np.arange(56) * DAY
    one = pd.DataFrame({"origin": dates, "difference": np.sin(np.arange(56) / 10)})
    duplicate = pd.concat([one] * 13, ignore_index=True)
    left, right = block_summary(one, 14), block_summary(duplicate, 14)
    assert (
        left["blocks"] == right["blocks"]
        and left["observed_dates"] == right["observed_dates"]
    )
    for key in ("sd", "block_means", "sd_resample_range"):
        np.testing.assert_allclose(left[key], right[key], rtol=1e-14, atol=1e-15)
    assert block_summary(one, 14)["blocks"] == 4
