from copy import deepcopy
from decimal import Decimal as D
import pytest
from trading_agents.v2.contracts import (
    Fill,
    FundingEvent,
    InstrumentMetadata,
    PortfolioTarget,
    Trade,
)
from trading_agents.v2.execution import RiskEngine, SimulatedOMS, target_to_intent
from trading_agents.v2.ledger import Ledger
from trading_agents.v2.provenance import digest
from test_foundation import BTC, context


META = InstrumentMetadata(
    instrument=BTC,
    version="1",
    effective_ms=0,
    available_ms=0,
    tick_size="0.01",
    quantity_step="0.01",
    min_quantity="0.01",
    min_notional="0",
    max_leverage=5,
    maintenance_fraction=0.05,
    provenance="synthetic engineering rules",
)


def fill(qty="2", price="100", side="BUY", fee="1", time=1, name="f"):
    return Fill(
        fill_id=name,
        intent_id="i",
        instrument=BTC,
        time_ms=time,
        side=side,
        quantity_base=qty,
        price=price,
        fee_settlement=fee,
    )


def target(ledger, quantity="1", time=2):
    q = D(quantity)
    return PortfolioTarget(
        decision_id="d" + str(time),
        asof_ms=time,
        instrument=BTC,
        target_quantity_base=q,
        target_notional_usd=q * ledger.marks[BTC],
        target_weight=0.1,
        leverage_setting=1,
        margin_mode="cross",
        forecast_ids=("f",),
        risk_snapshot_id=ledger.snapshot().snapshot_id,
    )


def trade(time=4, price="100", qty="100", name="t"):
    event = context(name, time)
    return type(event).model_validate(
        event.model_dump()
        | {"payload": Trade(trade_id=name, side="BUY", price=price, quantity_base=qty)}
    )


def prepared():
    ledger = Ledger("1000")
    ledger.mark(BTC, "100", 1, "mark")
    oms = SimulatedOMS(
        ledger, (META,), fee_rate="0.001", slippage="0", participation="0.1"
    )
    t = target(ledger)
    risk = RiskEngine(max_gross_fraction="0.5").evaluate(
        t, ledger.snapshot(), META, D("100"), 1, 2
    )
    intent = target_to_intent(t, D("0"), META, 100)
    return ledger, oms, t, risk, intent


def test_long_short_fees_and_funding_hand_calculation():
    for side, expected in [("BUY", D("1018.8")), ("SELL", D("979.2"))]:
        ledger = Ledger("1000")
        ledger.mark(BTC, "100", 0, "m0")
        ledger.fill(fill(side=side))
        ledger.mark(BTC, "110", 2, "m1")
        funding = FundingEvent(
            settlement_id="h1",
            rate="0.001",
            reference_price="100",
            reference_kind="synthetic",
            interval_seconds=3600,
        )
        ledger.settle(BTC, funding, 3)
        assert ledger.snapshot().equity == expected
        assert ledger.snapshot().funding_pnl == D("-0.2" if side == "BUY" else "0.2")
        assert not ledger.settle(BTC, funding, 3)
        assert ledger.snapshot(1).equity == ledger.snapshot(5).equity
        assert (
            ledger.snapshot(1).positions[0].margin_reserved
            == 5 * ledger.snapshot(5).positions[0].margin_reserved
        )


def test_add_partial_close_reversal_and_external_flow():
    ledger = Ledger("1000")
    ledger.mark(BTC, "100", 0, "m0")
    ledger.fill(fill(fee="0"))
    ledger.fill(fill(qty="2", price="120", fee="0", time=2, name="add"))
    assert ledger.snapshot().positions[0].entry_price == D("110")
    ledger.mark(BTC, "130", 3, "m1")
    ledger.fill(
        fill(qty="1", price="130", side="SELL", fee="1", time=4, name="partial")
    )
    state = ledger.snapshot()
    assert (state.collateral, state.equity) == (D("1019"), D("1079"))
    assert state.positions[0].realized_pnl == D("20")
    ledger.fill(
        fill(qty="5", price="125", side="SELL", fee="2", time=5, name="reverse")
    )
    state = ledger.snapshot()
    pos = state.positions[0]
    assert (pos.quantity_base, pos.entry_price, pos.realized_pnl) == (
        D("-2"),
        D("125"),
        D("65"),
    )
    assert (state.collateral, state.equity) == (D("1062"), D("1052"))
    ledger.external_cash("500", 6, "deposit")
    assert ledger.snapshot().equity == D("1552")
    assert ledger.snapshot().external_flows == D("500")
    ledger.external_cash("-100", 7, "withdrawal")
    assert ledger.snapshot().equity == D("1452")


def test_no_trade_duplicate_restart_tamper_atomic_rejection():
    ledger = Ledger("1000")
    ledger.mark(BTC, "100", 0, "m0")
    ledger.mark(BTC, "999", 2, "m1")
    assert ledger.snapshot().equity == 1000
    ledger.fill(fill(time=3))
    before = ledger.checkpoint()
    assert not ledger.fill(fill(time=3))
    with pytest.raises(ValueError):
        ledger.fill(fill(time=3, fee="2"))
    with pytest.raises(ValueError):
        ledger.mark(BTC, "-1", 4, "bad")
    with pytest.raises(ValueError):
        ledger.external_cash("1", 1, "late")
    assert ledger.checkpoint() == before
    restored = Ledger.restore(before)
    assert restored.checkpoint() == before
    assert not restored.fill(fill(time=3))
    corrupted = deepcopy(before)
    corrupted["journal"][0]["payload"]["price"] = "1000"
    with pytest.raises(ValueError):
        Ledger.restore(corrupted)


def test_risk_limits_staleness_and_pending_reserve():
    ledger, oms, t, risk, intent = prepared()
    assert risk.approved
    engine = RiskEngine(max_gross_fraction="0.5")
    assert not engine.evaluate(
        t, ledger.snapshot(), META, D("100"), 1, 2, pending_notional=D("500")
    ).approved
    assert not engine.evaluate(
        t, ledger.snapshot(), META, D("100"), 1, 1000000
    ).approved
    assert not engine.evaluate(
        target(ledger, "100"), ledger.snapshot(), META, D("100"), 1, 2
    ).approved
    assert target_to_intent(target(ledger, "0.009"), D("0"), META, 100) is None
    assert target_to_intent(
        target(ledger, "-1.019"), D("0"), META, 100
    ).quantity_base == D("1.01")


def test_next_observation_partial_ioc_duplicate_and_fee():
    ledger, oms, t, risk, intent = prepared()
    oms.submit(intent, risk, t)
    assert oms.observe(trade(time=2, name="early")) == ()
    got = oms.observe(trade(time=4, qty="5"))
    assert len(got) == 1 and got[0].quantity_base == D("0.5")
    assert ledger.snapshot().equity == D("999.95")
    assert oms.status[intent.intent_id] == "partial_cancelled"
    assert oms.observe(trade(time=4, qty="5")) == ()
    assert oms.observe(trade(time=5, name="t2")) == ()
    with pytest.raises(ValueError):
        oms.observe(trade(time=4, qty="9"))


def test_no_fill_expiry_fill_time_margin_and_risk_binding():
    ledger, oms, t, risk, intent = prepared()
    forged = intent.model_copy(update={"quantity_base": D("4")})
    with pytest.raises(PermissionError):
        oms.submit(forged, risk, t)
    oms.submit(intent, risk, t)
    oms.observe(trade(time=4, qty="0.001"))
    assert oms.status[intent.intent_id] == "no_fill" and not oms.fills
    ledger, oms, t, risk, intent = prepared()
    oms.submit(intent, risk, t)
    oms.observe(trade(time=101))
    assert oms.status[intent.intent_id] == "expired"
    ledger, oms, t, risk, intent = prepared()
    oms.submit(intent, risk, t)
    ledger.external_cash("-950", 3, "withdrawal")
    assert oms.observe(trade(time=4)) == ()
    assert oms.status[intent.intent_id] == "fill-time margin rejected"


def test_replay_checkpoint_identical_continuation():
    ledger = Ledger("1000")
    ledger.mark(BTC, "100", 0, "m0")
    ledger.fill(fill())
    restored = Ledger.restore(ledger.checkpoint())
    for item in (ledger, restored):
        item.mark(BTC, "90", 3, "m1")
        item.fill(fill(side="SELL", qty="4", time=4, name="r"))
    assert digest(ledger.checkpoint()) == digest(restored.checkpoint())


def test_pending_oms_restart_and_corruption():
    ledger, oms, t, risk, intent = prepared()
    oms.submit(intent, risk, t)
    restored = SimulatedOMS.restore(oms.checkpoint())
    assert restored.observe(trade()) == oms.observe(trade())
    assert restored.checkpoint() == oms.checkpoint()
    corrupted = oms.checkpoint()
    corrupted["state"]["remaining"][intent.intent_id] = "999"
    with pytest.raises(ValueError):
        SimulatedOMS.restore(corrupted)


def test_order_resubmission_after_fill_and_pending_serial_admission():
    ledger, oms, t, risk, intent = prepared()
    assert oms.submit(intent, risk, t)
    assert not oms.submit(intent, risk, t)
    t2 = target(ledger, "2", 3)
    risk2 = RiskEngine().evaluate(t2, ledger.snapshot(), META, D("100"), 1, 3)
    i2 = target_to_intent(t2, D("0"), META, 100)
    with pytest.raises(PermissionError):
        oms.submit(i2, risk2, t2)
    oms.observe(trade())
    assert not oms.submit(intent, risk, t)
