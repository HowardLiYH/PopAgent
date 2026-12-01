"""Causal research primitives. No network, credentials, or order submission."""
from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class Ledger:
    initial: float = 10000.
    equity: float = 10000.
    quantity: float = 0.
    last_mark: float | None = None
    price_pnl: float = 0.
    funding_pnl: float = 0.
    costs: float = 0.
    turnover: float = 0.

    def reconcile(self):
        error = self.equity - (self.initial + self.price_pnl + self.funding_pnl - self.costs)
        if abs(error) > 1e-7 or self.equity <= 0:
            raise ValueError(f'Ledger invariant failed: residual={error}, equity={self.equity}')
        return abs(error)

    def mark_and_fund(self, mark, settlement_rate=0.):
        if not np.isfinite(mark) or mark <= 0 or not np.isfinite(settlement_rate):
            raise ValueError('Invalid market observation')
        pnl = 0. if self.last_mark is None else self.quantity * (mark-self.last_mark)
        funding = -self.quantity * mark * settlement_rate
        self.price_pnl += pnl
        self.funding_pnl += funding
        self.equity += pnl + funding
        self.last_mark = mark
        self.reconcile()
        return pnl, funding

    def rebalance(self, weight, trade, mark, cost_rate, cap=.5):
        if not all(np.isfinite(v) for v in (weight, trade, mark, cost_rate)):
            raise ValueError('Non-finite order input')
        if min(trade, mark) <= 0 or cost_rate < 0 or abs(weight) > cap+1e-12:
            raise ValueError('Invalid order input or target exposure')
        before = self.equity
        side = np.sign(weight*before/mark-self.quantity)
        # E_after=E_before+(q_new-q_old)*(mark-trade-c*side*trade).
        # Solve q_new*mark = weight*E_after, including fees and basis.
        a = mark-trade-cost_rate*side*trade
        new = weight*(before-self.quantity*a)/(mark-weight*a)
        delta = new-self.quantity
        if abs(delta) < 1e-12:
            return dict(delta=0., cost=0., basis=0., notional=0.)
        cost = abs(delta)*trade*cost_rate
        basis = delta*(mark-trade)
        self.quantity = new
        self.equity += basis-cost
        self.price_pnl += basis
        self.costs += cost
        self.turnover += abs(delta)*trade/before
        self.reconcile()
        if abs(new*mark/self.equity-weight) > 1e-10:
            raise ValueError('Post-cost target sizing failed')
        return dict(delta=delta, cost=cost, basis=basis, notional=abs(delta)*trade)


def optimal_weight(mu, funding, variance, old, cost, risk_lambda=5., cap=.5):
    curvature = 2*risk_lambda*max(float(variance), 1e-8)
    advantage = float(mu)-float(funding)
    gradient = advantage-curvature*old
    if gradient > cost:
        target = (advantage-cost)/curvature
    elif gradient < -cost:
        target = (advantage+cost)/curvature
    else:
        target = old
    return float(np.clip(target, -cap, cap))


def fixed_share(forecasts, outcomes, horizon, variance, eta=2., share=.01):
    """variance must come from strictly pre-test data; labels mature at t+h."""
    if not np.isfinite(variance) or variance <= 0:
        raise ValueError('Positive pre-test variance required')
    w = np.ones(forecasts.shape[1])/forecasts.shape[1]
    result, weights, pending = [], [], []
    for t, row in forecasts.iterrows():
        while pending and pending[0][0] <= t:
            _, loss = pending.pop(0)
            logs = np.log(w)-eta*loss
            w = np.exp(logs-logs.max()); w /= w.sum()
            w = (1-share)*w+share/len(w)
        weights.append(w.copy())
        if row.isna().any():
            result.append(np.nan)
            continue
        result.append(float(row.values@w))
        if pd.notna(outcomes.loc[t]):
            loss = np.clip((row.values-outcomes.loc[t])**2/(16*variance), 0, 1)
            pending.append((t+pd.Timedelta(hours=horizon), loss))
    return pd.Series(result, index=forecasts.index), np.asarray(weights)


def block_ci(values, block, n=2000, seed=20261129):
    """Circular moving blocks on the unchanged calendar, not compressed dates."""
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or len(x) < 2 or np.isfinite(x).sum() < 2:
        return [None, None]
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(n):
        starts = rng.integers(0, len(x), int(np.ceil(len(x)/block)))
        ii = ((starts[:, None]+np.arange(block)) % len(x)).ravel()[:len(x)]
        means.append(np.nanmean(x[ii]))
    return np.nanpercentile(means, [2.5, 97.5]).tolist()


def summarize_equity(frame, initial):
    # First entry costs at t0 belong to the first actual interval t0->t1.
    eq = frame.equity.to_numpy()
    returns = eq[1:]/eq[:-1]-1
    returns[0] = eq[1]/initial-1
    peak = np.maximum.accumulate(np.r_[initial, eq])[1:]
    hours = (frame.index[-1]-frame.index[0]).total_seconds()/3600
    if hours != len(returns):
        raise ValueError('Equity must be hourly, including idle periods')
    sd = np.std(returns, ddof=1)
    stats = dict(net_return=float(eq[-1]/initial-1),
                 cagr=float((eq[-1]/initial)**(8760/hours)-1),
                 arithmetic_annual_mean=float(np.mean(returns)*8760),
                 naive_sharpe=float(np.mean(returns)/sd*np.sqrt(8760)) if sd > 0 else None,
                 max_drawdown=float(-np.min(eq/peak-1)), hours=int(hours))
    return stats, pd.Series(returns, index=frame.index[1:])
