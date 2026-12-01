"""Optional read-only empirical minute check; does not alter hourly eligibility."""
import json
from data import COINS, ROOT, Info, Store, atomic_json, iso, now_ms, verify_source


def main():
    verify_source(); store=Store(); api=Info(store)
    # Check the penultimate completed minute to allow server aggregation to settle.
    start=(now_ms()//60_000-2)*60_000; end=start+60_000
    result={'generated_at':iso(),'start':iso(start),'end_exclusive':iso(end),'assets':{},
            'role':'empirical minute-level smoke check; not proof of complete hourly history'}
    try:
        for coin in COINS:
            bars=api.post({'type':'candleSnapshot','req':{'coin':coin,'interval':'1m','startTime':start,'endTime':end-1}})
            bars=[b for b in bars if b['t']==start and b['T']==end-1]
            rows=store.db.execute("SELECT payload FROM records WHERE kind='trade' AND coin=? AND time>=? AND time<?",(coin,start,end)).fetchall()
            volume=sum(float(json.loads(r[0])['sz']) for r in rows)
            candle=bars[0] if len(bars)==1 else None
            expected=float(candle['v']) if candle else None
            result['assets'][coin]={'unique_trades':len(rows),'volume':volume,
                 'candle_trades':int(candle['n']) if candle else None,'candle_volume':expected,
                 'passed':bool(candle and len(rows)==int(candle['n']) and abs(volume-expected)<=max(1e-8,1e-6*expected))}
        with store.transaction():store.event('minute_reconciliation',result)
        atomic_json(ROOT/'results/minute_reconciliation.json',result)
        print(json.dumps(result,indent=2))
    finally:store.close()


if __name__=='__main__':main()
