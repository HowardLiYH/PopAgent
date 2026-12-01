"""Offline schema audit only. Input: the exact local XA receipt bundle. No network."""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path


def audit(raw):
    expected_start = int(datetime(2026, 10, 1, tzinfo=timezone.utc).timestamp() * 1000)
    header = ['open_time', 'open', 'high', 'low', 'close', 'volume', 'close_time',
              'quote_volume', 'count', 'taker_buy_volume', 'taker_buy_quote_volume', 'ignore']
    result = []
    ledger = json.loads((raw / 'request_ledger.json').read_text())
    receipts = {r['name']: r for r in ledger['requests']}
    for symbol in ['BTCUSDT', 'XAUUSDT', 'XAGUSDT', 'NVDAUSDT', 'SPYUSDT']:
        name = f'vision_{symbol}_bars'
        payload = (raw / (name + '.body')).read_bytes()
        sha = hashlib.sha256(payload).hexdigest()
        assert sha == receipts[name]['sha256']
        checksum = (raw / f'vision_{symbol}_checksum.body').read_text().split()
        assert checksum == [sha, f'{symbol}-1h-2026-10-01.zip']
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            members = archive.infolist()
            assert len(members) == 1
            member = members[0]
            assert member.filename == f'{symbol}-1h-2026-10-01.csv'
            assert member.file_size < 1_000_000
            body = archive.read(member)
        parsed = list(csv.reader(io.StringIO(body.decode())))
        assert parsed[0] == header
        rows = parsed[1:]
        assert len(rows) == 24 and all(len(r) == len(header) for r in rows)
        times = [int(r[0]) for r in rows]
        assert times == [expected_start + 3_600_000 * i for i in range(24)]
        for r in rows:
            o, h, l, c, v = map(Decimal, r[1:6])
            assert all(x.is_finite() for x in (o, h, l, c, v))
            assert 0 < l <= min(o, c) <= max(o, c) <= h
            assert v >= 0 and int(r[8]) >= 0
            assert int(r[6]) == int(r[0]) + 3_600_000 - 1
            qv, tv, tqv = (Decimal(r[i]) for i in (7, 9, 10))
            assert all(x.is_finite() and x >= 0 for x in (qv, tv, tqv))
            assert tv <= v and tqv <= qv
        result.append({'symbol': symbol, 'url': receipts[name]['url'],
                       'raw_rows': len(rows), 'schema_usable_rows': len(rows),
                       'missing_expected_hours': 0, 'duplicate_open_times': 0,
                       'zero_volume_rows': sum(Decimal(r[5]) == 0 for r in rows),
                       'first_open_ms': times[0], 'last_close_ms': int(rows[-1][6]),
                       'zip_bytes': len(payload), 'csv_bytes': len(body),
                       'zip_sha256': sha, 'csv_sha256': hashlib.sha256(body).hexdigest(),
                       'provider_checksum_matches': True,
                       'observed_receipt_at': receipts[name]['received_at'],
                       'http_last_modified': receipts[name]['headers']['Last-Modified'],
                       'first_publication_at': None,
                       'prediction_usable_rows': None,
                       'scope': 'native trade bars only; no realized returns/losses/PNL computed'})
    return {'run_id': 'xa-feasibility-001', 'data_license': 'CC BY-NC-SA 4.0; see DATA_LICENSE.md',
            'attribution': 'Binance Vision, 2026-10-01 native USD-M 1h klines; schema summaries by PopAgent',
            'sample_plan_sha256': hashlib.sha256((Path(__file__).parent / 'sample_plan.json').read_bytes()).hexdigest(),
            'symbols': result, 'raw_rows_total': sum(x['raw_rows'] for x in result),
            'matched_hour_slots': 24, 'matched_dates': 1, 'independent_sample_size': None,
            'full_history_coverage': None, 'statistical_power': None}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('raw_root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(audit(args.raw_root), indent=2) + '\n')
    print('5 checksums and 120 native trade-bar schema rows verified; no efficacy calculation')
