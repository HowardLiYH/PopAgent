"""Free public Binance inputs for the frozen cross-asset protocol."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import zipfile
import pandas as pd

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from acquire import fetch
from experiment import BAR_COLS

CONFIG=json.loads((ROOT/'protocol.json').read_text())
RAW=ROOT/'data/raw'


def read_archive(path,columns=BAR_COLS):
    with zipfile.ZipFile(path) as z:data=z.read(z.namelist()[0])
    header=data.split(b',',1)[0].decode().strip()
    return pd.read_csv(io.BytesIO(data),header=None,names=columns) if header.isdigit() else pd.read_csv(io.BytesIO(data))


def read_bars(symbol,kind):
    frames=[read_archive(p) for p in sorted(RAW.glob(f'{symbol}-{kind}-1h-*.zip'))]
    if not frames:raise ValueError(f'No {symbol} {kind} input')
    d=pd.concat(frames,ignore_index=True)
    d.index=pd.to_datetime(d.open_time,unit='ms',utc=True)
    # A daily repair can overlap a partially complete monthly file. Only exact
    # agreeing economic fields may be deduplicated; conflicts stop the study.
    fields=['open','high','low','close']+(['volume','taker_buy_volume'] if kind=='klines' else [])
    dup=d.loc[d.index.duplicated(keep=False)]
    if len(dup) and (dup.groupby(level=0)[fields].nunique(dropna=False)>1).any().any():
        raise ValueError('Conflicting official monthly/daily bars')
    return d.loc[~d.index.duplicated()].sort_index()


def main():
    RAW.mkdir(parents=True,exist_ok=True);out=ROOT/'results';out.mkdir(exist_ok=True)
    cache=ROOT.parent/'data/raw'
    items=[]
    for symbol in CONFIG['symbols']:
        for month in pd.date_range(CONFIG['training_data_start'][symbol],CONFIG['archive_end_exclusive'],freq='MS',inclusive='left'):
            ym=month.strftime('%Y-%m');prefix='https://data.binance.vision/data/futures/um/monthly'
            for kind in ('klines','markPriceKlines','fundingRate'):
                if kind=='fundingRate':
                    name=f'{symbol}-fundingRate-{ym}.zip';url=f'{prefix}/{kind}/{symbol}/{name}'
                else:
                    name=f'{symbol}-{kind}-1h-{ym}.zip';url=f'{prefix}/{kind}/{symbol}/1h/{symbol}-1h-{ym}.zip'
                items.append((symbol,name,url))
    def one(item):
        symbol,name,url=item;path=RAW/name;checksum=RAW/(name+'.CHECKSUM')
        for dst in (path,checksum):
            if not dst.exists() and (cache/dst.name).exists():shutil.copyfile(cache/dst.name,dst)
        fetch(url,path);fetch(url+'.CHECKSUM',checksum)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=checksum.read_text().split()[0]:raise ValueError(f'Checksum mismatch: {name}')
        return dict(symbol=symbol,file=name,url=url,bytes=path.stat().st_size,sha256=digest,official_checksum_verified=True)
    rows=[];errors=[]
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures=[(item,pool.submit(one,item)) for item in items]
        for i,(item,future) in enumerate(futures,1):
            try:rows.append(future.result())
            except Exception as e:errors.append(dict(file=item[1],error=str(e)))
            if i%60==0:print(f'{i}/{len(items)} monthly files; errors={len(errors)}',flush=True)
    if not errors:
        for symbol in CONFIG['symbols']:
            grid=pd.date_range(CONFIG['training_data_start'][symbol],CONFIG['archive_end_exclusive'],freq='h',tz='UTC',inclusive='left')
            for kind in ('klines','markPriceKlines'):
                d=read_bars(symbol,kind)
                days=set(grid.difference(d.index).strftime('%Y-%m-%d'))
                days.update(p.stem[-10:] for p in RAW.glob(f'{symbol}-{kind}-1h-????-??-??.zip'))
                for day in sorted(days):
                    name=f'{symbol}-{kind}-1h-{day}.zip'
                    url=f'https://data.binance.vision/data/futures/um/daily/{kind}/{symbol}/1h/{symbol}-1h-{day}.zip'
                    try:
                        row=one((symbol,name,url));row['role']='official_daily_gap_repair';rows.append(row)
                    except Exception as e:errors.append(dict(file=name,error=str(e)))
    result=dict(acquired_utc=datetime.now(timezone.utc).isoformat(),provider_spend_usd=0,
        monthly_files_expected=len(items),items=rows,errors=errors,bytes=sum(r['bytes'] for r in rows))
    (out/'data_manifest.json').write_text(json.dumps(result,indent=2))
    print(json.dumps({'files':len(rows),'bytes':result['bytes'],'errors':errors}),flush=True)
    if errors:raise SystemExit('Incomplete data; do not run performance checks')


if __name__=='__main__':main()
