import unittest
import numpy as np
import pandas as pd
from statistics_utils import daily_returns,joint_intervals,return_metrics


class AlignedStatisticsTests(unittest.TestCase):
    def test_daily_compounding_and_midnight_assignment(self):
        ix=pd.date_range('2023-01-01 01:00',periods=48,freq='h',tz='UTC')
        r=pd.Series(0.,index=ix);r.iloc[23]=.1;r.iloc[24]=-.1
        d=daily_returns(r)
        self.assertAlmostEqual(d.iloc[0],.1);self.assertAlmostEqual(d.iloc[1],-.1)
        self.assertAlmostEqual(np.prod(1+d)-1,return_metrics(r)['net_return'])

    def test_calendar_holes_are_rejected(self):
        ix=pd.date_range('2023-01-01 01:00',periods=49,freq='h',tz='UTC').delete(10)
        with self.assertRaises(ValueError):daily_returns(pd.Series(0.,index=ix))

    def test_shared_resampling_preserves_cross_asset_dependence(self):
        ix=pd.date_range('2023-01-01',periods=50,freq='D',tz='UTC')
        x=np.random.default_rng(2).normal(0,.01,len(ix))
        result=joint_intervals(pd.DataFrame({'ETH':x,'SOL':x,'zero':x-x},index=ix),n=300)
        for field in ('mean_daily','ci95_low','ci95_high','adjusted_low','adjusted_high'):
            self.assertEqual(result.loc[0,field],result.loc[1,field]);self.assertEqual(result.loc[2,field],0.)
        self.assertLessEqual(result.loc[0,'adjusted_low'],result.loc[0,'ci95_low'])
        self.assertGreaterEqual(result.loc[0,'adjusted_high'],result.loc[0,'ci95_high'])


if __name__=='__main__':unittest.main()
