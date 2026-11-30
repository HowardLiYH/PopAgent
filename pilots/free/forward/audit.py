"""Atomic, idempotent paper records. No broker or exchange-order client."""
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import sqlite3


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


class Store:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(self.path,isolation_level=None,timeout=10)
        self.db.row_factory=sqlite3.Row
        self.db.executescript('''
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=FULL;
        CREATE TABLE IF NOT EXISTS events (
          seq INTEGER PRIMARY KEY,event_id TEXT UNIQUE NOT NULL,kind TEXT NOT NULL,
          recorded_at TEXT NOT NULL,payload TEXT NOT NULL,previous_hash TEXT NOT NULL,hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS observations (
          symbol TEXT,kind TEXT,time TEXT,payload TEXT,received_at TEXT,hash TEXT,
          PRIMARY KEY(symbol,kind,time));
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

    def append(self,event_id,kind,payload,recorded_at=None):
        encoded=canonical(payload)
        old=self.db.execute('SELECT * FROM events WHERE event_id=?',(event_id,)).fetchone()
        if old:
            if old['kind']!=kind or old['payload']!=encoded:
                raise ValueError('Conflicting immutable event: '+event_id)
            return old['hash']
        last=self.db.execute('SELECT hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        previous=last['hash'] if last else '0'*64
        recorded_at=recorded_at or utcnow()
        h=digest(dict(event_id=event_id,kind=kind,recorded_at=recorded_at,payload=payload,previous_hash=previous))
        self.db.execute('INSERT INTO events(event_id,kind,recorded_at,payload,previous_hash,hash) VALUES(?,?,?,?,?,?)',
                        (event_id,kind,recorded_at,encoded,previous,h))
        return h

    def get(self,event_id):
        row=self.db.execute('SELECT * FROM events WHERE event_id=?',(event_id,)).fetchone()
        return self.decode(row) if row else None

    @staticmethod
    def decode(row):
        value=dict(row);value['payload']=json.loads(value['payload']);return value

    def events(self,kind=None):
        sql='SELECT * FROM events';args=()
        if kind:sql+=' WHERE kind=?';args=(kind,)
        return [self.decode(r) for r in self.db.execute(sql+' ORDER BY seq',args)]

    def account(self,name):
        for row in reversed(self.events('account')):
            if row['payload']['account']==name:return row['payload']
        raise ValueError('Uninitialized account: '+name)

    def observe(self,symbol,kind,time,payload,received_at):
        old=self.db.execute('SELECT payload FROM observations WHERE symbol=? AND kind=? AND time=?',(symbol,kind,time)).fetchone()
        encoded=canonical(payload)
        if old:
            if old['payload']!=encoded:raise ValueError('Provider revised an already observed record')
            return
        h=digest(dict(symbol=symbol,kind=kind,time=time,payload=payload,received_at=received_at))
        self.db.execute('INSERT INTO observations VALUES(?,?,?,?,?,?)',(symbol,kind,time,encoded,received_at,h))

    def observations(self,symbol,kind):
        rows=self.db.execute('SELECT * FROM observations WHERE symbol=? AND kind=? ORDER BY time',(symbol,kind))
        return [self.decode(r) for r in rows]

    def verify(self):
        previous='0'*64
        for r in self.events():
            assert r['previous_hash']==previous,'Broken event chain'
            h=digest({k:r[k] for k in ('event_id','kind','recorded_at','payload','previous_hash')})
            assert h==r['hash'],'Changed event'
            previous=h
        for row in self.db.execute('SELECT * FROM observations'):
            r=self.decode(row)
            assert digest({k:r[k] for k in ('symbol','kind','time','payload','received_at')})==r['hash'],'Changed observation'
        return dict(events=self.db.execute('SELECT COUNT(*) FROM events').fetchone()[0],head_hash=previous,
                    observations=self.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0])

    def close(self):self.db.close()


@contextmanager
def process_lock(directory):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    with (directory/'runner.lock').open('a') as handle:
        try:fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise RuntimeError('Another paper runner is active')
        try:yield
        finally:fcntl.flock(handle,fcntl.LOCK_UN)
