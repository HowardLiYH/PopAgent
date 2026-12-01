import unittest
from unittest.mock import patch
import numpy as np
import pandas as pd
from experiment import features, ridge, simulate


class PipelineTests(unittest.TestCase):
    def market(self,n=9000):
        ix=pd.date_range('2022-01-01',periods=n,freq='h',tz='UTC')
        rng=np.random.default_rng(84)
        price=100*np.exp(np.cumsum(rng.normal(0,.001,n)))
        p=pd.DataFrame(dict(open=price,close=price,volume=np.ones(n)*100,
                            taker_buy_volume=rng.uniform(20,80,n)),index=ix)
        return p,p.copy(),pd.Series(.00001,index=ix)

    def test_information_cutoff_and_matched_training(self):
        p,m,f=self.market();x,g=features(p,m,f)
        cut=p.index[7000];p2=p.copy();p2.loc[cut:,'close']*=10
        x2,_=features(p2,m,f)
        np.testing.assert_allclose(x.loc[:cut],x2.loc[:cut],equal_nan=True)
        y=m.open.shift(-4)/m.open-1
        a,aa=ridge(x,y,g['A0_price'],4)
        b,bb=ridge(x,y,g['A2_flow'],4)
        self.assertEqual(aa,bb)
        np.testing.assert_array_equal(a.notna(),b.notna())
        self.assertTrue(aa)

    def test_no_trades_on_unscheduled_hours_and_flatten_on_missing(self):
        p,m,f=self.market(20);x=pd.DataFrame({'fund':0.,'rv168':.01,'ret24':.01},index=p.index)
        ix=p.index[::4]
        forecasts=pd.DataFrame({'A0_price':.01,'A1_funding':.01},index=ix)
        forecasts.loc[ix[2],:]=np.nan
        rates=pd.Series(0.,index=p.index)
        stats,r,frame,fills=simulate(p,m,x,rates,forecasts,'A0_price',4,p.index[0],p.index[16],6)
        self.assertTrue((pd.DatetimeIndex(fills.time).hour%4==0).all())
        self.assertEqual(frame.loc[ix[2],'quantity'],0.)
        self.assertEqual(frame.iloc[-1].quantity,0.)
        self.assertAlmostEqual(np.prod(1+r)-1,stats['net_return'])
        self.assertGreater(stats['cost_dollars'],0.)


if __name__=='__main__': unittest.main()
