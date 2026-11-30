import unittest
import numpy as np
import pandas as pd
from run import predict,validate_funding_intervals
from experiment import ridge,features,simulate


class TransferTests(unittest.TestCase):
    def test_only_documented_funding_transition_is_allowed(self):
        ix=pd.DatetimeIndex(['2022-11-10T00:00Z','2022-11-10T04:00Z','2022-11-10T06:00Z'])
        self.assertEqual(len(validate_funding_intervals('SOLUSDT',ix,[4,2,2])),1)
        with self.assertRaises(ValueError):validate_funding_intervals('ETHUSDT',ix,[4,2,2])
        with self.assertRaises(ValueError):validate_funding_intervals('SOLUSDT',ix+pd.Timedelta(days=1),[4,2,2])
        with self.assertRaises(ValueError):validate_funding_intervals('SOLUSDT',ix,[4,2,4])

    def market(self):
        ix=pd.date_range('2022-01-01',periods=9000,freq='h',tz='UTC')
        rng=np.random.default_rng(56);price=100*np.exp(np.cumsum(rng.normal(0,.001,len(ix))))
        p=pd.DataFrame({'open':price,'close':price,'volume':100.,'taker_buy_volume':rng.uniform(10,90,len(ix))},index=ix)
        return p,p.copy(),pd.Series(.00001,index=ix)

    def test_ridge_matches_frozen_original_algorithm(self):
        p,m,f=self.market();x,g=features(p,m,f);y=m.open.shift(-4)/m.open-1
        a,_=predict(x,y,g['A2_flow'],prediction_start=pd.Timestamp('2023-01-01',tz='UTC'))
        b,_=ridge(x,y,g['A2_flow'],4)
        np.testing.assert_allclose(a,b,rtol=0,atol=0,equal_nan=True)

    def test_base_asset_units_do_not_change_returns(self):
        p,m,f=self.market();p=p.iloc[-49:];m=m.iloc[-49:]
        x=pd.DataFrame({'fund':.00001,'rv168':.01,'ret24':.01},index=p.index)
        forecast=pd.DataFrame({'equal':.01},index=p.index[p.index.hour%4==0])
        rates=pd.Series(0.,index=p.index);rates.iloc[::8]=.0001
        a,_,_,_=simulate(p,m,x,rates,forecast,'equal',4,p.index[0],p.index[-1],6)
        p2=p.copy();m2=m.copy();p2[['open','close']]*=17;m2[['open','close']]*=17
        b,_,_,_=simulate(p2,m2,x,rates,forecast,'equal',4,p.index[0],p.index[-1],6)
        for k in ('net_return','max_drawdown','cost_dollars','funding_dollars'):
            self.assertAlmostEqual(a[k],b[k],places=8)


if __name__=='__main__':unittest.main()
