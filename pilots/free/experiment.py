"""Matched, causal, local CPU experiment; see the previously frozen protocol."""
import hashlib
import io
import json
from pathlib import Path
import platform
import time
import zipfile
import numpy as np
import pandas as pd
from core import Ledger, optimal_weight, fixed_share, block_ci, summarize_equity

ROOT = Path(__file__).resolve().parent
PROTOCOL = json.loads((ROOT/'protocol.json').read_text())
OUT = ROOT/'results'
ART = ROOT/'artifacts'
BAR_COLS = ['open_time','open','high','low','close','volume','close_time','quote_volume',
            'trades','taker_buy_volume','taker_buy_quote_volume','ignore']


def read_zips(pattern, columns):
    frames = []
    for path in sorted((ROOT/'data/raw').glob(pattern)):
        with zipfile.ZipFile(path) as z:
            data = z.read(z.namelist()[0])
        header = data.split(b',', 1)[0].decode().strip()
        if header.replace('.', '', 1).isdigit():
            f = pd.read_csv(io.BytesIO(data), header=None, names=columns)
        else:
            f = pd.read_csv(io.BytesIO(data))
        frames.append(f)
    if not frames:
        raise ValueError(f'No archives: {pattern}')
    return pd.concat(frames, ignore_index=True)


def load_market():
    manifest = json.loads((OUT/'data_manifest.json').read_text())
    if manifest['errors'] or sum(r.get('role') != 'official_daily_gap_repair' for r in manifest['items']) != 246:
        raise ValueError('All 246 archives must be downloaded and verified first')
    for r in manifest['items']:
        if hashlib.sha256((ROOT/'data/raw'/r['file']).read_bytes()).hexdigest() != r['sha256']:
            raise ValueError('Data changed after verification')
    p = read_zips('BTCUSDT-klines-1h-*.zip', BAR_COLS)
    m = read_zips('BTCUSDT-markPriceKlines-1h-*.zip', BAR_COLS)
    f = read_zips('BTCUSDT-fundingRate-*.zip', ['calc_time','funding_interval_hours','last_funding_rate'])
    idx = pd.date_range(PROTOCOL['data_start'], PROTOCOL['data_end_exclusive'], freq='h', tz='UTC', inclusive='left')
    quality = {}
    bars = []
    for name, d in [('price',p), ('mark',m)]:
        d.index = pd.to_datetime(d.open_time, unit='ms', utc=True)
        if d.index.duplicated().any() or len(idx.difference(d.index)):
            raise ValueError(f'{name}: duplicate/missing hourly observations')
        d = d.reindex(idx)
        if d[['open','high','low','close']].isna().any().any() or (d[['open','high','low','close']] <= 0).any().any():
            raise ValueError('Missing/nonpositive prices')
        if ((d.high < d[['open','close','low']].max(axis=1)) | (d.low > d[['open','close','high']].min(axis=1))).any():
            raise ValueError('Inconsistent OHLC')
        quality[name] = {'hours':len(d),'missing_hours':0,'duplicate_hours':0}
        bars.append(d)
    p,m = bars
    if ((p.taker_buy_volume < 0) | (p.taker_buy_volume > p.volume+1e-6)).any():
        raise ValueError('Invalid taker volume units')
    f.index = pd.to_datetime(f.calc_time, unit='ms', utc=True)
    f = f.sort_index()
    canonical = f.index.round('h')
    jitter = abs((f.index-canonical).total_seconds())
    if f.index.duplicated().any() or canonical.duplicated().any() or max(jitter) > 60:
        raise ValueError('Ambiguous funding timestamps')
    if (f.funding_interval_hours <= 0).any() or f.last_funding_rate.isna().any():
        raise ValueError('Invalid funding observations')
    gaps = pd.Series(canonical).diff().dt.total_seconds().to_numpy()[1:]/3600
    if not np.allclose(gaps, f.funding_interval_hours.to_numpy()[1:]):
        raise ValueError('Funding settlement gaps do not match reported intervals')
    known = (f.last_funding_rate/f.funding_interval_hours).reindex(idx, method='ffill')
    settle = pd.Series(f.last_funding_rate.to_numpy(), index=canonical).reindex(idx, fill_value=0.)
    quality['funding'] = {'settlements':len(f),'max_jitter_seconds':float(max(jitter)),
                          'intervals_hours':sorted(f.funding_interval_hours.unique().tolist()),
                          'gaps_match_intervals':True}
    quality['first'] = str(idx[0]); quality['last'] = str(idx[-1])
    return p,m,known,settle,quality


def features(p,m,f):
    x = pd.DataFrame(index=p.index)
    lc = np.log(p.close)
    for k in (1,4,8,24,72,168): x[f'ret{k}'] = lc.diff(k)
    for k in (24,168): x[f'rv{k}'] = lc.diff().rolling(k).std()
    x['volz'] = np.log(p.volume.rolling(24).mean()/p.volume.rolling(168).mean())
    groups = {'A0_price':list(x.columns)}
    x['fund'] = f
    x['fund_ma24'] = f.rolling(24).mean()
    x['fund_ma168'] = f.rolling(168).mean()
    x['fund_dev'] = f-x.fund_ma168
    groups['A1_funding'] = list(x.columns)
    for k in (1,4,24):
        x[f'flow{k}'] = 2*p.taker_buy_volume.rolling(k).sum()/p.volume.rolling(k).sum()-1
    groups['A2_flow'] = list(x.columns)
    x['basis'] = m.close/p.close-1
    x['basis_ma24'] = x.basis.rolling(24).mean()
    groups['A2_flow_basis'] = list(x.columns)
    return x.shift(2).replace([np.inf,-np.inf],np.nan), groups


def ridge(x,y,cols,h):
    pred = pd.Series(np.nan,index=x.index)
    common = x.notna().all(axis=1)
    audit = []
    for month in pd.date_range(pd.Timestamp(PROTOCOL['prediction_start'], tz='UTC'), x.index[-1], freq='MS'):
        tr = common & y.notna() & (x.index+pd.Timedelta(hours=h)<month)
        te = common & (x.index>=month) & (x.index<month+pd.offsets.MonthBegin(1))
        if tr.sum()<5000 or not te.any(): continue
        a = x.loc[tr,cols].to_numpy(); b = x.loc[te,cols].to_numpy()
        mu,sd = a.mean(0),a.std(0)+1e-12
        a = np.clip((a-mu)/sd,-5,5); b = np.clip((b-mu)/sd,-5,5)
        # Recenter AFTER clipping so the fitted intercept is correct.
        center = a.mean(0); a -= center; b -= center
        target = y.loc[tr].to_numpy(); intercept = target.mean()
        coef = np.linalg.solve(a.T@a+PROTOCOL['ridge_alpha']*np.eye(len(cols)), a.T@(target-intercept))
        pred.loc[te] = b@coef+intercept
        latest = x.index[tr][-1]+pd.Timedelta(hours=h)
        assert latest < month
        audit.append(dict(fit_time=str(month), latest_label_maturity=str(latest), training_rows=int(tr.sum())))
    return pred,audit


def simulate(p,m,x,settle,predictions,model,h,start,end,cost_bps):
    dates = pd.date_range(start,end,freq='h')
    marks, trades = m.loc[dates,'open'].to_numpy(),p.loc[dates,'open'].to_numpy()
    rates = settle.reindex(dates).to_numpy()
    states = x.reindex(dates)
    fund, variance, momentum = states.fund.to_numpy(), states.rv168.to_numpy()**2*h, states.ret24.to_numpy()
    forecasts = predictions.reindex(dates)
    common = forecasts.notna().all(axis=1).to_numpy()
    mus = forecasts[model].to_numpy() if model in forecasts else np.zeros(len(dates))
    led = Ledger()
    rows, fills = [], []
    max_error = 0.
    c = cost_bps/10000
    for i,t in enumerate(dates):
        mark,trade = marks[i],trades[i]
        pnl, funding = led.mark_and_fund(mark,rates[i])
        fill = dict(delta=0.,cost=0.,basis=0.,notional=0.)
        if t.hour%h==0 or i==len(dates)-1:
            old = led.quantity*mark/led.equity
            if i==len(dates)-1 or model=='cash' or not common[i]: target=0.
            elif model=='long_0_5': target=.5
            elif model=='momentum24': target=.5*np.sign(momentum[i])
            else: target=optimal_weight(mus[i],fund[i]*h,variance[i],old,c)
            fill = led.rebalance(target,trade,mark,c)
            if fill['notional']>0:
                fills.append(dict(time=t,target=target,**fill))
        max_error=max(max_error,led.reconcile())
        rows.append((t,led.equity,led.quantity,led.quantity*mark/led.equity,pnl+fill['basis'],funding,fill['cost']))
    frame=pd.DataFrame(rows,columns=['time','equity','quantity','weight','price_pnl','funding','cost']).set_index('time')
    stats,returns=summarize_equity(frame,led.initial)
    stats.update(cost_dollars=led.costs,funding_dollars=led.funding_pnl,price_pnl_dollars=led.price_pnl,
                 turnover=led.turnover,fills=len(fills),max_ledger_error=max_error,
                 mean_abs_weight=float(frame.weight.abs().mean()),max_abs_weight=float(frame.weight.abs().max()),
                 start=str(start),end=str(end),terminal_quantity=led.quantity)
    assert led.quantity==0
    return stats,returns,frame,pd.DataFrame(fills)


def main():
    begin=time.time(); OUT.mkdir(exist_ok=True); ART.mkdir(exist_ok=True)
    p,m,f,settle,quality=load_market(); x,groups=features(p,m,f)
    # Mutate observations in the future; no previous feature may change.
    cutoff=pd.Timestamp('2026-08-01',tz='UTC')
    pp=p.copy();mm=m.copy();ff=f.copy()
    pp.loc[cutoff:,'close']*=3;pp.loc[cutoff:,'taker_buy_volume']*=.1
    mm.loc[cutoff:,'close']*=2;ff.loc[cutoff:]+=.1
    changed,_=features(pp,mm,ff)
    np.testing.assert_allclose(x.loc[:cutoff-pd.Timedelta(hours=1)],changed.loc[:cutoff-pd.Timedelta(hours=1)],equal_nan=True)
    financial,forecast_rows,intervals,fit_rows=[],[],[],[]
    horizons=[4,1,8,24]
    pairs=[('A1_funding','A0_price'),('A2_flow','A1_funding'),('A2_flow_basis','A2_flow'),('fixed_share','equal')]
    # One common endpoint for ALL horizons; the final archive lacks Nov 1 open.
    max_end=p.index[-1].normalize()
    for h in horizons:
        y=m.open.shift(-h)/m.open-1
        pred=pd.DataFrame(index=x.index)
        for name,cols in groups.items():
            pred[name],audit=ridge(x,y,cols,h)
            fit_rows += [dict(model=name,horizon=h,**a) for a in audit]
        if h==4:
            yy=y.copy(); yy.loc[cutoff:]*=100
            mutation,_=ridge(changed,yy,groups['A2_flow'],h)
            np.testing.assert_allclose(pred.loc[pred.index<cutoff,'A2_flow'],mutation.loc[mutation.index<cutoff],equal_nan=True)
        pred=pred.loc[pred.index.hour%h==0]
        base=['A0_price','A1_funding','A2_flow']
        pre=(y.index+pd.Timedelta(hours=h)<pd.Timestamp(PROTOCOL['prediction_start'],tz='UTC')) & x.notna().all(axis=1)
        v=float(y.loc[pre & (y.index.hour%h==0)].var(ddof=0))
        active=pred.loc[PROTOCOL['prediction_start']:]
        pred['equal']=pred[base].mean(axis=1,skipna=False)
        fs,W=fixed_share(active[base],y.reindex(active.index),h,v)
        pred['fixed_share']=fs
        pred.join(y.rename('target')).to_parquet(ART/f'predictions_{h}h.parquet')
        for period,(left,right) in PROTOCOL['periods'].items():
            start=pd.Timestamp(left,tz='UTC');end=min(pd.Timestamp(right,tz='UTC'),max_end)
            decision=pd.date_range(start,end,freq=f'{h}h',inclusive='left')
            z=pred.reindex(decision); target=y.reindex(decision)
            valid=z.notna().all(axis=1)&target.notna()
            zz=z.loc[valid];yt=target.loc[valid]
            zero_mse=float(np.mean(yt**2))
            for name in pred:
                mse=float(np.mean((zz[name]-yt)**2))
                forecast_rows.append(dict(period=period,horizon=h,model=name,n=int(valid.sum()),
                    scheduled=len(decision),missing=int((~valid).sum()),mse=mse,
                    mse_skill_vs_zero=1-mse/zero_mse,ic=float(zz[name].corr(yt)),start=str(start),end=str(end)))
            returns={}
            for cost in [6,0,12]:
                for name in ['cash','long_0_5','momentum24',*pred.columns]:
                    stats,r,frame,fills=simulate(p,m,x,settle,pred,name,h,start,end,cost)
                    financial.append(dict(period=period,horizon=h,model=name,cost_bps=cost,**stats))
                    if cost==6: returns[name]=r
                    if cost==6 and h==4:
                        frame.to_parquet(ART/f'equity_{period}_{name}.parquet')
                        fills.to_parquet(ART/f'fills_{period}_{name}.parquet')
            for candidate,base_name in pairs:
                improvement=((target-z[base_name])**2-(target-z[candidate])**2)/zero_mse
                improvement=improvement.where(valid)
                rd=(returns[candidate]-returns[base_name])*10000
                for days in [7,1,14] if h==4 else [7]:
                    ci=block_ci(improvement,max(1,days*24//h))
                    rc=block_ci(rd,days*24)
                    intervals.append(dict(period=period,horizon=h,candidate=candidate,baseline=base_name,
                        block_days=days,mse_improvement_fraction_of_zero=float(improvement.mean()),
                        mse_ci_low=ci[0],mse_ci_high=ci[1],mean_hourly_return_delta_bps=float(rd.mean()),
                        return_ci_low_bps=rc[0],return_ci_high_bps=rc[1]))
            print(f'{h}h {period}: {int(valid.sum())}/{len(decision)} matched decisions',flush=True)
    for name,rows in [('financial_metrics',financial),('forecast_metrics',forecast_rows),('paired_intervals',intervals),('fit_audit',fit_rows)]:
        pd.DataFrame(rows).to_csv(OUT/f'{name}.csv',index=False)
    (OUT/'data_quality.json').write_text(json.dumps(quality,indent=2))
    hashes={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
            for name in ('acquire.py','core.py','experiment.py')}
    manifest=dict(protocol_sha256=hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest(),
        source_hashes=hashes,python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,
        runtime_seconds=time.time()-begin,feature_future_mutation='passed',forecast_future_mutation='passed',
        final_common_endpoint=str(max_end),boundary_note='All horizons stop at Oct 31 00:00 UTC: Nov 1 opening mark is outside the archive window.',
        combination_pretest_scale='All eligible target outcomes matured before 2023-01-01; fixed for the entire run.',
        limitations=['Historical reconstructed data; archive availability at original times is not guaranteed.',
          'Hourly settlement mark proxy and rounded funding timestamp jitter; no exchange liquidation/queue/impact model.',
          'Same-venue funding/flow pilot; does not test the previously compiled cross-venue OI model.',
          'Cost sensitivity reruns the policy, including its no-trade region.',
          'Confidence intervals are marginal and exploratory; only declared 4h extension A2-vs-A1 is primary.',
          'The protocol gate is necessary evidence for further work, not a claim of trading profitability.'])
    (OUT/'run_manifest.json').write_text(json.dumps(manifest,indent=2))
    print(pd.DataFrame(financial).query("horizon==4 and cost_bps==6 and period=='uninspected_extension'")[['model','net_return','max_drawdown','naive_sharpe']].to_string(index=False),flush=True)


if __name__=='__main__': main()
