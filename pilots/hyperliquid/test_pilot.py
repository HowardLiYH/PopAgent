"""Deterministic fixtures are temporary and cannot appear in live exports."""
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
import pandas as pd
from data import Store, Info, HOUR, flow_hours, funding_pages, ingest_trade, sha, validate_candle
from diagnostic import features, fit, inputs, predict, walk_forward
from ledger import PaperLedger


def candle(t=0,n=2,v='3'):
    return {'t':t,'T':t+HOUR-1,'s':'BTC','i':'1h','o':'100','h':'102','l':'99','c':'101','v':v,'n':n}


def trade(t=1000,tid=1,side='B',sz='1'):
    return {'coin':'BTC','time':t,'tid':tid,'side':side,'sz':sz,'px':'100','hash':'fixture'}


class DataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.store=Store(self.temp.name)
    def tearDown(self):
        self.store.close(); self.temp.cleanup()

    def test_dedup_and_conflicting_record(self):
        with self.store.transaction():
            self.assertTrue(ingest_trade(self.store,trade()))
            self.assertFalse(ingest_trade(self.store,trade()))
        with self.assertRaises(ValueError), self.store.transaction():
            ingest_trade(self.store,trade(sz='2'))

    def test_transaction_rollback(self):
        with self.assertRaises(RuntimeError), self.store.transaction():
            ingest_trade(self.store,trade()); self.store.event('fixture',{})
            raise RuntimeError('crash')
        self.assertEqual(self.store.checkpoint()['records'],0)
        self.assertEqual(self.store.checkpoint()['events'],0)

    def test_tamper_detection(self):
        with self.store.transaction():
            ingest_trade(self.store,trade()); self.store.event('fixture',{'ok':True})
        self.store.checkpoint(full=True)
        self.store.db.execute("UPDATE records SET payload='{}'")
        with self.assertRaises(ValueError): self.store.checkpoint(full=True)

    def test_event_chain_corruption(self):
        with self.store.transaction(): self.store.event('fixture',{'ok':True})
        self.store.db.execute("UPDATE events SET previous='broken'")
        with self.assertRaises(ValueError): self.store.checkpoint()

    def test_flow_reconciliation_rejects_partial_hour(self):
        with self.store.transaction():
            self.store.record('candle','BTC',0,0,candle())
            ingest_trade(self.store,trade())
        self.assertFalse(flow_hours(self.store,'BTC')[0]['volume_count_reconciled'])
        with self.store.transaction(): ingest_trade(self.store,trade(t=2000,tid=2,side='A',sz='2'))
        row=flow_hours(self.store,'BTC')[0]
        self.assertTrue(row['volume_count_reconciled']); self.assertEqual(row['buy_volume_candidate'],1)

    def test_candle_gate(self):
        self.assertTrue(validate_candle(candle(),'BTC',HOUR))
        self.assertFalse(validate_candle(candle(),'BTC',HOUR-1))
        bad=candle();bad['h']='99'
        with self.assertRaises(ValueError): validate_candle(bad,'BTC',HOUR)

    def test_pagination_does_not_stop_at_short_page(self):
        class API:
            def __init__(self): self.starts=[]
            def post(self,b):
                self.starts.append(b['startTime'])
                return {0:[{'time':1},{'time':2}],3:[{'time':3}],4:[]}[b['startTime']]
        api=API(); rows=funding_pages(api,'BTC',0,10)
        self.assertEqual(len(rows),3);self.assertEqual(api.starts,[0,3,4])

    def test_pagination_rejects_nonadvancing_response(self):
        class API:
            def post(self,b): return [{'time':0}]
        with self.assertRaises(ValueError):funding_pages(API(),'BTC',0,10)

    def test_orders_rejected_before_network(self):
        with self.assertRaises(ValueError):Info(self.store).post({'type':'order'})

    def test_funding_uses_actual_availability_and_rejects_stale_rate(self):
        with self.store.transaction():
            for i in range(4):self.store.record('candle','BTC',i*HOUR,i*HOUR,candle(i*HOUR))
            self.store.record('funding','BTC',1,1,{'time':1,'coin':'BTC','fundingRate':'.001'})
        _,f=inputs(self.store,'BTC',4*HOUR)
        self.assertTrue(np.isnan(f.iloc[0]));self.assertEqual(f.iloc[1],.001)
        self.assertTrue(np.isnan(f.iloc[2]))


class ModelTests(unittest.TestCase):
    def setUp(self):
        idx=pd.date_range('2025-01-01',periods=24*180,freq='h',tz='UTC')
        rng=np.random.default_rng(4); px=np.exp(4+np.cumsum(rng.normal(0,.002,len(idx))))
        self.p=pd.DataFrame({'open':px,'close':px*1.0001,'volume':rng.uniform(1,5,len(idx))},index=idx)
        self.f=pd.Series(rng.normal(0,.00001,len(idx)),index=idx)

    def test_future_mutation_cannot_change_past_features_or_predictions(self):
        settings={'minimum_training_rows':3000,'ridge_alpha':100}
        r,a=walk_forward(self.p,self.f,settings)
        cutoff=pd.Timestamp('2025-06-01',tz='UTC')
        pp=self.p.copy();ff=self.f.copy();pp.loc[cutoff:]*=3;ff.loc[cutoff:]*=20
        changed,_=walk_forward(pp,ff,settings)
        np.testing.assert_allclose(r.loc[r.index<cutoff,['A0_price','A1_funding']],changed.loc[changed.index<cutoff,['A0_price','A1_funding']],equal_nan=True)
        self.assertTrue(a)
        for row in a:self.assertLess(pd.Timestamp(row['latest_label_available']),pd.Timestamp(row['month']))

    def test_minimum_training_is_enforced(self):
        result,audit=walk_forward(self.p,self.f,{'minimum_training_rows':5000,'ridge_alpha':100})
        self.assertFalse(audit);self.assertTrue(result.A0_price.isna().all())

    def test_ridge_matches_augmented_least_squares(self):
        rng=np.random.default_rng(8);a=rng.normal(size=(100,4));a[0,0]=100;y=rng.normal(size=100)
        fitted=fit(a,y,100)
        z=np.clip((a-a.mean(0))/(a.std(0)+1e-12),-5,5);z-=z.mean(0)
        coef=np.linalg.lstsq(np.vstack([z,10*np.eye(4)]),np.r_[y-y.mean(),np.zeros(4)],rcond=None)[0]
        np.testing.assert_allclose(fitted['coef'],coef,atol=1e-12)


class LedgerTests(unittest.TestCase):
    def test_hourly_funding_uses_oracle_and_held_signed_quantity(self):
        ledger=PaperLedger(quantity=2)
        self.assertEqual(ledger.settle('hour',.001,100),-.2)
        self.assertEqual(ledger.settle('hour',.001,100),0)
        short=PaperLedger(quantity=-2);self.assertEqual(short.settle('hour',.001,100),.2)
        with self.assertRaises(ValueError):ledger.settle('hour',.001,101)

    def test_missing_oracle_fails_closed(self):
        with self.assertRaises(ValueError):PaperLedger(quantity=1).settle('hour',.001,None)

    def test_post_cost_exposure_and_cashflow_reconcile(self):
        ledger=PaperLedger()
        for i,w in enumerate([.5,-.5,.2,0]):
            before=ledger.equity(100);q=ledger.quantity
            fill=ledger.rebalance(str(i),w,99,101,100)
            self.assertAlmostEqual(ledger.quantity*100/ledger.equity(100),w)
            self.assertAlmostEqual(before-ledger.equity(100),fill['fee'])
            self.assertIsNone(ledger.rebalance(str(i),w,99,101,100))
        self.assertAlmostEqual(ledger.cash,ledger.initial-ledger.fees)


if __name__=='__main__':unittest.main()
