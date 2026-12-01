"""Frozen equal-forecast transfer study. Independent asset sleeves, not a portfolio."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
import time
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from experiment import features,simulate
from core import summarize_equity
sys.path.insert(0,str(ROOT))
from download import RAW,read_bars,read_archive
from statistics_utils import daily_returns,joint_intervals,return_metrics

CONFIG=json.loads((ROOT/'protocol.json').read_text())
OUT=ROOT/'results';ART=ROOT/'artifacts'
START=pd.Timestamp(CONFIG['prediction_start'],tz='UTC')
END=pd.Timestamp(CONFIG['evaluation_end'])
MODELS=['cash','long_0_5','A0_price','A1_funding','A2_flow','equal']


def validate_funding_intervals(symbol,canonical,intervals):
    """Reject gaps, except the individually documented SOL cadence transition."""
    intervals=np.asarray(intervals,dtype=float)
    gaps=np.diff(canonical.asi8)/3.6e12
    exceptions=[]
    for j in np.flatnonzero(~np.isclose(gaps,intervals[1:]))+1:
        allowed=(symbol=='SOLUSDT' and canonical[j]==pd.Timestamp('2022-11-10T04:00:00Z')
                 and gaps[j-1]==4 and intervals[j-1]==4 and intervals[j]==2
                 and j<len(intervals)-1 and gaps[j]==2 and intervals[j+1]==2)
        if not allowed:raise ValueError(f'Unexplained funding gap at {canonical[j]}')
        exceptions.append(dict(timestamp=str(canonical[j]),elapsed_hours=4,reported_interval_hours=2,
                               note='Documented 4h-to-2h transition; preserve actual events and archive values'))
    return exceptions


def load_market(symbol):
    manifest=json.loads((OUT/'data_manifest.json').read_text())
    if manifest['errors']:raise ValueError('Incomplete data acquisition')
    files=[r for r in manifest['items'] if r['symbol']==symbol]
    expected=3*len(pd.date_range(CONFIG['training_data_start'][symbol],CONFIG['archive_end_exclusive'],freq='MS',inclusive='left'))
    if sum(r.get('role')!='official_daily_gap_repair' for r in files)!=expected:
        raise ValueError('Missing monthly archive in manifest')
    for r in files:
        if hashlib.sha256((RAW/r['file']).read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Input changed after checksum verification')
    idx=pd.date_range(CONFIG['training_data_start'][symbol],CONFIG['archive_end_exclusive'],freq='h',tz='UTC',inclusive='left')
    p=read_bars(symbol,'klines');m=read_bars(symbol,'markPriceKlines')
    for name,d in [('trade',p),('mark',m)]:
        if len(idx.difference(d.index)):raise ValueError(f'{symbol} {name}: missing hours')
        z=d.reindex(idx)[['open','high','low','close']]
        if not np.isfinite(z).all().all() or (z<=0).any().any():raise ValueError('Invalid prices')
        if ((z.high<z[['open','close','low']].max(axis=1))|(z.low>z[['open','close','high']].min(axis=1))).any():
            raise ValueError('Inconsistent OHLC')
    p=p.reindex(idx);m=m.reindex(idx)
    if ((p.taker_buy_volume<0)|(p.taker_buy_volume>p.volume+1e-6)|~np.isfinite(p.volume)|~np.isfinite(p.taker_buy_volume)).any():
        raise ValueError('Invalid taker volumes')
    funding=pd.concat([read_archive(path,['calc_time','funding_interval_hours','last_funding_rate'])
                       for path in sorted(RAW.glob(f'{symbol}-fundingRate-*.zip'))],ignore_index=True)
    funding.index=pd.to_datetime(funding.calc_time,unit='ms',utc=True)
    funding=funding.sort_index();canonical=funding.index.round('h')
    jitter=abs((funding.index-canonical).total_seconds())
    if canonical.duplicated().any() or max(jitter)>60 or (funding.funding_interval_hours<=0).any() or not np.isfinite(funding[['funding_interval_hours','last_funding_rate']]).all().all():
        raise ValueError('Ambiguous funding timestamps or intervals')
    exceptions=validate_funding_intervals(symbol,canonical,funding.funding_interval_hours)
    known=(funding.last_funding_rate/funding.funding_interval_hours).reindex(idx,method='ffill')
    settled=pd.Series(funding.last_funding_rate.to_numpy(),index=canonical).reindex(idx,fill_value=0.)
    quality=dict(symbol=symbol,hours=len(idx),first=str(idx[0]),last=str(idx[-1]),
        missing_hours=0,funding_events=len(funding),funding_max_jitter_seconds=float(max(jitter)),
        funding_interval_hours=sorted(funding.funding_interval_hours.unique().tolist()),
        funding_interval_exceptions=exceptions,
        daily_repair_files=sum(r.get('role')=='official_daily_gap_repair' for r in files),
        max_mark_trade_basis=float((m.open/p.open-1).abs().max()))
    return p,m,known,settled,quality


def predict(x,y,cols,h=4,prediction_start=START,training_start=None):
    """The original Ridge calculation, with explicit evaluation/history starts."""
    pred=pd.Series(np.nan,index=x.index);common=x.notna().all(axis=1);audit=[]
    for month in pd.date_range(prediction_start,x.index[-1],freq='MS'):
        tr=common&y.notna()&(x.index+pd.Timedelta(hours=h)<month)
        if training_start is not None:tr &= x.index>=training_start
        te=common&(x.index>=month)&(x.index<month+pd.offsets.MonthBegin(1))
        if tr.sum()<5000 or not te.any():continue
        a=x.loc[tr,cols].to_numpy();b=x.loc[te,cols].to_numpy()
        mu,sd=a.mean(0),a.std(0)+1e-12
        a=np.clip((a-mu)/sd,-5,5);b=np.clip((b-mu)/sd,-5,5)
        center=a.mean(0);a-=center;b-=center
        target=y.loc[tr].to_numpy();intercept=target.mean()
        coef=np.linalg.solve(a.T@a+100*np.eye(len(cols)),a.T@(target-intercept))
        pred.loc[te]=b@coef+intercept
        latest=x.index[tr][-1]+pd.Timedelta(hours=h)
        assert latest<month
        audit.append(dict(month=str(month),latest_label_maturity=str(latest),training_rows=int(tr.sum())))
    return pred,audit


def periods():
    result=[('full','full',START,END,False)]
    for kind,freq in [('year','YS'),('quarter','QS'),('month','MS')]:
        bounds=pd.date_range(START,END+pd.Timedelta(days=366),freq=freq)
        for left,right in zip(bounds[:-1],bounds[1:]):
            if left>=END:break
            result.append((kind,left.strftime('%Y-%m-%d'),left,min(right,END),right>END))
    for right in pd.date_range(START+pd.DateOffset(years=1),END,freq='MS'):
        result.append(('rolling12',right.strftime('%Y-%m-%d'),right-pd.DateOffset(years=1),right,False))
    result.append(('trigger','2026-04-to-10',pd.Timestamp('2026-04-01',tz='UTC'),END,False))
    return result


def make_predictions(p,m,known,variant):
    if variant=='transition_elapsed_interval':
        # The jittered 04:00 record first becomes known at 05:00, superseded at
        # 06:00. Only this one hourly feature observation uses elapsed 4h.
        known=known.copy()
        known.loc[pd.Timestamp('2022-11-10T05:00:00Z')]*=.5
    x,groups=features(p,m,known)
    train_start=None
    if variant=='delay_plus_1h':x=x.shift(1)
    if variant=='shared_history_2021':train_start=pd.Timestamp('2021-01-01',tz='UTC')
    y=m.open.shift(-4)/m.open-1
    pred=pd.DataFrame(index=x.index);audits=[]
    for model in ['A0_price','A1_funding','A2_flow']:
        pred[model],a=predict(x,y,groups[model],training_start=train_start)
        audits.extend(dict(model=model,variant=variant,**row) for row in a)
    pred['equal']=pred.mean(axis=1,skipna=False)
    return x,y,pred.loc[pred.index.hour%4==0],audits,groups


def diagnose(symbol,variant,model,stats,returns,frame,mark):
    d=daily_returns(returns)
    largest=d.nlargest(5);deleted=d.copy();deleted.loc[largest.index]=0.
    daily_mark=mark.open.loc[mark.index.hour==0].pct_change(fill_method=None)
    daily_mark.index=daily_mark.index-pd.Timedelta(days=1)
    market=daily_mark.reindex(d.index)
    if market.isna().any():raise ValueError('Incomplete beta diagnostic dates')
    beta=np.linalg.lstsq(np.column_stack([np.ones(len(d)),market.values]),d.values,rcond=None)[0]
    return dict(symbol=symbol,variant=variant,model=model,
        mean_signed_weight=float(frame.weight.mean()),mean_abs_weight=float(frame.weight.abs().mean()),
        fraction_long=float((frame.weight>1e-8).mean()),fraction_short=float((frame.weight<-1e-8).mean()),
        fraction_flat=float((frame.weight.abs()<=1e-8).mean()),positive_days=int((d>0).sum()),days=len(d),
        net_return_without_best5_days=float(np.prod(1+deleted)-1),
        best5_log_return_contribution=float(np.log1p(largest).sum()),total_log_return=float(np.log1p(d).sum()),
        descriptive_market_beta=float(beta[1]),descriptive_annual_intercept=float(beta[0]*365),
        funding_dollars=stats['funding_dollars'],cost_dollars=stats['cost_dollars'],price_pnl_dollars=stats['price_pnl_dollars'])


def run(stage):
    started=time.time();OUT.mkdir(exist_ok=True);ART.mkdir(exist_ok=True)
    variants=['primary'] if stage=='primary' else ['cost_12bp','delay_plus_1h','shared_history_2021','transition_elapsed_interval']
    full=[];period_rows=[];forecasts=[];fits=[];qualities=[];diagnostics=[];fresh=[]
    reproduction={};mutation={}
    for symbol in CONFIG['symbols']:
        p,m,known,settled,quality=load_market(symbol);qualities.append(quality)
        for variant in variants:
            if variant=='transition_elapsed_interval' and symbol!='SOLUSDT':continue
            source_variant='primary' if variant=='cost_12bp' else variant
            x,y,pred,audit,groups=make_predictions(p,m,known,source_variant)
            fits.extend(dict(symbol=symbol,**row) for row in audit)
            pred.join(y.rename('target')).to_parquet(ART/f'{symbol}_{variant}_forecasts.parquet')
            if stage=='primary':
                cutoff=pd.Timestamp('2025-06-01',tz='UTC');pp=p.copy();mm=m.copy();kk=known.copy()
                pp.loc[cutoff:,'close']*=2;pp.loc[cutoff:,'taker_buy_volume']*=.1
                mm.loc[cutoff:,'close']*=3;kk.loc[cutoff:]+=.1
                xm,_=features(pp,mm,kk);ym=y.copy();ym.loc[cutoff:]*=30
                np.testing.assert_allclose(x.loc[x.index<cutoff],xm.loc[xm.index<cutoff],equal_nan=True)
                pm,_=predict(xm,ym,groups['A2_flow'])
                ix=pred.index[pred.index<cutoff]
                np.testing.assert_allclose(pred.loc[ix,'A2_flow'],pm.loc[ix],equal_nan=True)
                mutation[symbol]='feature and forecast mutation passed'
                ref=ROOT.parent/'artifacts/predictions_4h.parquet'
                if symbol=='BTCUSDT' and ref.exists():
                    old=pd.read_parquet(ref);ix=pred.index.intersection(old.index)
                    ix=ix[ix>=pd.Timestamp('2023-01-01',tz='UTC')]
                    for name in ['A0_price','A1_funding','A2_flow','equal']:
                        np.testing.assert_allclose(pred.loc[ix,name],old.loc[ix,name],equal_nan=True,rtol=0,atol=1e-14)
                    reproduction['btc_saved_forecasts']='Exact within 1e-14 from 2023 onward'
            cost=12 if variant=='cost_12bp' else 6
            models=MODELS if variant in ('primary','cost_12bp') else ['A0_price','equal']
            for model in models:
                stats,r,frame,fills=simulate(p,m,x,settled,pred,model,4,START,END,cost)
                full.append(dict(symbol=symbol,variant=variant,model=model,cost_bps=cost,**stats))
                frame.to_parquet(ART/f'{symbol}_{variant}_{model}_equity.parquet')
                r.rename('return').to_frame().to_parquet(ART/f'{symbol}_{variant}_{model}_returns.parquet')
                if model=='equal':fills.to_parquet(ART/f'{symbol}_{variant}_{model}_fills.parquet')
                for kind,label,left,right,partial in periods():
                    if variant!='primary' and kind not in ('full','year','trigger'):continue
                    z=r[(r.index>left)&(r.index<=right)]
                    period_rows.append(dict(symbol=symbol,variant=variant,model=model,kind=kind,label=label,
                        start=str(left),end=str(right),partial=partial,**return_metrics(z)))
                if model in ('equal','A0_price','long_0_5'):
                    diagnostics.append(diagnose(symbol,variant,model,stats,r,frame,m))
            if stage=='primary':
                for kind,label,left,right,partial in periods():
                    if kind not in ('full','year','trigger'):continue
                    ids=pd.date_range(left,right,freq='4h',inclusive='left')
                    z=pred.reindex(ids);target=y.reindex(ids);ok=z.notna().all(axis=1)&target.notna()
                    for name in pred:
                        forecasts.append(dict(symbol=symbol,kind=kind,label=label,model=name,
                            n=int(ok.sum()),missing=int((~ok).sum()),mse=float(np.mean((z.loc[ok,name]-target[ok])**2)),
                            mse_skill_vs_zero=float(1-np.mean((z.loc[ok,name]-target[ok])**2)/np.mean(target[ok]**2)),
                            ic=float(z.loc[ok,name].corr(target[ok]))))
                fresh_periods=[(label,left,right,partial) for kind,label,left,right,partial in periods() if kind in ('year','trigger')]
                fresh_periods.append(('2026-Q1',pd.Timestamp('2026-01-01',tz='UTC'),pd.Timestamp('2026-04-01',tz='UTC'),False))
                for label,left,right,partial in fresh_periods:
                    for model in ['equal','A0_price','long_0_5']:
                        stats,r,frame,_=simulate(p,m,x,settled,pred,model,4,left,right,6)
                        fresh.append(dict(symbol=symbol,model=model,label=label,partial=partial,**stats))
                        if symbol=='BTCUSDT' and label=='2026-04-to-10' and model=='equal':
                            old=pd.read_csv(ROOT.parent/'results/financial_metrics.csv')
                            row=old.query("horizon==4 and cost_bps==6 and period=='uninspected_extension' and model=='equal'").iloc[0]
                            for metric in ['net_return','max_drawdown','cost_dollars']:
                                np.testing.assert_allclose(stats[metric],row[metric],rtol=0,atol=1e-8)
                            reproduction['btc_trigger_net_return']=stats['net_return']
                            reproduction['btc_trigger_original_net_return']=float(row.net_return)
                            reproduction['btc_trigger_ledger_metrics']='matched within 1e-8'
            else:
                if variant=='cost_12bp':
                    base=pd.read_parquet(ART/f'{symbol}_primary_equal_equity.parquet')
                    priced=base.copy();priced.equity=base.equity-base.cost.cumsum();priced.cost=base.cost*2
                    if (priced.equity<=0).any():
                        full.append(dict(symbol=symbol,variant='fixed_quantities_12bp',model='equal',cost_bps=12,
                                         status='insolvent_counterfactual',net_return=float(priced.equity.iloc[-1]/10000-1)))
                    else:
                        metrics,_=summarize_equity(priced,10000.)
                        metrics['max_abs_weight']=float((base.weight*base.equity/priced.equity).abs().max())
                        full.append(dict(symbol=symbol,variant='fixed_quantities_12bp',model='equal',cost_bps=12,
                            status='diagnostic_same_quantities_not_reoptimized',cost_dollars=float(priced.cost.sum()),**metrics))
            print(f'{stage}: {symbol} {variant} complete',flush=True)
    for name,rows in [('full_metrics',full),('forecast_metrics',forecasts),('fit_audit',fits),
                      ('diagnostics',diagnostics),('fresh_start_metrics',fresh)]:
        if rows:pd.DataFrame(rows).to_csv(OUT/f'{stage}_{name}.csv',index=False)
    for symbol in CONFIG['symbols']:
        z=pd.DataFrame(period_rows);z[z.symbol==symbol].to_csv(OUT/f'{stage}_periods_{symbol}.csv',index=False)
    (OUT/f'{stage}_data_quality.json').write_text(json.dumps(qualities,indent=2))
    if stage=='primary':
        columns={}
        for symbol in ('ETHUSDT','SOLUSDT'):
            eq=daily_returns(pd.read_parquet(ART/f'{symbol}_primary_equal_returns.parquet')['return'])
            a0=daily_returns(pd.read_parquet(ART/f'{symbol}_primary_A0_price_returns.parquet')['return'])
            columns[f'{symbol}_equal_vs_cash']=eq
            columns[f'{symbol}_equal_vs_A0']=eq-a0
        aligned=pd.DataFrame(columns)
        intervals=pd.concat([joint_intervals(aligned,block_days=d) for d in [7,1,14]],ignore_index=True)
        intervals.to_csv(OUT/'primary_joint_intervals.csv',index=False)
        aligned.to_parquet(ART/'primary_daily_contrasts.parquet')
    hashes={}
    for path in [Path(__file__),ROOT/'statistics_utils.py',ROOT/'download.py',ROOT.parent/'experiment.py',ROOT.parent/'core.py',ROOT.parent/'acquire.py']:
        hashes[str(path.relative_to(ROOT.parent))]=hashlib.sha256(path.read_bytes()).hexdigest()
    (OUT/f'{stage}_run_manifest.json').write_text(json.dumps(dict(
        protocol_sha256=hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest(),source_hashes=hashes,
        python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,runtime_seconds=time.time()-started,
        original_btc_reproduction=reproduction,future_mutation=mutation,
        continuous_positions=True,primary_inference='Shared date-block bootstrap, four contrasts, Bonferroni intervals',
        interpretation='Post-selection historical transfer. BTC/ETH/SOL are correlated; no prospective or independent-market claim.'),indent=2))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['primary','sensitivity'],required=True)
    run(ap.parse_args().stage)
