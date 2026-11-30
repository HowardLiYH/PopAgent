"""Continuous public trade/context collection. Runs locally while the host is awake."""
import json
import os
import sqlite3
import subprocess
import sys
import time
import websocket
from data import COINS, ROOT, Info, atomic_json, ingest_trade, iso, now_ms, process_lock, protocol, sha, verify_source


class CollectorHalt(RuntimeError):
    pass


def collect(store, seconds=None):
    end = time.monotonic() + seconds if seconds else float('inf')
    state = store.directory; stop = state / 'collector.stop'
    with process_lock(state / 'collector.lock'):
        total = 0; unique = 0; reconnects = 0; last = {}; sampled = {}; chain = '0' * 64
        heartbeat_at = 0.; next_ping = 0.; backoff = 1
        with store.transaction():
            store.event('collector_start', {'pid': os.getpid(), 'source_lock': verify_source()})
        while time.monotonic() < end and not stop.exists():
            ws = None
            try:
                if store.disk_bytes() >= protocol()['budget']['maximum_local_bytes']:
                    raise CollectorHalt('Local 5 GB evidence budget reached; collection stopped without deleting records')
                ws = websocket.create_connection(protocol()['network']['websocket'], timeout=10, redirect_limit=0)
                ws.settimeout(5)
                for coin in COINS:
                    for channel in ('trades', 'activeAssetCtx'):
                        ws.send(json.dumps({'method': 'subscribe', 'subscription': {'type': channel, 'coin': coin}}))
                with store.transaction():
                    store.event('connection_open', {'reconnects': reconnects, 'received_at': now_ms()})
                backoff = 1; next_ping = time.monotonic() + 20; last_receive = time.monotonic()
                while time.monotonic() < end and not stop.exists():
                    try:
                        raw = ws.recv()
                        if not raw:
                            raise ConnectionError('Empty websocket frame')
                        received = now_ms(); last_receive = time.monotonic()
                        chain = sha([chain, sha(raw.encode() if isinstance(raw, str) else raw)])
                        message = json.loads(raw); channel = message.get('channel')
                        with store.transaction():
                            if channel == 'trades':
                                for row in message['data']:
                                    total += 1; unique += int(ingest_trade(store, row, received))
                                    last[row['coin']] = received
                            elif channel == 'activeAssetCtx':
                                row = message['data']; coin = row['coin']
                                if coin not in COINS:
                                    raise ValueError('Unexpected context asset')
                                if received - sampled.get(coin, 0) >= 5_000:
                                    store.record('context', coin, received, received, row, received)
                                    sampled[coin] = received
                            elif channel == 'error':
                                raise ValueError('Subscription rejected: ' + str(message['data']))
                    except websocket.WebSocketTimeoutException:
                        if time.monotonic() - last_receive > 45:
                            raise TimeoutError('No websocket traffic for 45 seconds')
                    if time.monotonic() >= next_ping:
                        ws.send('{"method":"ping"}'); next_ping = time.monotonic() + 20
                    if time.monotonic() >= heartbeat_at:
                        verify_source()
                        report = {'status': 'collecting', 'pid': os.getpid(), 'received_at': now_ms(),
                                  'observed_trade_messages': total, 'unique_trades_added': unique,
                                  'reconnects': reconnects, 'last_trade_received_ms': last,
                                  'stream_prefix_hash': chain, 'local_bytes': store.disk_bytes()}
                        with store.transaction():
                            store.event('collector_heartbeat', report)
                        atomic_json(state / 'collector_health.json', report)
                        heartbeat_at = time.monotonic() + 30
                        if report['local_bytes'] >= protocol()['budget']['maximum_local_bytes']:
                            raise CollectorHalt('Local 5 GB evidence budget reached')
            except (CollectorHalt, ValueError, sqlite3.Error) as exc:
                # Schema/integrity/disk errors require review; do not silently retry them.
                with store.transaction():
                    store.event('collector_halted', {'error': str(exc), 'type': type(exc).__name__})
                atomic_json(state / 'collector_health.json', {'status': 'halted', 'received_at': now_ms(), 'error': str(exc)})
                (state / 'collector.halted').write_text(str(exc))
                raise
            except Exception as exc:
                reconnects += 1
                with store.transaction():
                    store.event('connection_gap', {'error': str(exc), 'type': type(exc).__name__, 'reconnects': reconnects})
                atomic_json(state / 'collector_health.json', {'status': 'reconnecting', 'received_at': now_ms(), 'error': str(exc)})
                time.sleep(min(backoff, max(0, end-time.monotonic()))); backoff = min(30, backoff*2)
            finally:
                if ws is not None:
                    ws.close()
        result = {'status': 'stopped', 'received_at': now_ms(), 'unique_trades_added': unique,
                  'observed_trade_messages': total, 'reconnects': reconnects, 'stream_prefix_hash': chain}
        with store.transaction():
            store.event('collector_stop', result)
        atomic_json(state / 'collector_health.json', result)
        return result


def start(store):
    if (store.directory / 'collector.halted').exists():
        raise RuntimeError('Collector has a persistent halt; inspect the evidence before restarting')
    try:
        with process_lock(store.directory / 'collector.lock'):
            pass
    except BlockingIOError:
        return {'status': 'already_running'}
    if (store.directory / 'collector.stop').exists():
        raise RuntimeError('Collector was explicitly stopped; do not silently restart it')
    env = os.environ.copy()
    env['SSL_CERT_FILE'] = env.get('SSL_CERT_FILE', '/etc/ssl/cert.pem')
    with (store.directory / 'collector.log').open('ab') as log:
        p = subprocess.Popen([sys.executable, str(ROOT / 'pilot.py'), 'stream'], cwd=ROOT,
                             env=env, stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True)
    return {'status': 'started_process_pending_health_check', 'pid': p.pid}


def validate_sides(store):
    """Compare public stream sides to exchange fills explicitly marked crossed/taker."""
    api = Info(store); checks = []
    for side in ('A', 'B'):
        candidates = store.db.execute("SELECT payload FROM records WHERE kind='trade' AND json_extract(payload,'$.side')=? ORDER BY time DESC LIMIT 4", (side,)).fetchall()
        matched = False
        for candidate in candidates:
            trade = json.loads(candidate[0])
            for user in trade.get('users', []):
                fills = api.post({'type': 'userFillsByTime', 'user': user,
                                  'startTime': int(trade['time']) - 1000, 'endTime': int(trade['time']) + 1000,
                                  'aggregateByTime': False})
                for fill in fills:
                    if (fill.get('coin') == trade['coin'] and fill.get('tid') == trade['tid']
                            and int(fill['time']) == int(trade['time']) and fill.get('crossed') is True):
                        passed = fill['side'] == side and float(fill['sz']) == float(trade['sz']) and float(fill['px']) == float(trade['px'])
                        checks.append({'coin': trade['coin'], 'time': trade['time'], 'tid': trade['tid'],
                                       'stream_side': side, 'crossed_fill_side': fill['side'], 'passed': passed})
                        matched = True
                        break
                if matched:
                    break
            if matched:
                break
    passed = len(checks) == 2 and all(c['passed'] for c in checks)
    result = {'passed': passed, 'checks': checks, 'method': 'public matching coin/time/tid/price/size and crossed=true fill; no private credentials',
              'limitation': 'small empirical schema check, not proof of stream completeness'}
    with store.transaction():
        store.event('side_validation', result)
    return result
