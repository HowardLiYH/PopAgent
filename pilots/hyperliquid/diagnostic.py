"""Frozen exploratory price/funding forecast diagnostics; deliberately no P&L."""
import json
import numpy as np
import pandas as pd
from data import COINS, HOUR, ROOT, atomic_json, iso, protocol, sha


def inputs(store, coin, cutoff_ms):
    bars = [r for r in store.records('candle', coin) if int(r['T']) < cutoff_ms]
    if not bars:
        raise ValueError('No closed candles')
    p = pd.DataFrame(bars)
    p.index = pd.to_datetime(p.t, unit='ms', utc=True)
    p = p[['o', 'h', 'l', 'c', 'v', 'n']].astype(float).rename(columns={'o':'open', 'h':'high', 'l':'low', 'c':'close', 'v':'volume'})
    p = p.reindex(pd.date_range(p.index.min(), p.index.max(), freq='h'))
    records = store.records('funding', coin)
    f = pd.Series([float(r['fundingRate']) for r in records],
                  index=pd.to_datetime([int(r['time']) for r in records], unit='ms', utc=True)).sort_index()
    if f.index.duplicated().any():
        raise ValueError('Duplicate funding timestamp')
    # Actual event time is used, not a rounded boundary that might move a rate into the past.
    # One-hour tolerance prevents carrying a rate through a missing hourly settlement.
    known = f.reindex(p.index, method='ffill', tolerance=pd.Timedelta(hours=1))
    return p, known


def features(p, funding):
    x = pd.DataFrame(index=p.index); log = np.log(p.close)
    for k in (1, 4, 8, 24, 72, 168):
        x[f'ret{k}'] = log.diff(k)
    for k in (24, 168):
        x[f'rv{k}'] = log.diff().rolling(k).std()
    x['volz'] = np.log(p.volume.rolling(24).mean() / p.volume.rolling(168).mean())
    groups = {'A0_price': list(x.columns)}
    x['fund'] = funding
    x['fund_ma24'] = funding.rolling(24).mean()
    x['fund_ma168'] = funding.rolling(168).mean()
    x['fund_dev'] = funding - x.fund_ma168
    groups['A1_funding'] = list(x.columns)
    return x.shift(2).replace([np.inf, -np.inf], np.nan), groups


def fit(a, target, alpha):
    mean = a.mean(axis=0); std = a.std(axis=0) + 1e-12
    z = np.clip((a - mean) / std, -5, 5); center = z.mean(axis=0)
    z = z - center; intercept = target.mean()
    coef = np.linalg.solve(z.T @ z + alpha * np.eye(z.shape[1]), z.T @ (target-intercept))
    return {'mean':mean.tolist(), 'std':std.tolist(), 'center':center.tolist(),
            'coef':coef.tolist(), 'intercept':float(intercept)}


def predict(a, fitted):
    z = np.clip((a-np.asarray(fitted['mean'])) / np.asarray(fitted['std']), -5, 5) - np.asarray(fitted['center'])
    return z @ np.asarray(fitted['coef']) + fitted['intercept']


def walk_forward(p, funding, settings):
    x, groups = features(p, funding)
    y = p.open.shift(-4) / p.open - 1
    common = x.notna().all(axis=1)
    result = pd.DataFrame(index=x.index, columns=['A0_price', 'A1_funding'], dtype=float)
    audit = []
    month = x.index[0].normalize().replace(day=1)
    while month <= x.index[-1]:
        next_month = month + pd.offsets.MonthBegin(1)
        # A candle's open can only be proven present after its hourly bar has closed.
        train = common & y.notna() & (x.index + pd.Timedelta(hours=5) < month)
        test = common & (x.index >= month) & (x.index < next_month)
        if train.sum() >= settings['minimum_training_rows'] and test.any():
            for name, cols in groups.items():
                a = x.loc[train, cols].to_numpy(); target = y.loc[train].to_numpy()
                fitted = fit(a, target, settings['ridge_alpha'])
                result.loc[test, name] = predict(x.loc[test, cols].to_numpy(), fitted)
                audit.append({'model':name, 'month':str(month), 'training_rows':int(train.sum()),
                              'latest_label_available':str(x.index[train][-1]+pd.Timedelta(hours=5)),
                              'training_hash':sha({'x':a.tolist(), 'y':target.tolist()}), 'fit_hash':sha(fitted)})
        month = next_month
    result['equal_two'] = result[['A0_price', 'A1_funding']].mean(axis=1, skipna=False)
    result['zero'] = 0.; result['target'] = y
    return result.loc[result.index.hour % 4 == 0], audit


def paired_intervals(losses, draws=5000, block_days=7):
    # Preserve cross-asset dependence by using the same resampled dates for every contrast.
    daily = losses.resample('D').mean()
    if daily.isna().any().any() or len(daily) < 2*block_days:
        return {c:{'lower':None, 'upper':None, 'reason':'insufficient complete calendar days'} for c in losses}
    rng = np.random.default_rng(20261130); a = daily.to_numpy(); n = len(a); means = []
    for _ in range(draws):
        starts = rng.integers(0, n, (n+block_days-1)//block_days)
        ids = ((starts[:,None]+np.arange(block_days)) % n).ravel()[:n]
        means.append(a[ids].mean(axis=0))
    alpha = .05/6
    low, high = np.quantile(means, [alpha/2, 1-alpha/2], axis=0)
    return {c:{'lower':float(low[i]), 'upper':float(high[i]), 'mean':float(a[:,i].mean()),
               'days':n, 'family_size':6, 'block_days':block_days, 'draws':draws} for i,c in enumerate(losses)}


def run(store, output=None):
    output = output or ROOT / 'results'; output.mkdir(parents=True, exist_ok=True)
    p = protocol(); settings = p['diagnostic']
    cutoff = int(pd.Timestamp(p['history']['initial_end_exclusive_utc']).timestamp()*1000)
    by_coin = {}; fits = []; matched = None
    for coin in COINS:
        prices, funding = inputs(store, coin, cutoff)
        result, audit = walk_forward(prices, funding, settings)
        by_coin[coin] = result
        valid = result.dropna().index
        matched = valid if matched is None else matched.intersection(valid)
        fits.extend([{'coin':coin, **f} for f in audit])
    if matched is None or len(matched) == 0:
        raise ValueError('No matched diagnostic periods; do not lower the frozen minimum')
    metrics = []; exported = []; losses = pd.DataFrame(index=matched)
    for coin, f in by_coin.items():
        f = f.loc[matched]; baseline = float((f.target**2).mean())
        for name in settings['models']:
            mse = float(((f[name]-f.target)**2).mean())
            metrics.append({'coin':coin, 'model':name, 'n':len(f), 'mse':mse,
                            'mse_skill_vs_zero':1-mse/baseline, 'first':str(matched[0]), 'last':str(matched[-1])})
        for name in ('A1_funding', 'equal_two'):
            losses[f'{coin}:{name}-A0'] = ((f.A0_price-f.target)**2-(f[name]-f.target)**2)/baseline
        exported.append(f.assign(coin=coin).reset_index(names='decision_utc'))
    pd.DataFrame(metrics).to_csv(output / 'diagnostic_metrics.csv', index=False)
    pd.concat(exported).to_csv(output / 'historical_diagnostic_forecasts.csv', index=False)
    pd.DataFrame(fits).to_csv(output / 'diagnostic_fit_audit.csv', index=False)
    result = {'generated_at':iso(), 'role':settings['role'], 'protocol_sha256':sha((ROOT/'protocol.json').read_bytes()),
              'matched_decisions_per_asset':len(matched), 'metrics':metrics,
              'paired_loss_intervals':paired_intervals(losses), 'claim':'Exploratory forecast errors only; no net returns or forward profitability claim'}
    atomic_json(output / 'diagnostic_results.json', result)
    return result
