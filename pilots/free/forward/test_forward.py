import copy
from dataclasses import asdict
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import pandas as pd

from audit import Store,digest
from market import PublicFeed,FeedError,collect_history
from model import fit_month,forecast,frame
from paper import Ledger,initialize,record_prediction,apply_observation,mark_missed,tick,check_lock
from experiment import ridge

ROOT=Path(__file__).resolve().parent


class ForwardTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.store=Store(Path(self.temp.name)/'paper.sqlite');self.addCleanup(self.store.close)
        self.config=json.loads((ROOT/'protocol.json').read_text());self.config['symbols']=['BTCUSDT']
        self.start=pd.Timestamp(self.config['start_utc']);self.now=self.start+pd.Timedelta(seconds=60)
        with patch('paper.check_lock',return_value={'source_sha256':{}}):
            initialize(self.store,self.config,{},dict(symbols={}),lambda:str(self.start-pd.Timedelta(hours=1)))

    def prediction(self,slot=None):
        slot=self.start if slot is None else slot
        bundle={'BTCUSDT':dict(forecasts=dict(A0_price=.002,A1_funding=.003,A2_flow=.004,equal=.003),
            funding_hourly=.00001,variance_4h=.0001,fit_hash='test-fixture',input_hash='fixture')}
        return record_prediction(self.store,slot,bundle,lambda:str(slot+pd.Timedelta(seconds=55)))

    def quotes(self,when=None):
        when=self.now if when is None else when
        return {'BTCUSDT':dict(symbol='BTCUSDT',bid=99.,ask=101.,mid=100.,mark=100.,
                               quote_time=str(when),mark_time=str(when),received_at=str(when))}

    @staticmethod
    def funding(times=(),rates=(),marks=()):
        return {'BTCUSDT':pd.DataFrame(dict(last_funding_rate=list(rates),settlement_mark=list(marks)),
                                       index=pd.DatetimeIndex(times,tz='UTC'))}

    def execute(self,prediction,quotes=None,funding=None,now=None):
        return apply_observation(self.store,self.config,quotes or self.quotes(),funding or self.funding(),prediction,
                                 clock=lambda:str(now or self.now))

    def test_prediction_is_durable_before_fill_and_restart_is_idempotent(self):
        p=self.prediction();self.assertEqual(len(self.store.events('trade')),0)
        reopened=Store(self.store.path)
        self.assertEqual(reopened.get(p['event_id'])['hash'],p['hash']);reopened.close()
        self.assertTrue(self.execute(p));count=len(self.store.events())
        self.assertFalse(self.execute(p));self.assertEqual(len(self.store.events()),count)
        self.assertEqual(len(self.store.events('decision')),1)
        for trade in self.store.events('trade'):
            self.assertGreater(trade['seq'],p['seq']);self.assertEqual(trade['payload']['prediction_hash'],p['hash'])

    def test_hash_chain_and_conflicting_duplicate_detect_corruption(self):
        self.prediction();self.store.verify()
        with self.assertRaises(ValueError):
            with self.store.transaction():self.store.append('initialize','initialize',{'changed':True})
        self.store.db.execute("UPDATE events SET payload='{}' WHERE event_id='initialize'")
        with self.assertRaises(AssertionError):self.store.verify()

    def test_sql_transaction_rolls_back_partial_events(self):
        n=len(self.store.events())
        with self.assertRaises(RuntimeError):
            with self.store.transaction():
                self.store.append('temporary','test',{})
                raise RuntimeError('Simulated crash')
        self.assertEqual(len(self.store.events()),n)

    def test_stale_pre_prediction_and_expired_quotes_cannot_fill(self):
        p=self.prediction()
        with self.assertRaises(FeedError):self.execute(p,self.quotes(self.start+pd.Timedelta(seconds=50)))
        with self.assertRaises(FeedError):self.execute(p,self.quotes(self.start+pd.Timedelta(seconds=301)),now=self.start+pd.Timedelta(seconds=301))
        self.assertEqual(len(self.store.events('trade')),0)

    def test_missed_slot_is_never_backfilled(self):
        mark_missed(self.store,self.config,self.start+pd.Timedelta(minutes=6))
        p=self.prediction();self.assertFalse(self.execute(p))
        self.assertEqual(self.store.events('decision')[0]['payload']['status'],'missed')

    def test_realized_funding_uses_held_quantity_once(self):
        p=self.prediction();self.execute(p)
        before=self.store.account('BTCUSDT/equal');q=before['ledger']['quantity']
        t=self.start+pd.Timedelta(hours=8);p2=self.prediction(t);f=self.funding([t],[.001],[110.])
        quotes=self.quotes(t+pd.Timedelta(seconds=60));quotes['BTCUSDT'].update(mark=110.,mid=110.,bid=109.,ask=111.)
        self.execute(p2,quotes,f,t+pd.Timedelta(seconds=60))
        fund=[r for r in self.store.events('funding') if r['payload']['account']=='BTCUSDT/equal']
        self.assertEqual(len(fund),1);self.assertAlmostEqual(fund[0]['payload']['cashflow'],-q*110*.001)
        after=self.store.account('BTCUSDT/equal')['ledger']
        self.assertAlmostEqual(after['equity'],after['initial']+after['price_pnl']+after['funding_pnl']-after['costs'])
        self.assertFalse(self.execute(p2,quotes,f,t+pd.Timedelta(seconds=60)))

    def test_error_keeps_existing_inventory_without_fake_flatten(self):
        self.execute(self.prediction());before=self.store.account('BTCUSDT/equal')
        t=self.start+pd.Timedelta(hours=4);p=self.prediction(t)
        broken=self.quotes(t+pd.Timedelta(seconds=60));broken['BTCUSDT']['mark']=-10.
        with self.assertRaises(ValueError):self.execute(p,broken,now=t+pd.Timedelta(seconds=60))
        self.assertEqual(self.store.account('BTCUSDT/equal'),before)

    def test_blocked_live_feed_makes_no_prediction_or_fill(self):
        class Blocked:
            def check_clock(self,*args):raise FeedError('HTTP 451',451)
        with patch('paper.check_lock',return_value={}):
            with self.assertRaises(FeedError):tick(self.store,self.config,{},dict(symbols={}),Blocked(),lambda:str(self.now))
        self.assertEqual(len(self.store.events('prediction')),0);self.assertEqual(len(self.store.events('trade')),0)

    def test_private_endpoint_never_reaches_network(self):
        feed=PublicFeed(self.store,self.temp.name)
        with patch.object(feed.opener,'open') as network:
            with self.assertRaises(ValueError):feed.get('/fapi/v1/order',symbol='BTCUSDT')
            network.assert_not_called()

    def test_source_lock_refuses_model_changes(self):
        path=Path(self.temp.name)/'source_lock.json';path.write_text(json.dumps({'source_sha256':{'model':'old'}}))
        with patch('paper.ROOT',Path(self.temp.name)),patch('paper.source_hashes',return_value={'model':'changed'}):
            with self.assertRaises(ValueError):check_lock()

    def test_saved_fit_matches_historical_ridge_exactly(self):
        ix=pd.date_range('2022-01-01',periods=9100,freq='h',tz='UTC');rng=np.random.default_rng(12)
        prices=100*np.exp(rng.normal(0,.001,len(ix)).cumsum())
        p=pd.DataFrame(dict(open=prices,close=prices,volume=100.,taker_buy_volume=rng.uniform(10,90,len(ix))),index=ix)
        funding=pd.DataFrame(dict(last_funding_rate=.0001,funding_interval_hours=8.),index=ix[::8])
        x,y,groups=frame(p,p.copy(),funding,ix[-1]);month=pd.Timestamp('2023-01-01',tz='UTC')
        fitted=fit_month(x,y,groups,month,self.config['model'])
        expected,_=ridge(x,y,groups['A2_flow'],4)
        for t in ix[ix>=month][::31]:
            self.assertAlmostEqual(forecast(fitted,x.loc[t])['A2_flow'],expected.loc[t],places=14)
        changed=y.copy();changed.loc[month:]*=100
        self.assertEqual(fitted,fit_month(x,changed,groups,month,self.config['model']))

    def test_unclosed_candle_and_missing_hour_are_rejected(self):
        t=self.start-pd.Timedelta(hours=2)
        bars=pd.DataFrame(dict(open=[100.],high=[100.],low=[100.],close=[100.],volume=[10.],taker_buy_volume=[5.]),index=[t])
        f=pd.DataFrame(dict(last_funding_rate=[.0001],funding_interval_hours=[8.]),index=[self.start-pd.Timedelta(hours=8)])
        class Fake:
            clock=staticmethod(lambda:str(t+pd.Timedelta(hours=2,seconds=60)))
            def get(self,path,**kwargs):
                ts=int((t+pd.Timedelta(hours=1)).timestamp()*1000)
                return [[ts,100,100,100,100,10,ts+7_200_000,0,1,5,0,0]],self.clock()
        with self.assertRaises(FeedError):collect_history(Fake(),self.store,(bars,bars.copy(),f),'BTCUSDT',t+pd.Timedelta(hours=2),8)
        with self.assertRaises(FeedError):collect_history(Fake(),self.store,(bars,bars.copy(),f),'BTCUSDT',t+pd.Timedelta(hours=2),4)

    def test_complete_tick_fits_commits_and_fills_with_public_schema_fixture(self):
        config=copy.deepcopy(self.config);config['start_utc']='2023-01-01T00:00:00Z';config['end_utc']='2023-07-01T00:00:00Z'
        slot=pd.Timestamp(config['start_utc']);clock_value=[slot+pd.Timedelta(seconds=60)]
        ix=pd.date_range(pd.Timestamp('2022-01-01',tz='UTC'),slot,freq='h',inclusive='left')
        prices=100*np.exp(.00001*np.arange(len(ix))+np.sin(np.arange(len(ix))*.1)*.001)
        p=pd.DataFrame(dict(open=prices,high=prices,low=prices,close=prices,volume=100.,taker_buy_volume=60.),index=ix)
        f=pd.DataFrame(dict(last_funding_rate=.0001,funding_interval_hours=8.),index=ix[::8])
        seed={'BTCUSDT':(p,p[['open','high','low','close']],f)};manifest={'symbols':{}}
        store=Store(Path(self.temp.name)/'complete.sqlite');self.addCleanup(store.close)
        class CompleteFeed:
            clock=staticmethod(lambda:str(clock_value[0]))
            def check_clock(self,*args):return clock_value[0]
            def get(self,path,**kwargs):
                if path.endswith('fundingInfo'):return [],self.clock()
                if path.endswith('fundingRate'):
                    t=int(slot.timestamp()*1000)
                    return ([dict(symbol='BTCUSDT',fundingTime=t,fundingRate='.0001',markPrice='110')]
                            if kwargs['startTime']<=t else []),self.clock()
                raise AssertionError('Unexpected endpoint '+path)
            def quote(self,symbol,after,max_age):
                return dict(symbol=symbol,bid=109.,ask=111.,mid=110.,mark=110.,quote_time=self.clock(),mark_time=self.clock(),received_at=self.clock())
        with patch('paper.check_lock',return_value={'source_sha256':{}}):
            initialize(store,config,seed,manifest,lambda:str(slot-pd.Timedelta(hours=1)))
            self.assertEqual(tick(store,config,seed,manifest,CompleteFeed(),CompleteFeed.clock),'decision_completed')
            prediction=store.events('prediction')[0]
            self.assertEqual(prediction['payload']['assets']['BTCUSDT']['latest_feature_bar_open'],str(slot-pd.Timedelta(hours=2)))
            fills=len(store.events('trade'));self.assertGreater(fills,0)
            clock_value[0]+=pd.Timedelta(seconds=1)
            self.assertEqual(tick(store,config,seed,manifest,CompleteFeed(),CompleteFeed.clock),'marked_without_decision')
            self.assertEqual(len(store.events('trade')),fills)
            self.assertEqual(len(store.events('prediction')),1)
            self.assertEqual(len(store.events('fit')),2)  # December initialization, January scheduled refit.
            store.verify()


if __name__=='__main__':unittest.main()
