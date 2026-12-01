from decimal import Decimal as D
import pytest
from trading_agents.v2.ledger import Ledger
from trading_agents.v2.metrics import equity_metrics, forecast_metrics
from test_foundation import BTC


def test_regular_equity_cash_flow_neutral_and_annualization():
    ledger = Ledger("100")
    ledger.mark(BTC, "1", 0, "m0")
    a = ledger.snapshot()
    ledger.external_cash("10", 3600000, "deposit")
    b = ledger.snapshot()
    ledger.external_cash("-10", 7200000, "withdraw")
    c = ledger.snapshot()
    m = equity_metrics((a, b, c), 3600000)
    assert (
        m["flow_neutral_return"] == 0 and m["max_drawdown"] == 0 and m["cagr"] is None
    )
    with pytest.raises(ValueError):
        equity_metrics((a, c), 3600000)
    assert forecast_metrics([0.0, 1.0], [1.0, 1.0])["mse"] == 0.5


def test_drawdown_includes_initial_peak():
    ledger = Ledger("100")
    ledger.mark(BTC, "1", 0, "m")
    a = ledger.snapshot()
    # Independent explicit account-state oracle: no external flow, -10%, +5.56%.
    b = a.model_copy(update={"asof_ms": 3600000, "equity": D("90")})
    c = a.model_copy(update={"asof_ms": 7200000, "equity": D("95")})
    m = equity_metrics((a, b, c), 3600000)
    assert m["max_drawdown"] == pytest.approx(0.1)
    assert m["flow_neutral_return"] == pytest.approx(-0.05)
