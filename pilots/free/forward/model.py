"""Persist the original monthly Ridge fits without changing their mathematics."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from experiment import features
from audit import digest


def frame(p,m,funding,end):
    ix=pd.date_range(p.index[0],end,freq='h')
    p=p.reindex(ix);m=m.reindex(ix)
    rates=pd.Series(funding.last_funding_rate.to_numpy()/funding.funding_interval_hours.to_numpy(),index=funding.index)
    known=rates.reindex(ix,method='ffill')
    x,groups=features(p,m,known)
    y=m.open.shift(-4)/m.open-1
    return x,y,groups


def fit_month(x,y,groups,month,settings):
    tr=x.notna().all(axis=1)&y.notna()&(x.index+pd.Timedelta(hours=4)<month)
    if tr.sum()<settings['minimum_training_rows']:raise ValueError('Insufficient training rows')
    fits={}
    for name in settings['components']:
        cols=groups[name];a=x.loc[tr,cols].to_numpy();mu=a.mean(0);sd=a.std(0)+1e-12
        a=np.clip((a-mu)/sd,-5,5);center=a.mean(0);a-=center
        target=y.loc[tr].to_numpy();intercept=target.mean()
        coef=np.linalg.solve(a.T@a+settings['ridge_alpha']*np.eye(len(cols)),a.T@(target-intercept))
        fits[name]=dict(columns=cols,mean=mu.tolist(),std=sd.tolist(),center=center.tolist(),
                        coefficient=coef.tolist(),intercept=float(intercept))
    return dict(month=str(month),training_rows=int(tr.sum()),latest_label_maturity=str(x.index[tr][-1]+pd.Timedelta(hours=4)),
                training_hash=digest({'x':x.loc[tr].to_numpy().tolist(),'y':y.loc[tr].tolist()}),components=fits)


def forecast(fitted,row):
    if not np.isfinite(row.to_numpy()).all():raise ValueError('Incomplete decision features')
    out={}
    for name,f in fitted['components'].items():
        b=np.clip((row[f['columns']].to_numpy()-np.asarray(f['mean']))/np.asarray(f['std']),-5,5)-np.asarray(f['center'])
        out[name]=float(b@np.asarray(f['coefficient'])+f['intercept'])
    out['equal']=float(np.mean(list(out.values())))
    return out
