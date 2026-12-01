# Source attribution and use

Native Binance Vision USD-M hourly klines and funding-rate archives for BTCUSDT,
XAUUSDT, XAGUSDT, NVDAUSDT and SPYUSDT, September 2026; BTC funding-history REST
cross-check. Retrieved December 1, 2026. [Dataset terms v1.0](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md).

Data-derived coverage and schema summaries are attributed to Binance and shared
under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), subject
to the source's non-commercial and third-party restrictions. Changes: integrity,
coverage and event-schema checks only. No endorsement or profitability claim.
This notice does not relicense the repository or original audit code.

Raw responses remain ignored locally at `.evidence/xc-20261201/market/`. The
frozen request plan and receipt hashes identify every object. Downloading an object
with a different hash is a different revision, not a successful exact restoration.
No TradFi index, mark, vendor-reference or underlying cash history was acquired.
The public native-archive use finding does not clear those other categories, paid
feeds, commercial use or any right to trade.

Offline reproduction from the retained exact raw bundle:

```sh
python artifacts/v2/xc-history-001/audit_sample.py \
  .evidence/xc-20261201/market /tmp/xc-history-recheck.json
python artifacts/v2/xc-history-001/check_edge_cases.py
```

`fetch_sample.py` records the bounded acquisition procedure; it is not a standing
job and must not be rerun without a new authorized batch. The presence of an
existing request ledger blocks an implicit rerun. No independent backup/restore
or third-party replication is claimed by retaining local files and hashes.
