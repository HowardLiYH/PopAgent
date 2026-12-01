import unittest
import numpy as np
import pandas as pd
from core import Ledger, fixed_share, summarize_equity


class AccountingTests(unittest.TestCase):
    def test_quantity_pnl_independent_of_leverage_and_unrelated_capital(self):
        for capital in (10000., 20000.):
            for side in (-1, 1):
                l = Ledger(initial=capital, equity=capital, quantity=side*.02, last_mark=100000.)
                l.mark_and_fund(102000.)
                self.assertAlmostEqual(l.price_pnl, side*40.)

    def test_settlement_only_and_sign(self):
        for q in (-2., 2.):
            l = Ledger(quantity=q, last_mark=100.)
            l.mark_and_fund(100., 0.)
            self.assertEqual(l.funding_pnl, 0.)
            l.mark_and_fund(100., .001)
            self.assertAlmostEqual(l.funding_pnl, -q*.1)
            l.rebalance(0., 100., 100., 0.)
            l.mark_and_fund(100., .001)
            self.assertAlmostEqual(l.funding_pnl, -q*.1)

    def test_drift_requires_trade_even_with_constant_target(self):
        l = Ledger(); l.mark_and_fund(100.)
        l.rebalance(.5, 100., 100., 0.)
        l.mark_and_fund(110.)
        fill = l.rebalance(.5, 110., 110., 0.)
        self.assertAlmostEqual(fill['delta']*110, -250.)

    def test_basis_costs_reversal_and_post_cost_cap(self):
        l = Ledger(); l.mark_and_fund(100.)
        for target, trade, mark in ((.5, 101., 100.), (-.5, 98., 99.), (0., 102., 103.)):
            l.mark_and_fund(mark)
            l.rebalance(target, trade, mark, .001)
            self.assertAlmostEqual(l.quantity*mark/l.equity, target)
            self.assertLess(l.reconcile(), 1e-7)
        self.assertEqual(l.quantity, 0.)
        self.assertGreater(l.costs, 0.)

    def test_initial_loss_and_final_exit_in_metrics(self):
        ix = pd.date_range('2025-01-01', periods=3, freq='h', tz='UTC')
        f = pd.DataFrame({'equity': [9990., 10000., 9980.]}, index=ix)
        s, r = summarize_equity(f, 10000.)
        self.assertAlmostEqual(s['net_return'], -.002)
        self.assertAlmostEqual(s['max_drawdown'], .002)
        self.assertAlmostEqual(np.prod(1+r)-1, s['net_return'])

    def test_future_labels_cannot_change_past_weights(self):
        ix = pd.date_range('2025-01-01', periods=50, freq='4h', tz='UTC')
        rng = np.random.default_rng(3)
        f = pd.DataFrame(rng.normal(0, .01, (50, 3)), index=ix)
        y = pd.Series(rng.normal(0, .01, 50), index=ix)
        p, w = fixed_share(f, y, 4, .0001)
        changed = y.copy(); changed.iloc[20:] *= 100
        p2, w2 = fixed_share(f, changed, 4, .0001)
        np.testing.assert_array_equal(p.iloc[:21], p2.iloc[:21])
        np.testing.assert_array_equal(w[:21], w2[:21])
        np.testing.assert_array_equal(w[0], np.ones(3)/3)

    def test_against_independent_cash_plus_inventory_account(self):
        rng = np.random.default_rng(27)
        l = Ledger(); cash = 10000.; q = 0.
        for mark, offset, rate, target in zip(rng.uniform(80,120,100),
                rng.uniform(-.2,.2,100), rng.uniform(-.001,.001,100),
                rng.uniform(-.5,.5,100)):
            trade=mark+offset
            cash -= q*mark*rate
            l.mark_and_fund(mark,rate)
            self.assertAlmostEqual(l.equity,cash+q*mark,places=8)
            fill=l.rebalance(target,trade,mark,.0006)
            cash -= fill['delta']*trade+abs(fill['delta'])*trade*.0006
            q += fill['delta']
            self.assertAlmostEqual(l.equity,cash+q*mark,places=8)


if __name__ == '__main__':
    unittest.main()
