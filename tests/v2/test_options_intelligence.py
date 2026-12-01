from dataclasses import replace
import datetime as dt
import math

import pytest

from trading_agents.v2.options_intelligence.contracts import (
    InformationClock,
    OpenInterest,
    OptionInstrument,
    OptionQuote,
    RevisionStore,
    iv_decimal,
    timestamp_ms,
)
from trading_agents.v2.options_intelligence.data import (
    index_snapshot,
    normalize_chain,
    session_boundary,
)
from trading_agents.v2.options_intelligence.features import (
    constant_tenor_iv,
    exposure,
    put_call_ratio,
    skew_25delta,
)


def fixture(side="call"):
    meta = OptionInstrument(
        "fixture",
        "equity_options",
        "X",
        "X",
        side,
        100000000,
        100,
        "European",
        "cash",
        "USD",
        "USD",
        "quote",
        100,
        True,
        "a" * 64,
        "synthetic-v1",
    )
    clock = InformationClock(1000, 1100, 1200, 1300, 1100, "synthetic")
    q = OptionQuote(
        meta,
        clock,
        1,
        2,
        1.5,
        0.2,
        0.5 if side == "call" else -0.5,
        0.02,
        100,
        "fixture",
        "d_underlying_delta/d_quote_price",
        "v1",
    )
    return q, OpenInterest(10, "contracts", clock, "v1")


def test_explicit_time_and_vol_units():
    assert timestamp_ms(1700000000, "s") == timestamp_ms(1700000000000, "ms")
    assert iv_decimal(40, "percent") == iv_decimal(0.4, "decimal")
    with pytest.raises(ValueError):
        iv_decimal(40, "index_points")
    with pytest.raises(ValueError):
        timestamp_ms(1, "unknown")


def test_late_disclosure_and_oi_do_not_backdate_receipt():
    clock = InformationClock(
        1000,
        1000 + 8 * 3600000,
        1000 + 8 * 3600000,
        2000 + 8 * 3600000,
        5000,
        "post2026-11-10 synthetic delayed block",
    )
    assert not clock.eligible(10000, 100000000)
    assert clock.eligible(10000, 100000000, "retrospective_modeled")
    assert not clock.eligible(clock.processed_ms, 100000000)
    with pytest.raises(ValueError):
        InformationClock(1000, 999, 1100, 1200)


def test_gross_gamma_inventory_sign_and_amount_units():
    for side in ["call", "put"]:
        q, oi = fixture(side)
        assert exposure(q, oi, 1, 2000, 10000)["gross_gamma_quote_per_1pct"] == 2000
        assert exposure(q, oi, -1, 2000, 10000)["scenario_signed_gamma"] == -2000
        assert (
            exposure(q, replace(oi, quantity=1000, unit="underlying"), 1, 2000, 10000)[
                "gross_gamma_quote_per_1pct"
            ]
            == 2000
        )
        assert (
            exposure(
                replace(q, instrument=replace(q.instrument, multiplier=150)),
                oi,
                1,
                2000,
                10000,
            )["gross_gamma_quote_per_1pct"]
            == 3000
        )
        assert (
            exposure(q, replace(oi, quantity=0), 1, 2000, 10000)[
                "gross_gamma_quote_per_1pct"
            ]
            == 0
        )
        for changed in [replace(oi, quantity=None), replace(oi, unit="unknown")]:
            with pytest.raises(ValueError):
                exposure(q, changed, 1, 2000, 10000)
        with pytest.raises(ValueError):
            exposure(
                replace(q, instrument=replace(q.instrument, settlement="inverse")),
                oi,
                1,
                2000,
                10000,
            )


def test_independent_finite_difference_gamma_and_quote_conversion():
    S, K, T, sigma = 100.0, 100.0, 0.5, 0.2

    def normal(x):
        return (1 + math.erf(x / math.sqrt(2))) / 2

    def call(s):
        d1 = (math.log(s / K) + sigma * sigma * T / 2) / (sigma * math.sqrt(T))
        d2 = d1 - sigma * math.sqrt(T)
        return s * normal(d1) - K * normal(d2)

    d1 = (math.log(S / K) + sigma * sigma * T / 2) / (sigma * math.sqrt(T))
    analytic = math.exp(-d1 * d1 / 2) / (
        math.sqrt(2 * math.pi) * S * sigma * math.sqrt(T)
    )
    step = 0.01
    assert (call(S + step) - 2 * call(S) + call(S - step)) / step**2 == pytest.approx(
        analytic, rel=1e-6
    )
    q, _ = fixture()
    q = replace(
        q,
        instrument=replace(
            q.instrument, premium_unit="underlying", premium_currency="BTC"
        ),
        underlying_price=50000,
    )
    assert q.premium_in_quote(0.01) == 500
    with pytest.raises(ValueError):
        replace(q, underlying_price=None).premium_in_quote(0.01)


def test_term_variance_skew_and_missing_ratio():
    assert constant_tenor_iv([(30, 0.2), (60, 0.4)], 45) == pytest.approx(
        math.sqrt(0.12)
    )
    with pytest.raises(ValueError):
        constant_tenor_iv([(30, 0.2), (60, 0.4)], 90)
    assert skew_25delta([(0.2, 0.2), (0.3, 0.3)], [(-0.3, 0.4), (-0.2, 0.3)])[
        "put_minus_call_iv"
    ] == pytest.approx(0.1)
    assert put_call_ratio(2, 4, True) == 0.5
    assert put_call_ratio(0, 0, True) is None
    assert put_call_ratio(None, 2, True) is None


def test_revisions_namespace_staleness_and_expiry():
    q, oi = fixture()
    store = RevisionStore()
    assert store.append(q.instrument.key, "v1", q)
    assert not store.append(q.instrument.key, "v1", q)
    with pytest.raises(ValueError):
        store.append(q.instrument.key, "v1", replace(q, mark=1.6))
    assert store.append(q.instrument.key, "v2", replace(q, revision="v2"))
    with pytest.raises(ValueError):
        exposure(q, oi, 1, 100000, 1000)
    with pytest.raises(ValueError):
        replace(q, bid=3)
    with pytest.raises(ValueError):
        replace(q, instrument=replace(q.instrument, expiry_ms=1000))


def test_index_cutoff_future_mutation_and_conflicts():
    t = 86400000
    cut = t - 3600000
    rows = [
        {"symbol": "BTCBVOLUSDT", "calc_time": str(cut - 1000), "index_value": "40"},
        {"symbol": "BTCBVOLUSDT", "calc_time": str(cut), "index_value": "50"},
    ]
    a = index_snapshot(rows, t)
    rows[1]["index_value"] = "10000"
    assert index_snapshot(rows, t) == a
    assert not index_snapshot(rows, t + 86400000)["eligible"]
    with pytest.raises(ValueError):
        index_snapshot([rows[0], {**rows[0], "index_value": "41"}], t)


def test_native_malformed_strike_and_no_invented_historical_units():
    row = {
        "date": "2023-10-23",
        "hour": "00",
        "symbol": "BTC-231027-33000-C",
        "type": "C",
        "underlying": "BTCUSDT",
        "strike": "231027-33000",
        "volume_contracts": "2",
        "volume_usdt": "2",
    }
    parsed = normalize_chain(row, "a" * 64, 1800000000000)
    assert parsed["strike"] == 33000
    assert parsed["historical_multiplier_verified"] is None
    assert len(parsed["quality_flags"]) == 2
    assert parsed["openinterest_contracts"] is None
    with pytest.raises(ValueError):
        normalize_chain({**row, "type": "P"}, "a" * 64, 1800000000000)


def test_session_clock_dst_holidays_and_staleness():
    assert session_boundary(dt.date(2026, 3, 6), set(), {}).hour == 21
    assert session_boundary(dt.date(2026, 3, 9), set(), {}).hour == 20
    assert session_boundary(dt.date(2026, 7, 3), {"2026-07-03"}, {}) is None
    assert (
        session_boundary(dt.date(2026, 11, 27), set(), {"2026-11-27": (13, 0)}).hour
        == 18
    )
