"""Only public, unauthenticated downloads; no AWS requester-pays requests."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import pandas as pd

ROOT = Path(__file__).resolve().parent


def fetch(url, path):
    if path.exists():
        return
    tmp = path.with_suffix(path.suffix+'.part')
    p = subprocess.run(['curl', '--fail', '-sS', '-L', '--retry', '2', '--max-time', '90',
                        '--max-filesize', '50000000', url, '-o', str(tmp)], capture_output=True, text=True)
    if p.returncode:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f'{url}: {p.stderr.strip()}')
    tmp.rename(path)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache-dir', type=Path)
    args = ap.parse_args()
    raw = ROOT/'data/raw'; raw.mkdir(parents=True, exist_ok=True)
    out = ROOT/'results'; out.mkdir(exist_ok=True)
    items = []
    for year in range(2020, 2027):
        for month in range(1, 13 if year < 2026 else 11):
            ym = f'{year}-{month:02d}'
            for kind in ('klines', 'markPriceKlines', 'fundingRate'):
                prefix = 'https://data.binance.vision/data/futures/um/monthly'
                if kind == 'fundingRate':
                    name = f'BTCUSDT-fundingRate-{ym}.zip'
                    url = f'{prefix}/{kind}/BTCUSDT/{name}'
                else:
                    name = f'BTCUSDT-{kind}-1h-{ym}.zip'
                    url = f'{prefix}/{kind}/BTCUSDT/1h/BTCUSDT-1h-{ym}.zip'
                items.append((name, url))

    def one(item):
        name, url = item; path = raw/name
        if not path.exists() and args.cache_dir and (args.cache_dir/name).exists():
            shutil.copyfile(args.cache_dir/name, path)
        fetch(url, path)
        checksum = raw/(name+'.CHECKSUM'); fetch(url+'.CHECKSUM', checksum)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != checksum.read_text().split()[0]:
            raise ValueError(f'Official checksum mismatch: {name}')
        return dict(file=name, url=url, sha256=digest, bytes=path.stat().st_size,
                    official_checksum_verified=True)

    rows, errors = [], []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [(item, pool.submit(one, item)) for item in items]
        for i, (item, future) in enumerate(futures, 1):
            try:
                rows.append(future.result())
            except Exception as e:
                errors.append(dict(file=item[0], error=str(e)))
            if i % 30 == 0:
                print(f'{i}/{len(items)} checked; failures={len(errors)}', flush=True)
    # Some published monthly mark archives omit whole days. Repair exclusively
    # from official daily files and preserve their separate checksum provenance.
    if not errors:
        from experiment import read_zips, BAR_COLS
        grid = pd.date_range('2020-01-01','2026-11-01',inclusive='left',freq='h',tz='UTC')
        for kind in ('klines','markPriceKlines'):
            bars = read_zips(f'BTCUSDT-{kind}-1h-*.zip', BAR_COLS)
            timestamps = pd.to_datetime(bars.open_time,unit='ms',utc=True)
            days = set(grid.difference(timestamps).strftime('%Y-%m-%d'))
            # Include any repairs already cached so repeated runs retain provenance.
            for path in raw.glob(f'BTCUSDT-{kind}-1h-????-??-??.zip'):
                days.add(path.stem[-10:])
            for day in sorted(days):
                name=f'BTCUSDT-{kind}-1h-{day}.zip'
                url=f'https://data.binance.vision/data/futures/um/daily/{kind}/BTCUSDT/1h/BTCUSDT-1h-{day}.zip'
                try:
                    row=one((name,url));row['role']='official_daily_gap_repair';rows.append(row)
                except Exception as e:
                    errors.append(dict(file=name,error=str(e)))
    manifest = dict(acquired_utc=datetime.now(timezone.utc).isoformat(), items=rows,
                    errors=errors, bytes=sum(r['bytes'] for r in rows), provider_spend_usd=0)
    (out/'data_manifest.json').write_text(json.dumps(manifest, indent=2))
    print(json.dumps({'files':len(rows),'errors':errors,'bytes':manifest['bytes']}), flush=True)
    if errors:
        raise SystemExit('Acquisition incomplete; do not run the backtest.')


if __name__ == '__main__':
    main()
