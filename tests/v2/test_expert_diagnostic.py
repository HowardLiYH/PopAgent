"""Checks for causal contexts and dependence-preserving descriptive arithmetic."""

import numpy as np
import pandas as pd

from tools.v2.diagnose_experts import (
    arithmetic,
    block_counts,
    contexts,
    summarize,
    winner_shares,
)


def test_future_outcomes_do_not_change_earlier_contexts():
    frame = pd.DataFrame(
        {"outcome": np.sin(np.arange(120)) / 100},
        index=pd.date_range("2025-01-01", periods=120, freq="4h", tz="UTC"),
    )
    original = contexts(frame)
    changed = frame.copy()
    changed.iloc[80:, 0] = 0.5
    pd.testing.assert_frame_equal(original.iloc[:81], contexts(changed).iloc[:81])
    # Missing calendar intervals cannot masquerade as six consecutive returns.
    gap = contexts(frame.drop(frame.index[75]))
    assert (
        not gap.loc[frame.index[76:82], ["momentum_positive", "momentum_nonpositive"]]
        .any()
        .any()
    )
    assert not original.iloc[:48][["vol_high", "vol_low"]].any().any()


def test_arithmetic_and_unattainable_oracle():
    p = np.array([[1.0, 2.0, 3.0, 4.0], [4.0, 3.0, 2.0, 1.0]])
    y = np.array([1.5, 2.5])
    a = arithmetic(p, y)
    np.testing.assert_array_equal(a[:, 5], [2.5, 2.5])
    np.testing.assert_array_equal(a[:, 6], [3.0, 2.0])
    assert np.all((a[:, -1] - y) ** 2 == np.min((p - y[:, None]) ** 2, axis=1))
    np.testing.assert_array_equal(winner_shares(np.ones((2, 4))), np.full((2, 4), 0.25))


def test_joint_date_bootstrap_does_not_treat_duplicate_assets_as_independent():
    rng = np.random.default_rng(456)
    y = rng.normal(size=80)
    a = arithmetic(rng.normal(size=(80, 4)), y)[:, None, :]
    counts = block_counts(80, rng, draws=30)
    assert np.all(counts.sum(axis=1) == 80)
    single = summarize(a, y[:, None], np.ones((80, 1), bool), counts)
    duplicate = summarize(
        np.repeat(a, 3, axis=1),
        np.repeat(y[:, None], 3, axis=1),
        np.ones((80, 3), bool),
        counts,
    )
    for field in ("mse", "relative_mse_vs_zero_pct"):
        for key in ("estimate", "ci95"):
            np.testing.assert_allclose(
                single["metrics"]["equal"][field][key],
                duplicate["metrics"]["equal"][field][key],
            )
    assert duplicate["rows"] == single["rows"] * 3
    assert duplicate["distinct_dates"] == single["distinct_dates"]
