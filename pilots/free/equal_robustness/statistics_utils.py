"""Aligned-calendar diagnostics; no strategy fitting or parameter selection."""
import numpy as np
import pandas as pd


def daily_returns(hourly):
    if not isinstance(hourly.index,pd.DatetimeIndex) or hourly.index.tz is None:
        raise ValueError('Timezone-aware hourly timestamps required')
    if hourly.index.has_duplicates or not hourly.index.is_monotonic_increasing:
        raise ValueError('Unique ordered timestamps required')
    if len(hourly)>1 and not (hourly.index.to_series().diff().iloc[1:]==pd.Timedelta(hours=1)).all():
        raise ValueError('Missing calendar hours cannot be compressed')
    # Hourly returns are right-end stamped; midnight belongs to the preceding day.
    groups=(hourly.index-pd.Timedelta(nanoseconds=1)).normalize()
    counts=hourly.groupby(groups).count()
    if not (counts==24).all() or not np.isfinite(hourly).all():
        raise ValueError('Only complete 24-hour UTC days are supported')
    return (1+hourly).groupby(groups).prod()-1


def joint_intervals(contrasts,block_days=7,n=5000,seed=20261129,family_size=4):
    if contrasts.isna().any().any() or not np.isfinite(contrasts.to_numpy()).all():
        raise ValueError('Contrasts must be finite on identical dates')
    if contrasts.index.has_duplicates or not contrasts.index.is_monotonic_increasing:
        raise ValueError('Unique ordered dates required')
    if len(contrasts)<2 or not (contrasts.index.to_series().diff().iloc[1:]==pd.Timedelta(days=1)).all():
        raise ValueError('Daily calendar gaps cannot be compressed')
    x=contrasts.to_numpy();rng=np.random.default_rng(seed);draws=np.empty((n,x.shape[1]))
    for j in range(n):
        starts=rng.integers(0,len(x),int(np.ceil(len(x)/block_days)))
        ii=((starts[:,None]+np.arange(block_days))%len(x)).ravel()[:len(x)]
        draws[j]=x[ii].mean(axis=0)
    alpha=.05/family_size
    rows=[]
    for j,name in enumerate(contrasts):
        marginal=np.quantile(draws[:,j],[.025,.975]);adjusted=np.quantile(draws[:,j],[alpha/2,1-alpha/2])
        rows.append(dict(contrast=name,days=len(x),block_days=block_days,mean_daily=float(x[:,j].mean()),
            annual_arithmetic_mean=float(x[:,j].mean()*365),ci95_low=float(marginal[0]*365),ci95_high=float(marginal[1]*365),
            adjusted_confidence=1-alpha,adjusted_low=float(adjusted[0]*365),adjusted_high=float(adjusted[1]*365)))
    return pd.DataFrame(rows)


def return_metrics(hourly):
    x=hourly.to_numpy();eq=np.cumprod(1+x);peak=np.maximum.accumulate(np.r_[1.,eq])[1:]
    sd=x.std(ddof=1)
    return dict(hours=len(x),net_return=float(eq[-1]-1),cagr=float(eq[-1]**(8760/len(x))-1),
                max_drawdown=float(-np.min(eq/peak-1)),
                naive_hourly_sharpe=float(x.mean()/sd*np.sqrt(8760)) if sd>0 else None)
