"""Only official free public GET endpoints; immutable receipts and history."""
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request
import uuid
import numpy as np
import pandas as pd
from audit import canonical,digest,utcnow

BASE='https://fapi.binance.com'
ALLOWED={'/fapi/v1/time','/fapi/v1/klines','/fapi/v1/markPriceKlines',
         '/fapi/v1/fundingRate','/fapi/v1/fundingInfo','/fapi/v1/premiumIndex','/fapi/v1/ticker/bookTicker'}


class FeedError(RuntimeError):
    def __init__(self,message,status=None):super().__init__(message);self.status=status


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None


class PublicFeed:
    def __init__(self,store,data_dir,clock=utcnow):
        self.store=store;self.directory=Path(data_dir)/'responses';self.directory.mkdir(parents=True,exist_ok=True)
        self.clock=clock;self.opener=urllib.request.build_opener(NoRedirect)

    def get(self,path,**params):
        if path not in ALLOWED:raise ValueError('Non-public or unknown endpoint refused')
        url=BASE+path+('?' + urllib.parse.urlencode(params) if params else '')
        requested=self.clock();code=None;error=None;body=b''
        try:
            with self.opener.open(urllib.request.Request(url,method='GET'),timeout=20) as response:
                code=response.status;body=response.read(5_000_001)
        except urllib.error.HTTPError as e:
            code=e.code;body=e.read(5_000_001);error=f'HTTP {code} from official public endpoint'
        except (urllib.error.URLError,TimeoutError,OSError) as e:error=f'{type(e).__name__}: {e}'
        received=self.clock();h=hashlib.sha256(body).hexdigest();path_out=self.directory/(h+'.body')
        if not path_out.exists():
            with path_out.open('xb') as f:f.write(body)
        with self.store.transaction():
            self.store.append('http:'+uuid.uuid4().hex,'http',dict(url=url,requested_at=requested,received_at=received,
                status=code,body_sha256=h,bytes=len(body),error=error),received)
        if error:raise FeedError(error,code)
        if len(body)>5_000_000:raise FeedError('Public response exceeds size limit')
        try:value=json.loads(body)
        except ValueError:raise FeedError('Non-JSON public response')
        if isinstance(value,dict) and 'code' in value:raise FeedError('Provider error response')
        return value,received

    def check_clock(self,max_skew):
        value,received=self.get('/fapi/v1/time')
        server=pd.Timestamp(value['serverTime'],unit='ms',tz='UTC')
        if abs((server-pd.Timestamp(received)).total_seconds())>max_skew:raise FeedError('Exchange/local clock mismatch')
        return server

    def quote(self,symbol,after,max_age):
        mark,m_received=self.get('/fapi/v1/premiumIndex',symbol=symbol)
        book,b_received=self.get('/fapi/v1/ticker/bookTicker',symbol=symbol)
        if mark['symbol']!=symbol or book['symbol']!=symbol:raise FeedError('Wrong quote symbol')
        mt=pd.Timestamp(mark['time'],unit='ms',tz='UTC');bt=pd.Timestamp(book['time'],unit='ms',tz='UTC')
        now=pd.Timestamp(self.clock());after=pd.Timestamp(after)
        for t,received in ((mt,m_received),(bt,b_received)):
            if t<after or (now-t).total_seconds()>max_age or t>pd.Timestamp(received)+pd.Timedelta(seconds=5):
                raise FeedError('Quote stale, future-dated, or predates the committed prediction')
        bid,ask,mark_price=map(float,(book['bidPrice'],book['askPrice'],mark['markPrice']))
        if not np.isfinite([bid,ask,mark_price]).all() or not 0<bid<=ask or mark_price<=0:
            raise FeedError('Invalid executable-price proxy')
        return dict(symbol=symbol,bid=bid,ask=ask,mid=(bid+ask)/2,mark=mark_price,
                    mark_time=str(mt),quote_time=str(bt),received_at=b_received)


def read_seed(directory,manifest):
    result={};directory=Path(directory)
    for symbol,entry in manifest['symbols'].items():
        frames=[]
        for kind in ('trade','mark','funding'):
            p=directory/entry[kind]['file']
            if hashlib.sha256(p.read_bytes()).hexdigest()!=entry[kind]['sha256']:
                raise ValueError('Changed training seed')
            frames.append(pd.read_parquet(p))
        result[symbol]=tuple(frames)
    return result


def merged_history(store,seed,symbol):
    frames=[];hashes=[]
    for base,kind in zip(seed,('trade','mark','funding')):
        observations=store.observations(symbol,kind);hashes.extend(r['hash'] for r in observations)
        if observations:
            extra=pd.DataFrame([r['payload'] for r in observations],index=pd.DatetimeIndex([r['time'] for r in observations]))
            value=pd.concat([base,extra]).sort_index()
        else:value=base.copy()
        if value.index.has_duplicates:raise ValueError('Duplicate historical observations')
        frames.append(value)
    return (*frames,digest(hashes))


def collect_history(feed,store,seed,symbol,cutoff,interval_hours):
    if interval_hours!=8:raise FeedError('Funding cadence changed; frozen test requires explicit review')
    p,m,f,_=merged_history(store,seed,symbol)
    end=pd.Timestamp(cutoff).floor('h');end_ms=int(end.timestamp()*1000)-1
    for kind,endpoint,existing in [('trade','/fapi/v1/klines',p),('mark','/fapi/v1/markPriceKlines',m)]:
        cursor=int((existing.index[-1]+pd.Timedelta(hours=1)).timestamp()*1000)
        while cursor<=end_ms:
            values,received=feed.get(endpoint,symbol=symbol,interval='1h',startTime=cursor,endTime=end_ms,limit=1000)
            if not isinstance(values,list) or not values:raise FeedError('Missing closed hourly bars')
            batch=[]
            for row in values:
                t=pd.Timestamp(row[0],unit='ms',tz='UTC')
                if row[0]<cursor or row[0]>end_ms or t+pd.Timedelta(hours=1)>end or row[6]>end_ms:
                    raise FeedError('Incomplete, out-of-order or future candle')
                payload=dict(open=float(row[1]),high=float(row[2]),low=float(row[3]),close=float(row[4]))
                if kind=='trade':payload.update(volume=float(row[5]),taker_buy_volume=float(row[9]))
                if not np.isfinite(list(payload.values())).all() or min(payload[k] for k in ('open','high','low','close'))<=0:
                    raise FeedError('Invalid candle values')
                if payload['high']<max(payload['open'],payload['close'],payload['low']) or payload['low']>min(payload['open'],payload['close']):
                    raise FeedError('Invalid candle range')
                if kind=='trade' and not 0<=payload['taker_buy_volume']<=payload['volume']:
                    raise FeedError('Invalid flow units')
                batch.append((str(t),payload))
            with store.transaction():
                for t,payload in batch:store.observe(symbol,kind,t,payload,received)
            next_cursor=int(values[-1][0])+3_600_000
            if next_cursor<=cursor:raise FeedError('Non-advancing candle pagination')
            cursor=next_cursor
    # Include the current funding boundary, but no future event.
    cursor=int(f.index[-1].timestamp()*1000)+1;fund_end=int(pd.Timestamp(feed.clock()).timestamp()*1000)
    while cursor<=fund_end:
        values,received=feed.get('/fapi/v1/fundingRate',symbol=symbol,startTime=cursor,endTime=fund_end,limit=1000)
        if not isinstance(values,list):raise FeedError('Invalid funding history')
        if not values:break
        batch=[]
        for row in values:
            if row['symbol']!=symbol or not cursor<=row['fundingTime']<=fund_end:raise FeedError('Wrong funding event')
            if row.get('rateType','Regular')!='Regular':raise FeedError('Unexpected funding-event type')
            t=pd.Timestamp(row['fundingTime'],unit='ms',tz='UTC')
            payload=dict(last_funding_rate=float(row['fundingRate']),funding_interval_hours=8.,settlement_mark=float(row['markPrice']))
            if not np.isfinite(list(payload.values())).all() or payload['settlement_mark']<=0:raise FeedError('Invalid settlement mark/rate')
            batch.append((str(t),payload))
        with store.transaction():
            for t,payload in batch:store.observe(symbol,'funding',t,payload,received)
        cursor=values[-1]['fundingTime']+1
        if len(values)<1000:break
    p,m,f,input_hash=merged_history(store,seed,symbol)
    grid=pd.date_range(p.index[0],end,freq='h',inclusive='left')
    if not p.index.equals(grid) or not m.index.equals(grid):raise FeedError('Missing/misaligned hourly price history')
    # The earlier seed has its own verified cadence, including SOL's exception.
    recent=f[f.index>=seed[2].index[-1]];rounded=recent.index.round('h')
    if (abs((recent.index-rounded).total_seconds())>60).any() or rounded.has_duplicates:
        raise FeedError('Ambiguous funding timestamps')
    if len(rounded)>1 and not np.all(np.diff(rounded.asi8)==8*3_600_000_000_000):
        raise FeedError('Funding history has a gap or cadence change')
    expected=pd.Timestamp(feed.clock()).floor('8h')
    if rounded[-1]!=expected:raise FeedError('Most recent settlement not yet available')
    return p,m,f,input_hash
