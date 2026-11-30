"""Public Hyperliquid observations with immutable receipts. No exchange client."""
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import time
import urllib.error
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parent
HOUR = 3_600_000
COINS = ('BTC', 'ETH', 'SOL')


def now_ms():
    return time.time_ns() // 1_000_000


def iso(ms=None):
    return datetime.fromtimestamp((now_ms() if ms is None else ms) / 1000, timezone.utc).isoformat()


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


def sha(x):
    return hashlib.sha256(x if isinstance(x, bytes) else canonical(x).encode()).hexdigest()


def atomic_json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    temp.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    temp.replace(path)


def protocol():
    return json.loads((ROOT / 'protocol.json').read_text())


def verify_source():
    lock = json.loads((ROOT / 'source_lock.json').read_text())
    for name, expected in lock.items():
        if sha((ROOT / name).read_bytes()) != expected:
            raise ValueError('Source changed after freeze: ' + name)
    return sha(lock)


@contextmanager
def process_lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


class Store:
    def __init__(self, directory=None):
        self.directory = Path(directory or ROOT / 'state')
        self.directory.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.directory / 'observations.sqlite', timeout=30, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.executescript('''
          PRAGMA journal_mode=WAL;
          PRAGMA synchronous=FULL;
          CREATE TABLE IF NOT EXISTS records(
            kind TEXT,coin TEXT,key TEXT,time INTEGER,received INTEGER,
            payload TEXT,hash TEXT,PRIMARY KEY(kind,coin,key));
          CREATE INDEX IF NOT EXISTS record_time ON records(kind,coin,time);
          CREATE TABLE IF NOT EXISTS events(
            seq INTEGER PRIMARY KEY,id TEXT UNIQUE,kind TEXT,time INTEGER,
            payload TEXT,previous TEXT,hash TEXT);
        ''')

    @contextmanager
    def transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def record(self, kind, coin, key, timestamp, value, received=None):
        encoded = canonical(value)
        row = self.db.execute('SELECT payload FROM records WHERE kind=? AND coin=? AND key=?',
                              (kind, coin, str(key))).fetchone()
        if row:
            if row[0] != encoded:
                raise ValueError(f'Conflicting immutable {kind} {coin} {key}')
            return False
        received = received or now_ms()
        digest = sha([kind, coin, str(key), timestamp, received, value])
        self.db.execute('INSERT INTO records VALUES(?,?,?,?,?,?,?)',
                        (kind, coin, str(key), timestamp, received, encoded, digest))
        return True

    def event(self, kind, value, event_id=None):
        event_id = event_id or uuid.uuid4().hex
        existing = self.db.execute('SELECT * FROM events WHERE id=?', (event_id,)).fetchone()
        if existing:
            if existing['kind'] != kind or existing['payload'] != canonical(value):
                raise ValueError('Conflicting event ' + event_id)
            return existing['hash']
        last = self.db.execute('SELECT hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        previous = last[0] if last else '0' * 64
        timestamp = now_ms()
        digest = sha([event_id, kind, timestamp, value, previous])
        self.db.execute('INSERT INTO events(id,kind,time,payload,previous,hash) VALUES(?,?,?,?,?,?)',
                        (event_id, kind, timestamp, canonical(value), previous, digest))
        return digest

    def records(self, kind, coin):
        return [json.loads(r[0]) for r in self.db.execute(
            'SELECT payload FROM records WHERE kind=? AND coin=? ORDER BY time,key', (kind, coin))]

    def latest_event(self, kind):
        row = self.db.execute('SELECT * FROM events WHERE kind=? ORDER BY seq DESC LIMIT 1', (kind,)).fetchone()
        return {**dict(row), 'payload': json.loads(row['payload'])} if row else None

    def checkpoint(self, full=False):
        previous = '0' * 64
        for r in self.db.execute('SELECT * FROM events ORDER BY seq'):
            if r['previous'] != previous or r['hash'] != sha([r['id'], r['kind'], r['time'], json.loads(r['payload']), previous]):
                raise ValueError('Corrupt event journal')
            previous = r['hash']
        if full:
            for r in self.db.execute('SELECT * FROM records'):
                if r['hash'] != sha([r['kind'], r['coin'], r['key'], r['time'], r['received'], json.loads(r['payload'])]):
                    raise ValueError('Corrupt observation')
            for r in self.db.execute("SELECT payload FROM events WHERE kind='http'"):
                e = json.loads(r[0])
                if e.get('body_sha256'):
                    if sha((self.directory / 'raw' / (e['body_sha256'] + '.json')).read_bytes()) != e['body_sha256']:
                        raise ValueError('Corrupt raw response')
        return {'events': self.db.execute('SELECT count(*) FROM events').fetchone()[0],
                'records': self.db.execute('SELECT count(*) FROM records').fetchone()[0], 'head_hash': previous}

    def disk_bytes(self):
        return sum(p.stat().st_size for p in self.directory.rglob('*') if p.is_file())

    def close(self):
        self.db.close()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('Redirects are forbidden')


class Info:
    ALLOWED = {'metaAndAssetCtxs', 'l2Book', 'candleSnapshot', 'fundingHistory', 'userFillsByTime'}

    def __init__(self, store):
        self.store = store
        self.opener = urllib.request.build_opener(NoRedirect)
        self.last_call = 0.

    def post(self, body, testnet=False):
        if body.get('type') not in self.ALLOWED or (testnet and body['type'] != 'metaAndAssetCtxs'):
            raise ValueError('Only whitelisted public information requests are allowed')
        if 'coin' in body and body['coin'] not in COINS:
            raise ValueError('Unexpected asset')
        url = 'https://api.hyperliquid-testnet.xyz/info' if testnet else 'https://api.hyperliquid.xyz/info'
        time.sleep(max(0., 1.0 - (time.monotonic() - self.last_call)))
        self.last_call = time.monotonic()
        requested = now_ms(); raw = b''; status = None; error = None
        try:
            req = urllib.request.Request(url, data=canonical(body).encode(),
                                         headers={'Content-Type': 'application/json'}, method='POST')
            with self.opener.open(req, timeout=25) as response:
                status = response.status; raw = response.read(20_000_001)
                if len(raw) > 20_000_000:
                    raise ValueError('Oversized response')
            value = json.loads(raw)
        except Exception as exc:
            if isinstance(exc, urllib.error.HTTPError):
                status = exc.code; raw = exc.read(100_000)
            error = f'{type(exc).__name__}: {exc}'
        received = now_ms(); digest = sha(raw)
        raw_dir = self.store.directory / 'raw'; raw_dir.mkdir(exist_ok=True)
        path = raw_dir / (digest + '.json')
        if not path.exists():
            path.write_bytes(raw)
        # Do not export public wallet identifiers from side-validation probes.
        request_public = {k: v for k, v in body.items() if k != 'user'}
        with self.store.transaction():
            self.store.event('http', {'request': request_public, 'url': url, 'requested': requested,
                                      'received': received, 'status': status, 'body_sha256': digest,
                                      'bytes': len(raw), 'error': error})
        if error:
            raise RuntimeError(error)
        return value


def validate_candle(row, coin, end):
    if row['s'] != coin or row['i'] != '1h' or int(row['t']) % HOUR or int(row['T']) != int(row['t']) + HOUR - 1:
        raise ValueError('Unexpected candle identity/time')
    vals = [float(row[k]) for k in ('o', 'h', 'l', 'c', 'v')]
    if not all(math.isfinite(v) for v in vals) or min(vals[:4]) <= 0 or vals[4] < 0 or int(row['n']) < 0:
        raise ValueError('Invalid candle numbers')
    o, h, l, c, _ = vals
    if h < max(o, l, c) or l > min(o, h, c):
        raise ValueError('Inconsistent OHLC')
    return int(row['T']) < min(end, now_ms())


def funding_pages(api, coin, start, end):
    cursor = start; rows = []
    for _ in range(100):
        page = api.post({'type': 'fundingHistory', 'coin': coin, 'startTime': cursor, 'endTime': end - 1})
        if not page:
            return rows
        times = [int(r['time']) for r in page]
        if times != sorted(set(times)) or min(times) < cursor or max(times) >= end:
            raise ValueError('Nonmonotone/out-of-range funding pagination')
        rows.extend(page)
        cursor = max(times) + 1
        if cursor >= end:
            return rows
    raise ValueError('Funding pagination limit exceeded')


def acquire(store, initial=False):
    p = protocol(); api = Info(store)
    end = int(datetime.fromisoformat(p['history']['initial_end_exclusive_utc'].replace('Z', '+00:00')).timestamp() * 1000) if initial else now_ms() // HOUR * HOUR
    days = p['history']['requested_days']
    for coin in COINS:
        latest = store.db.execute("SELECT max(time) FROM records WHERE kind='candle' AND coin=?", (coin,)).fetchone()[0]
        start = end - days * 24 * HOUR if initial or latest is None else max(end - days * 24 * HOUR, latest - 48 * HOUR)
        bars = api.post({'type': 'candleSnapshot', 'req': {'coin': coin, 'interval': '1h', 'startTime': start, 'endTime': end - 1}})
        with store.transaction():
            for r in bars:
                if validate_candle(r, coin, end) and start <= int(r['t']) < end:
                    store.record('candle', coin, r['t'], int(r['t']), r)
        funding_start = min((int(r['t']) for r in bars), default=start) - 2 * HOUR
        fund = funding_pages(api, coin, funding_start, end)
        with store.transaction():
            for r in fund:
                t = int(r['time']); rate = float(r['fundingRate'])
                if r['coin'] != coin or not math.isfinite(rate) or abs(t - round(t / HOUR) * HOUR) > 60_000:
                    raise ValueError('Invalid funding observation')
                store.record('funding', coin, t, t, r)
            store.event('acquire', {'coin': coin, 'start': start, 'end_exclusive': end,
                                    'returned_candles': len(bars), 'returned_funding': len(fund), 'initial': initial})
        print(f'{coin}: {len(bars)} candles; {len(fund)} funding events', flush=True)


def ingest_trade(store, row, received=None):
    coin = row['coin']; t = int(row['time'])
    if coin not in COINS or row['side'] not in ('A', 'B') or not isinstance(row['tid'], int):
        raise ValueError('Invalid trade identity')
    if any(not math.isfinite(float(row[k])) or float(row[k]) <= 0 for k in ('px', 'sz')):
        raise ValueError('Invalid trade numeric fields')
    return store.record('trade', coin, f"{t}:{row['tid']}", t, row, received)


def flow_hours(store, coin):
    bars = {int(r['t']): r for r in store.records('candle', coin)}
    out = []
    rows = store.db.execute('''SELECT (time / ?) * ? AS hour,count(*) AS n,
       sum(CAST(json_extract(payload,'$.sz') AS REAL)) AS v,
       sum(CASE WHEN json_extract(payload,'$.side')='B' THEN CAST(json_extract(payload,'$.sz') AS REAL) ELSE 0 END) AS buy
       FROM records WHERE kind='trade' AND coin=? GROUP BY hour ORDER BY hour''', (HOUR, HOUR, coin))
    for r in rows:
        bar = bars.get(r['hour']); expected = float(bar['v']) if bar else None
        complete = bool(bar and r['n'] == int(bar['n']) and abs(r['v'] - expected) <= max(1e-8, 1e-6 * expected))
        out.append({'time': r['hour'], 'trades': r['n'], 'volume': r['v'], 'buy_volume_candidate': r['buy'],
                    'candle_trades': int(bar['n']) if bar else None, 'candle_volume': expected,
                    'volume_count_reconciled': complete})
    return out


def quality(store):
    side = store.latest_event('side_validation')
    side_ok = bool(side and side['payload'].get('passed'))
    result = {'generated_at': iso(), 'side_semantics_validated': side_ok, 'assets': {}}
    for coin in COINS:
        bars = store.records('candle', coin); funds = store.records('funding', coin)
        times = [int(x['t']) for x in bars]; ft = [round(int(x['time']) / HOUR) * HOUR for x in funds]
        flow = flow_hours(store, coin)
        gaps = sum(max(0, (b-a)//HOUR-1) for a, b in zip(times, times[1:]))
        fgaps = sum(max(0, (b-a)//HOUR-1) for a, b in zip(ft, ft[1:]))
        result['assets'][coin] = {'closed_candles': len(bars), 'first': iso(times[0]) if times else None,
             'last': iso(times[-1]) if times else None, 'missing_candle_hours': gaps,
             'funding_events': len(funds), 'missing_funding_hours': fgaps,
             'duplicate_canonical_funding_hours': len(ft)-len(set(ft)),
             'recorded_trades': sum(x['trades'] for x in flow),
             'reconciled_flow_hours': sum(x['volume_count_reconciled'] for x in flow),
             'usable_flow_hours': sum(x['volume_count_reconciled'] for x in flow) if side_ok else 0,
             'flow_hours': flow}
    result['full_model_paper_status'] = 'GATED_DATA_FEASIBILITY'
    result['blocking_reasons'] = ['5000 complete matched training rows not established',
                                  'Historical settlement oracle evidence not established',
                                  'Separate full-model forward protocol not yet activated']
    if not side_ok:
        result['blocking_reasons'].append('Trade side semantics not yet validated against crossed public fills')
    result['forward_predictions'] = 0; result['simulated_trades'] = 0
    result['provider_spend_usd'] = 0; result['local_bytes'] = store.disk_bytes()
    result['checkpoint'] = store.checkpoint()
    return result
