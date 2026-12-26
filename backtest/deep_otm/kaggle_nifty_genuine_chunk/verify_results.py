import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_csv(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))


def metrics(rows):
    values = [float(row['net_pnl']) for row in rows]
    return {
        'trades': len(rows),
        'wins': sum(value > 0 for value in values),
        'losses': sum(value < 0 for value in values),
        'net_pnl': round(sum(values), 2),
    }


def main():
    for name in ('fixed_shift0', 'fixed_shift1', 'official_shift0', 'official_shift1'):
        rows = read_csv(ROOT / 'results' / f'{name}_trades.csv')
        calculated = metrics(rows)
        stored = json.loads((ROOT / 'results' / f'{name}_summary.json').read_text())
        for key, value in calculated.items():
            assert stored[key] == value, (name, key, stored[key], value)
    original = [row for row in read_csv(ROOT.parent / 'source' / 'expiry_lottery.csv') if row['date'] in {
        '2021-10-14', '2021-10-21', '2021-10-28', '2021-11-03', '2021-11-11', '2021-11-18',
        '2021-11-25', '2021-12-02', '2021-12-09', '2021-12-16', '2021-12-23', '2021-12-30',
    }]
    comparison = json.loads((ROOT / 'results' / 'original_comparison.json').read_text())
    for name in ('fixed_shift0', 'fixed_shift1', 'official_shift0', 'official_shift1'):
        rows = read_csv(ROOT / 'results' / f'{name}_trades.csv')
        exact = 0
        price_time = 0
        for old in original:
            for new in rows:
                if old['date'] != new['date'] or old['symbol'] != new['symbol']:
                    continue
                fields = ('entry_time', 'exit_time', 'side', 'entry_px', 'exit_px', 'exit_reason')
                if all(old[field] == new[field] for field in fields):
                    price_time += 1
                if all(old[field] == new[field] for field in fields + ('qty', 'net_pnl')):
                    exact += 1
        assert comparison['variants'][name]['exact_original_matches'] == exact
        assert comparison['variants'][name]['exact_price_time_matches'] == price_time
    assert comparison['variants']['fixed_shift1']['exact_original_matches'] == 6
    assert comparison['variants']['official_shift1']['exact_price_time_matches'] == 6
    official = json.loads((ROOT / 'results' / 'official_verification.json').read_text())
    assert official['summary']['trade_checks'] == 13
    assert official['summary']['trades_with_high_low_match'] == 13
    assert official['summary']['futures_rows_checked'] == 36
    assert official['summary']['futures_with_high_low_match'] == 12
    manifest = json.loads((ROOT / 'source_manifest.json').read_text())
    for record in manifest['source_files']:
        path = ROOT / record['path']
        payload = path.read_bytes()
        assert len(payload) == record['bytes'], record['path']
        assert hashlib.sha256(payload).hexdigest() == record['sha256'], record['path']
    print('VERIFIED: variant metrics, original comparisons, official checks, and source hashes match')


if __name__ == '__main__':
    main()
