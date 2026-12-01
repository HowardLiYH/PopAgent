"""CLI for the isolated free-data pilot. There is no trading/order command."""
import argparse
import json
from pathlib import Path
import sys
from data import COINS, ROOT, Store, Info, acquire, atomic_json, iso, now_ms, process_lock, protocol, quality, sha, verify_source


def initialize(store):
    frozen = {'pilot_id':protocol()['pilot_id'], 'protocol_sha256':sha((ROOT/'protocol.json').read_bytes()),
              'source_lock_sha256':verify_source(), 'production_paper_activation':False}
    with store.transaction():
        store.event('initialize', frozen, 'initialize')


def export_status(store):
    result = quality(store)
    health = store.directory/'collector_health.json'
    result['collector'] = json.loads(health.read_text()) if health.exists() else {'status':'not_started'}
    if 'received_at' in result['collector']:
        result['collector']['heartbeat_age_seconds'] = (now_ms()-result['collector']['received_at'])/1000
        if result['collector']['status'] == 'collecting' and result['collector']['heartbeat_age_seconds'] > 90:
            result['collector']['status'] = 'stale_or_stopped'
    atomic_json(ROOT/'results/status.json', result)
    for name, header in [('forward_predictions.csv','recorded_at,coin,A0_price,A1_funding,A2_flow,equal,fit_hash'),
                         ('simulated_trades.csv','recorded_at,coin,account,quantity,price,fee,prediction_hash')]:
        path = ROOT/'results'/name
        if not path.exists():
            path.write_text(header+'\n')
    return result


def history_manifest(store):
    import pandas as pd
    cutoff = int(pd.Timestamp(protocol()['history']['initial_end_exclusive_utc']).timestamp()*1000)
    result = {'cutoff_exclusive':iso(cutoff), 'assets':{}}
    for coin in COINS:
        bars = [r for r in store.records('candle',coin) if int(r['T']) < cutoff]
        funding = [r for r in store.records('funding',coin) if int(r['time']) < cutoff]
        result['assets'][coin] = {'candle_rows':len(bars), 'candles_sha256':sha(bars),
                                 'funding_rows':len(funding), 'funding_sha256':sha(funding)}
    return result


def bootstrap(store):
    old = store.latest_event('history_frozen')
    if old:
        if history_manifest(store) != old['payload']:
            raise ValueError('Historical diagnostic sample changed')
        return old['payload']
    api = Info(store); access = {'generated_at':iso(), 'no_credentials':True, 'orders_submitted':0}
    for net in ('mainnet','testnet'):
        try:
            meta, contexts = api.post({'type':'metaAndAssetCtxs'},testnet=net=='testnet')
            names = [a['name'] for a in meta['universe']]
            access[net] = {'success':True, 'assets':{c:contexts[names.index(c)] for c in COINS}}
        except Exception as exc:
            access[net] = {'success':False, 'error':str(exc)}
    atomic_json(ROOT/'results/access_probe.json',access)
    acquire(store, initial=True)
    manifest = history_manifest(store)
    with store.transaction():
        store.event('history_frozen',manifest,'history_frozen')
    atomic_json(ROOT/'results/history_manifest.json',manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['bootstrap','refresh','diagnostic','stream','start','stop','side-check','status','verify'])
    parser.add_argument('--seconds',type=int)
    args = parser.parse_args()
    store = Store(); initialize(store)
    try:
        if args.command == 'stream':
            from collector import collect
            result = collect(store,args.seconds)
        elif args.command == 'start':
            from collector import start
            result = start(store)
        elif args.command == 'stop':
            (store.directory/'collector.stop').write_text(iso())
            result = {'status':'stop_requested'}
        else:
            with process_lock(store.directory/'maintenance.lock'):
                if args.command == 'bootstrap':
                    result = bootstrap(store); export_status(store)
                elif args.command == 'refresh':
                    acquire(store); result = export_status(store)
                elif args.command == 'diagnostic':
                    frozen = store.latest_event('history_frozen')
                    if not frozen or frozen['payload'] != history_manifest(store):
                        raise ValueError('Run/verify the frozen historical sample first')
                    from diagnostic import run
                    result = run(store)
                elif args.command == 'side-check':
                    from collector import validate_sides
                    result = validate_sides(store)
                    atomic_json(ROOT/'results/side_validation.json',result); export_status(store)
                elif args.command == 'verify':
                    result = store.checkpoint(full=True)
                else:
                    result = export_status(store)
        print(json.dumps(result,indent=2,allow_nan=False))
    finally:
        store.close()


if __name__ == '__main__':
    main()
