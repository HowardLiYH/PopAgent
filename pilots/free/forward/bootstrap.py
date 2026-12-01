"""Prepare verified historical training inputs, never forward observations."""
import hashlib
import json
from pathlib import Path
import sys
import pandas as pd

ROOT=Path(__file__).resolve().parent


def prepare_seed():
    manifest_path=ROOT/'results/seed_manifest.json'
    if manifest_path.exists():return json.loads(manifest_path.read_text())
    sys.path.insert(0,str(ROOT.parent/'equal_robustness'))
    from run import load_market
    from download import RAW,read_archive
    config=json.loads((ROOT/'protocol.json').read_text())
    source=ROOT.parent/'equal_robustness/results/data_manifest.json'
    source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    if source_hash!=config['sources']['history_manifest_sha256']:raise ValueError('Wrong seed archive manifest')
    directory=ROOT/'data/seed';directory.mkdir(parents=True,exist_ok=True)
    manifest=dict(role='Historical training only; zero forward predictions or trades',source_manifest_sha256=source_hash,symbols={})
    for symbol in config['symbols']:
        p,m,_,_,quality=load_market(symbol)
        funding=pd.concat([read_archive(path,['calc_time','funding_interval_hours','last_funding_rate'])
                          for path in sorted(RAW.glob(f'{symbol}-fundingRate-*.zip'))])
        funding.index=pd.to_datetime(funding.calc_time,unit='ms',utc=True);funding=funding.sort_index()
        funding=funding[['funding_interval_hours','last_funding_rate']]
        entries={}
        for kind,data in [('trade',p[['open','high','low','close','volume','taker_buy_volume']]),
                          ('mark',m[['open','high','low','close']]),('funding',funding)]:
            path=directory/f'{symbol}_{kind}.parquet';data.to_parquet(path)
            entries[kind]=dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),rows=len(data),first=str(data.index[0]),last=str(data.index[-1]))
        entries['quality']=quality;manifest['symbols'][symbol]=entries
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest
