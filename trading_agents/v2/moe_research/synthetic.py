"""Frozen development generators; regime truth is never a model input."""

import numpy as np
import pandas as pd

from ..cross_asset.panel import DAY, HOUR


def generate(family, seed, config):
    if family not in config["synthetic"]["families"]:
        raise ValueError("unknown synthetic family")
    rng = np.random.default_rng(seed)
    rows = []
    biases = np.array([-0.6, 0.0, 0.6])
    slopes = np.array([-0.9, 0.8, -0.9])
    for t in range(config["synthetic"]["origins"]):
        for a in range(config["synthetic"]["assets"]):
            regime = ((t // 32) + a) % 3
            if family == "rare":
                regime = 2 if (t + 7 * a) % 64 < 5 else ((t // 32) + a) % 2
            u, v = rng.normal(0, 0.7, 2)
            visible = regime - 1 + rng.normal(0, 0.18)
            if family in {"redundant", "stationary"}:
                visible = rng.normal()
            if family == "misleading" and t >= 256:
                visible = -visible
            x1, x2 = -7 + u, -7 + v
            x0 = x1 + 1.1 * visible
            shared = -6.7 + 0.35 * u + 0.15 * v + 0.08 * a
            correction = biases[regime] + slopes[regime] * v
            if family == "redundant":
                correction = 0.0
            elif family == "stationary":
                correction = 0.6 * np.tanh(u)
            elif family == "recurrence":
                blend = 0.5 + 0.5 * np.sin(t / 40)
                previous = (regime + 2) % 3
                correction = blend * correction + (1 - blend) * (
                    biases[previous] + slopes[previous] * v
                )
                if 256 <= t < 384:
                    correction *= -1
            true_variance = float(np.exp(shared + correction))
            target = float(true_variance * rng.gamma(12.0, 1 / 12.0))
            rows.append(
                dict(
                    symbol=["BTCUSDT", "ETHUSDT"][a],
                    origin=(t + 1) * DAY,
                    maturity=(t + 1 + config["synthetic"]["label_delay_days"]) * DAY,
                    feature_end=(t + 1) * DAY - HOUR,
                    feature_start=(t - 29) * DAY - HOUR,
                    x0=x0,
                    x1=x1,
                    x2=x2,
                    target=target,
                    target_valid=True,
                    feature_valid=True,
                    age_days=np.nan,
                    age_bucket="UNKNOWN",
                    asset_class="crypto",
                    context_available=not (family == "misleading" and 192 <= t < 224),
                    true_regime=int(regime),
                    oracle_variance=true_variance,
                    day=t,
                )
            )
    return pd.DataFrame(rows)
