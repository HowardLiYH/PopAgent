"""Forward-only paper runner. No command accepts a historical decision time."""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys
import time
import uuid
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from core import Ledger,optimal_weight
sys.path.insert(0,str(ROOT))
from audit import Store,canonical,digest,process_lock,utcnow
from market import PublicFeed,FeedError,read_seed,collect_history
from model import frame,fit_month,forecast

SOURCE_FILES=['protocol.json','audit.py','model.py','market.py','bootstrap.py','paper.py',
              '../core.py','../experiment.py','../protocol.json','../equal_robustness/protocol.json',
              '../equal_robustness/run.py','../equal_robustness/download.py','../acquire.py']


def source_hashes():
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in SOURCE_FILES}


def check_lock(store=None):
    lock=json.loads((ROOT/'source_lock.json').read_text())
    if source_hashes()!=lock['source_sha256']:raise ValueError('Frozen source/protocol changed; run refused')
    if store:
        initial=store.get('initialize')
        if initial and initial['payload']['source_lock_hash']!=digest(lock):raise ValueError('Initialization/source-lock mismatch')
    return lock


def verify_receipts(store,directory):
    for event in store.events('http'):
        value=event['payload'];path=Path(directory)/'responses'/(value['body_sha256']+'.body')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=value['body_sha256']:
            raise ValueError('Missing or changed raw public response')


def initialize(store,config,seed,manifest,clock=utcnow):
    lock=check_lock(store)
    if store.get('initialize'):
        if store.get('initialize')['payload']['seed_manifest_hash']!=digest(manifest):raise ValueError('Seed manifest changed')
        return
    now=clock();start=pd.Timestamp(config['start_utc']);month=pd.Timestamp(now).floor('D').replace(day=1)
    models=[]
    for symbol,(p,m,f) in seed.items():
        x,y,groups=frame(p,m,f,max(p.index[-1],month))
        if p.index[-1]<month-pd.Timedelta(hours=1):continue
        fitted=fit_month(x,y,groups,month,config['model']);models.append((symbol,fitted))
    with store.transaction():
        store.append('initialize','initialize',dict(experiment_id=config['experiment_id'],source_lock_hash=digest(lock),
            protocol_hash=digest(config),seed_manifest_hash=digest(manifest),start_utc=str(start),end_utc=config['end_utc']),now)
        for symbol in config['symbols']:
            for model in config['accounts']:
                name=symbol+'/'+model
                store.append('initial:'+name,'account',dict(account=name,ledger=asdict(Ledger()),
                    mark_time=str(start-pd.Timedelta(nanoseconds=1)),last_funding_time=str(start-pd.Timedelta(nanoseconds=1)),
                    reason='initial_flat_paper_balance'),now)
        for symbol,fitted in models:
            store.append('fit:'+symbol+':'+str(month),'fit',dict(symbol=symbol,fit=fitted,input_hash=digest(manifest)),now)


def scheduled_slots(config,now):
    start=pd.Timestamp(config['start_utc']);end=pd.Timestamp(config['end_utc']);now=pd.Timestamp(now)
    if now<start:return pd.DatetimeIndex([],tz='UTC')
    return pd.date_range(start,min(now,end-pd.Timedelta(nanoseconds=1)),freq='4h')


def mark_missed(store,config,now):
    now=pd.Timestamp(now);missed=[]
    for slot in scheduled_slots(config,now):
        if now>slot+pd.Timedelta(seconds=config['decision_grace_seconds']) and not store.get('decision:'+str(slot)):
            missed.append(slot)
    with store.transaction():
        for slot in missed:
            store.append('decision:'+str(slot),'decision',dict(slot=str(slot),status='missed',
                reason='No completed forward decision inside the fixed grace window',symbols=config['symbols']),str(now))
    return len(missed)


def record_prediction(store,slot,bundle,clock=utcnow):
    key='prediction:'+str(slot);old=store.get(key)
    if old:return old
    with store.transaction():store.append(key,'prediction',dict(slot=str(slot),assets=bundle),clock())
    return store.get(key)


def apply_observation(store,config,quotes,funding,prediction=None,closing=False,clock=utcnow):
    """One transaction commits funding, marks, fills, states and slot completion."""
    slot=pd.Timestamp(prediction['payload']['slot']) if prediction else None
    if slot is not None and store.get('decision:'+str(slot)):return False
    now=pd.Timestamp(clock())
    if slot is not None and not slot<=now<=slot+pd.Timedelta(seconds=config['decision_grace_seconds']):
        raise FeedError('Decision expired before simulated execution')
    proposals=[];trades=[];settlements=[]
    for symbol in config['symbols']:
        q=quotes[symbol];mark_time=pd.Timestamp(q['mark_time'])
        for observed in (mark_time,pd.Timestamp(q['quote_time'])):
            if observed>now+pd.Timedelta(seconds=config['max_clock_skew_seconds']):raise FeedError('Future quote/mark')
            if (now-observed).total_seconds()>config['max_quote_age_seconds']:raise FeedError('Stale quote/mark')
            if prediction and observed<pd.Timestamp(prediction['recorded_at']):raise FeedError('Quote predates committed prediction')
        for model in config['accounts']:
            name=symbol+'/'+model;previous=store.account(name);led=Ledger(**previous['ledger'])
            if mark_time<=pd.Timestamp(previous['mark_time']):raise FeedError('Non-advancing mark time')
            watermark=pd.Timestamp(previous['last_funding_time'])
            relevant=funding[symbol][(funding[symbol].index>watermark)&(funding[symbol].index<=mark_time)]
            for timestamp,row in relevant.iterrows():
                if timestamp<=pd.Timestamp(previous['mark_time']):raise FeedError('Late funding would revise an already marked position')
                before=led.quantity;_,cashflow=led.mark_and_fund(float(row.settlement_mark),float(row.last_funding_rate))
                settlements.append(dict(account=name,time=str(timestamp),quantity=before,rate=float(row.last_funding_rate),
                                        mark=float(row.settlement_mark),cashflow=cashflow))
                watermark=timestamp
            led.mark_and_fund(q['mark'])
            if prediction or closing:
                if closing or model=='cash':target=0.
                elif model=='long_0_5':target=.5
                else:
                    inputs=prediction['payload']['assets'][symbol]
                    target=optimal_weight(inputs['forecasts'][model],inputs['funding_hourly']*4,
                        inputs['variance_4h'],led.quantity*q['mark']/led.equity,.0006,
                        risk_lambda=config['model']['risk_lambda'],cap=config['model']['target_cap'])
                before=led.quantity
                fill=led.rebalance(target,q['mid'],q['mark'],config['model']['cost_bps_per_side']/10000,
                                   cap=config['model']['target_cap'])
                if fill['notional']>0:
                    trades.append(dict(account=name,symbol=symbol,model=model,slot=str(slot) if slot is not None else None,
                        prediction_hash=prediction['hash'] if prediction else None,quote=q,target=target,
                        quantity_before=before,quantity_after=led.quantity,**fill,reason='end_close' if closing else 'scheduled_decision'))
            led.reconcile()
            proposals.append(dict(account=name,ledger=asdict(led),mark_time=str(mark_time),
                                  last_funding_time=str(watermark),reason='end_close' if closing else 'forward_observation'))
    # No successful state mutation occurs if any asset/ledger fails.
    tick=uuid.uuid4().hex
    with store.transaction():
        if slot is not None and store.get('decision:'+str(slot)):return False
        for i,item in enumerate(settlements):store.append(f'funding:{item["account"]}:{item["time"]}','funding',item,str(now))
        for i,item in enumerate(trades):store.append(f'trade:{tick}:{i}','trade',item,str(now))
        for item in proposals:store.append(f'account:{tick}:{item["account"]}','account',item,str(now))
        if slot is not None:
            store.append('decision:'+str(slot),'decision',dict(slot=str(slot),status='completed',
                prediction_hash=prediction['hash'],simulated_fills=len(trades),symbols=config['symbols']),str(now))
        if closing:store.append('end_close','end_close',dict(actual_closed_at=str(now),scheduled_end=config['end_utc']),str(now))
    return True


def tick(store,config,seed,manifest,feed,clock=utcnow):
    check_lock(store);store.verify()
    if not store.get('initialize'):raise ValueError('Initialize training seed and accounts first')
    if store.get('initialize')['payload']['seed_manifest_hash']!=digest(manifest):raise ValueError('Changed seed manifest')
    now=pd.Timestamp(clock());mark_missed(store,config,now)
    if store.get('terminal_halt'):return 'halted_ledger_requires_review'
    if store.get('end_close'):return 'completed'
    start=pd.Timestamp(config['start_utc']);end=pd.Timestamp(config['end_utc'])
    feed.check_clock(config['max_clock_skew_seconds'])
    info,_=feed.get('/fapi/v1/fundingInfo')
    intervals={x['symbol']:int(x['fundingIntervalHours']) for x in info}
    history={};cutoff=pd.Timestamp(clock()).floor('h')
    for symbol in config['symbols']:
        history[symbol]=collect_history(feed,store,seed[symbol],symbol,cutoff,intervals.get(symbol,8))
    now=pd.Timestamp(clock())
    if now<start:return 'ready_before_start'
    slot=now.floor('4h');closing=now>=end
    eligible=(not closing and slot>=start and now<=slot+pd.Timedelta(seconds=config['decision_grace_seconds'])
              and not store.get('decision:'+str(slot)))
    prediction=None
    if eligible:
        prediction=store.get('prediction:'+str(slot))
        if not prediction:
            bundle={};month=slot.floor('D').replace(day=1)
            for symbol,(p,m,f,input_hash) in history.items():
                x,y,groups=frame(p,m,f,max(p.index[-1],slot));key='fit:'+symbol+':'+str(month)
                fit=store.get(key)
                if not fit:
                    if p.index[-1]<month-pd.Timedelta(hours=1):raise FeedError('Monthly training history incomplete')
                    fitted=fit_month(x,y,groups,month,config['model'])
                    with store.transaction():store.append(key,'fit',dict(symbol=symbol,fit=fitted,input_hash=input_hash),clock())
                    fit=store.get(key)
                row=x.loc[slot];values=forecast(fit['payload']['fit'],row)
                bundle[symbol]=dict(forecasts=values,funding_hourly=float(row.fund),variance_4h=float(row.rv168**2*4),
                    fit_hash=fit['hash'],input_hash=input_hash,seed_manifest_hash=digest(manifest),
                    features=row.to_dict(),latest_feature_bar_open=str(slot-pd.Timedelta(hours=2)))
            if pd.Timestamp(clock())>slot+pd.Timedelta(seconds=config['decision_grace_seconds']):
                mark_missed(store,config,clock());return 'missed_during_preparation'
            prediction=record_prediction(store,slot,bundle,clock)
    after=prediction['recorded_at'] if prediction else clock()
    quotes={}
    for symbol in config['symbols']:
        for attempt in range(3):
            try:
                quotes[symbol]=feed.quote(symbol,after,config['max_quote_age_seconds']);break
            except FeedError:
                if attempt==2:raise
                time.sleep(1)
    # Revalidate freshness after sequential quote requests for all assets.
    now=pd.Timestamp(clock())
    for quote in quotes.values():
        if (now-pd.Timestamp(quote['mark_time'])).total_seconds()>config['max_quote_age_seconds'] or (now-pd.Timestamp(quote['quote_time'])).total_seconds()>config['max_quote_age_seconds']:
            raise FeedError('Cross-asset quote snapshot became stale')
    apply_observation(store,config,quotes,{s:v[2] for s,v in history.items()},prediction,closing,clock)
    mark_missed(store,config,clock())
    return 'closed' if closing else ('decision_completed' if prediction else 'marked_without_decision')


def export(store,config,directory,clock=utcnow):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True);audit=store.verify()
    now=clock();events=store.events();decisions=store.events('decision');predictions=store.events('prediction');trades=store.events('trade')
    accounts=[store.account(s+'/'+m) for s in config['symbols'] for m in config['accounts']] if store.get('initialize') else []
    last_run=store.events('run')[-1]['payload'] if store.events('run') else None
    due=len(scheduled_slots(config,now));completed=sum(r['payload']['status']=='completed' for r in decisions)
    summary=dict(experiment_id=config['experiment_id'],generated_at=now,start_utc=config['start_utc'],end_utc=config['end_utc'],
        source_lock_hash=digest(check_lock(store)),protocol_hash=digest(config),audit=audit,last_run=last_run,
        scheduled_decisions_so_far=due,completed_decisions=completed,missed_decisions=sum(r['payload']['status']=='missed' for r in decisions),
        coverage_fraction=completed/due if due else None,prediction_batches=len(predictions),simulated_fills=len(trades),
        accounts=accounts,provider_spend_usd=0,performance_status='No forward performance claim before coverage and accounting evaluation')
    (directory/'status.json').write_text(json.dumps(summary,indent=2)+'\n')
    # Publish bounded daily segments rather than an ever-growing Git blob.
    daily=directory/'daily';daily.mkdir(exist_ok=True)
    days={}
    for e in events:days.setdefault(str(pd.Timestamp(e['recorded_at']).date()),[]).append(e)
    for date,rows in days.items():(daily/(date+'.jsonl')).write_text(''.join(canonical(e)+'\n' for e in rows))
    pr=[]
    for e in predictions:
        for symbol,p in e['payload']['assets'].items():
            pr.append(dict(slot=e['payload']['slot'],recorded_at=e['recorded_at'],symbol=symbol,**p['forecasts'],
                           funding_hourly=p['funding_hourly'],variance_4h=p['variance_4h'],fit_hash=p['fit_hash'],prediction_hash=e['hash']))
    pd.DataFrame(pr,columns=['slot','recorded_at','symbol','A0_price','A1_funding','A2_flow','equal','funding_hourly','variance_4h','fit_hash','prediction_hash']).to_csv(directory/'predictions.csv',index=False)
    tr=[]
    for e in trades:
        p=e['payload'];tr.append(dict(recorded_at=e['recorded_at'],**{k:v for k,v in p.items() if k!='quote'},
            midpoint=p['quote']['mid'],mark=p['quote']['mark'],quote_time=p['quote']['quote_time']))
    columns=['recorded_at','account','symbol','model','slot','prediction_hash','target','quantity_before','quantity_after','delta','cost','basis','notional','reason','midpoint','mark','quote_time']
    pd.DataFrame(tr,columns=columns).to_csv(directory/'simulated_trades.csv',index=False)
    return summary


def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['freeze','init','once','status','verify','export']);a=ap.parse_args()
    if a.command=='freeze':
        path=ROOT/'source_lock.json';value=dict(version=1,source_sha256=source_hashes())
        if path.exists() and json.loads(path.read_text())!=value:raise ValueError('Refuse to replace existing source freeze')
        path.write_text(json.dumps(value,indent=2)+'\n');print('Frozen source hashes');return
    config=json.loads((ROOT/'protocol.json').read_text())
    with process_lock(ROOT/'state'):
        store=Store(ROOT/'state/paper.sqlite');check_lock(store);verify_receipts(store,ROOT/'data')
        try:
            if a.command=='init':
                from bootstrap import prepare_seed
                manifest=prepare_seed();seed=read_seed(ROOT/'data/seed',manifest)
                initialize(store,config,seed,manifest)
            elif a.command=='once':
                result='blocked';error=None
                try:
                    manifest=json.loads((ROOT/'results/seed_manifest.json').read_text());seed=read_seed(ROOT/'data/seed',manifest)
                    result=tick(store,config,seed,manifest,PublicFeed(store,ROOT/'data'))
                except (FeedError,ValueError,KeyError,AssertionError,OSError) as e:
                    error=dict(type=type(e).__name__,message=str(e),http_status=getattr(e,'status',None))
                with store.transaction():
                    if error and 'Ledger invariant failed' in error['message'] and not store.get('terminal_halt'):
                        store.append('terminal_halt','halt',dict(error=error,reason='Accounting failure or nonpositive equity; never resume automatically'),utcnow())
                    store.append('run:'+uuid.uuid4().hex,'run',dict(status=result,error=error),utcnow())
            elif a.command=='verify':print(canonical(store.verify()))
            summary=export(store,config,ROOT/'results')
            print(canonical({k:summary[k] for k in ['last_run','scheduled_decisions_so_far','completed_decisions','missed_decisions','prediction_batches','simulated_fills','audit']}))
        finally:store.close()


if __name__=='__main__':main()
