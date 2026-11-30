"""Public Reservoir quality audit. Downloads no requester-pays or paid data.

Publishes aggregate diagnostics only, never wallet-level records. Date stamps
from filenames are NOT silently promoted to exact point-in-time cutoffs.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from acquire import fetch

ROOT=Path(__file__).resolve().parent
REPO='Hydromancer/hyperliquid-reservoir'
REVISION='6b40203b4363771c26d4b1ecfda7dca92263e3d4'


def main():
    raw=ROOT/'data/reservoir';raw.mkdir(parents=True,exist_ok=True)
    out=ROOT/'results';out.mkdir(exist_ok=True)
    revision=REVISION
    def tree(folder):
        path=raw/f'{folder}_{revision}_inventory.json'
        fetch(f'https://huggingface.co/api/datasets/{REPO}/tree/{revision}/{folder}?limit=100',path)
        items=json.loads(path.read_text())
        if len(items)>=100:
            raise ValueError('Inventory may be truncated; pagination required')
        return items
    snapshots=[r for r in tree('snapshots') if '/positions_' in r['path']]
    events=[r for r in tree('liquidations') if r['path'].endswith(('2025-12.parquet','2026-11.parquet'))]
    items=snapshots+events
    total=sum(r['size'] for r in items)
    if total>250_000_000 or not snapshots or len(events)!=2:
        raise ValueError('Unexpected inventory or download budget; inspect before continuing')
    def one(row):
        path=raw/Path(row['path']).name
        url=f'https://huggingface.co/datasets/{REPO}/resolve/{revision}/{row["path"]}'
        fetch(url,path)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        expected=row.get('lfs',{}).get('oid')
        if not expected or digest!=expected:
            raise ValueError(f'Content hash mismatch: {row["path"]}')
        return dict(path=row['path'],url=url,bytes=path.stat().st_size,sha256=digest,provider_lfs_hash_verified=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        files=list(pool.map(one,items))
    print(f'{len(files)} pinned files verified; {total/1e6:.1f} MB; provider spend $0',flush=True)
    coverage=[];schemas=[];maps=[]
    for row in snapshots:
        path=raw/Path(row['path']).name
        d=pd.read_parquet(path)
        date=path.stem.removeprefix('positions_')
        metadata=pq.read_metadata(path)
        schemas.append(dict(date=date,rows=len(d),columns=list(d.columns),
            metadata_keys=[k.decode(errors='replace') for k in (metadata.metadata or {})],
            explicit_time_columns=[c for c in d if any(t in c.lower() for t in ('timestamp','block_time','as_of','snapshot_time'))],
            duplicate_user_market=int(d.duplicated(['user','market']).sum())))
        for asset in ('BTC','ETH','SOL'):
            a=d.loc[d.market==asset].copy()
            for c in ('size','notional','entry_price','liquidation_price'):
                a[c]=pd.to_numeric(a[c],errors='coerce')
            if len(a)==0: raise ValueError(f'{date}: no {asset} positions')
            absnot=a.notional.abs();good=np.isfinite(a.liquidation_price)&(a.liquidation_price>0)
            inferred=a.notional.abs()/a['size'].abs()
            mark=float(inferred.median())
            long=float(a.loc[a['size']>0,'size'].sum());short=float(-a.loc[a['size']<0,'size'].sum())
            wrong=good&(((a['size']>0)&(a.liquidation_price>mark))|((a['size']<0)&(a.liquidation_price<mark)))
            coverage.append(dict(date=date,asset=asset,positions=len(a),gross_notional=float(absnot.sum()),
                missing_liq_fraction_rows=float((~good).mean()),missing_liq_fraction_notional=float(absnot[~good].sum()/absnot.sum()),
                long_quantity=long,short_quantity=short,relative_long_short_imbalance=abs(long-short)/max(long,short),
                inferred_mark=mark,inferred_mark_p10=float(inferred.quantile(.1)),inferred_mark_p90=float(inferred.quantile(.9)),
                wrong_side_liq_rows=int(wrong.sum()),wrong_side_liq_notional_fraction=float(absnot[wrong].sum()/absnot.sum()),
                nonpositive_entry_prices=int((a.entry_price<=0).sum()),negative_notionals=int((a.notional<0).sum()),
                nonfinite_size_or_notional=int((~np.isfinite(a['size'])|~np.isfinite(a.notional)).sum()),
                cross_margin_notional_fraction=float(absnot[a.leverage_type=='cross'].sum()/absnot.sum())))
            # Relative bins preserve USD-notional units; no density-as-notional error.
            edges=np.array([-1.,-.5,-.2,-.1,-.05,-.02,-.01,0,.01,.02,.05,.1,.2,.5,1.,np.inf])
            rel=a.liquidation_price/mark-1
            for side,mask in [('long',a['size']>0),('short',a['size']<0)]:
                sums,_=np.histogram(rel[good&mask],bins=edges,weights=absnot[good&mask])
                if not np.isclose(sums.sum(),absnot[good&mask].sum(),rtol=1e-9):
                    raise ValueError('Map bins failed notional conservation')
                for lo,hi,notional in zip(edges[:-1],edges[1:],sums):
                    maps.append(dict(date=date,asset=asset,side=side,relative_low=lo,
                                     relative_high='infinity' if np.isinf(hi) else hi,notional_usd=float(notional)))
    label_rows=[]
    for row in events:
        d=pd.read_parquet(raw/Path(row['path']).name)
        for asset in ('BTC','ETH','SOL'):
            a=d.loc[d.coin==asset].copy()
            for c in ('price','size','liquidation_mark_px'): a[c]=pd.to_numeric(a[c],errors='coerce')
            a['timestamp']=pd.to_datetime(a.timestamp,utc=True)
            label_rows.append(dict(file=Path(row['path']).name,asset=asset,fills=len(a),
                first=str(a.timestamp.min()),last=str(a.timestamp.max()),unique_timestamps=int(a.timestamp.nunique()),
                account_timestamp_groups=int(a.groupby(['address','timestamp']).ngroups),
                unique_trade_ids=int(a.trade_id.nunique()),duplicate_account_trade_rows=int(a.duplicated(['address','trade_id']).sum()),
                invalid_price_size=int(((a.price<=0)|(a['size']<=0)|~np.isfinite(a.price)|~np.isfinite(a['size'])).sum()),
                liquidation_flag_false=int((~a.is_liquidation).sum()),
                notional_usd=float((a.price*a['size']).sum()),directions=a.direction.value_counts().to_dict(),
                methods=a.liquidation_method.value_counts().to_dict()))
    dates=sorted(c['date'] for c in schemas)
    spacing=pd.Series(pd.to_datetime(dates)).diff().dt.days.dropna()
    schema_checks=dict(no_duplicate_user_market=all(s['duplicate_user_market']==0 for s in schemas),
        finite_sizes_and_notionals=all(c['nonfinite_size_or_notional']==0 for c in coverage),
        positive_entry_prices=all(c['nonpositive_entry_prices']==0 for c in coverage),
        positive_inferred_marks=all(np.isfinite(c['inferred_mark']) and c['inferred_mark']>0 for c in coverage),
        internally_balanced_sides=all(c['relative_long_short_imbalance']<1e-8 for c in coverage),
        map_notional_conserved=True)
    gate=dict(provider_spend_usd=0,dataset_revision=revision,downloaded_bytes=total,
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        position_snapshot_dates=dates,n_dates=len(dates),median_spacing_days=float(spacing.median()),
        consecutive_daily_pairs=int((spacing==1).sum()),
        exact_cutoff_present_in_position_rows=all(bool(s['explicit_time_columns']) for s in schemas),
        aggregate_schema_checks=schema_checks,
        usable_for_aggregate_map_prototype=all(schema_checks.values()),ready_for_daily_predictive_backtest=False,
        reasons=['Public subset is sparse monthly snapshots, not the advertised full daily S3 history.',
                 'Inspected position rows lack exact cutoff/block timestamps; filenames provide dates only.',
                 'Historical revision and original publication timing are not independently established.',
                 'Long/short balance is an internal consistency check, not independent reconciliation to exchange OI.',
                 'Liquidation fills are fragments, not independent cascade observations; event definition must be predeclared.'],
        next_free_step='Obtain public daily exports with block/availability metadata or record a prospective public feed with arrival timestamps. Do not spend on options or a full platform.',
        sources=[f'https://huggingface.co/datasets/{REPO}', 'https://docs.hydromancer.xyz/reservoir'],
        acquired_utc=datetime.now(timezone.utc).isoformat())
    pd.DataFrame(coverage).to_csv(out/'liquidation_snapshot_quality.csv',index=False)
    pd.DataFrame(maps).to_csv(out/'liquidation_prototype_maps.csv',index=False)
    for name,value in [('liquidation_manifest',dict(revision=revision,files=files)),('liquidation_schemas',schemas),
                       ('liquidation_label_quality',label_rows),('liquidation_gate',gate)]:
        (out/f'{name}.json').write_text(json.dumps(value,indent=2))
    print(json.dumps(gate,indent=2),flush=True)
    print(pd.DataFrame(coverage).groupby('asset').missing_liq_fraction_notional.agg(['min','median','max']).to_string(),flush=True)


if __name__=='__main__': main()
