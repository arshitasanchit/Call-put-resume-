import csv
import datetime as dt
import json
import os
from pathlib import Path

ROOT = Path(os.environ.get('OTM6_ROOT', '/tmp/otm6'))
DATA = Path(os.environ.get('OTM6_DATA', str(ROOT / 'data')))
RESULTS = Path(os.environ.get('OTM6_RESULTS', str(ROOT / 'results')))
REPO = Path(os.environ.get('OTM6_REPO', '/workspace/github__arshitasanchit__Call-put-resume-'))
SESSIONS = [
    dt.date(2021, 10, 14), dt.date(2021, 10, 21), dt.date(2021, 10, 28),
    dt.date(2021, 11, 3), dt.date(2021, 11, 11), dt.date(2021, 11, 18),
    dt.date(2021, 11, 25), dt.date(2021, 12, 2), dt.date(2021, 12, 9),
    dt.date(2021, 12, 16), dt.date(2021, 12, 23), dt.date(2021, 12, 30),
]


def read_csv(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))


def first_breakout(day, shift):
    path = DATA / f'nifty_fut_{day.day:02d}_{day.month:02d}_{day.year}.csv'
    rows = read_csv(path)
    values = []
    for row in rows:
        stamp = dt.datetime.fromisoformat(row['date'] + ' ' + row['time']) + dt.timedelta(minutes=shift)
        values.append((stamp, float(row['high']), float(row['low'])))
    values.sort()
    pre = [value for value in values if value[0] < dt.datetime.combine(day, dt.time(14, 0))]
    high = max(value[1] for value in pre)
    low = min(value[2] for value in pre)
    for stamp, bar_high, bar_low in values:
        if dt.datetime.combine(day, dt.time(14, 0)) <= stamp <= dt.datetime.combine(day, dt.time(15, 29)):
            if bar_high > high or bar_low < low:
                return stamp.isoformat(sep=' ')
    return None


def main():
    original = [row for row in read_csv(REPO / 'backtest/deep_otm/source/expiry_lottery.csv') if row['date'] in {day.isoformat() for day in SESSIONS}]
    output = {'original_trades': original, 'variants': {}, 'breakout_ledger': []}
    for day in SESSIONS:
        output['breakout_ledger'].append({
            'date': day.isoformat(),
            'raw_first_breakout': first_breakout(day, 0),
            'f1_plus1_first_breakout': first_breakout(day, 1),
        })
    for name in ('fixed_shift0', 'fixed_shift1', 'official_shift0', 'official_shift1'):
        trades = read_csv(RESULTS / f'{name}_trades.csv')
        exact = []
        exact_price_time = []
        symbol_matches = []
        for old in original:
            for new in trades:
                if old['date'] == new['date'] and old['symbol'] == new['symbol']:
                    symbol_matches.append(old['date'])
                    fields = ('entry_time', 'exit_time', 'side', 'entry_px', 'exit_px', 'exit_reason', 'qty', 'net_pnl')
                    price_time_fields = ('entry_time', 'exit_time', 'side', 'entry_px', 'exit_px', 'exit_reason')
                    if all(old[field] == new[field] for field in price_time_fields):
                        exact_price_time.append(old['date'])
                    if all(old[field] == new[field] for field in fields):
                        exact.append(old['date'])
        original_keys = {(row['date'], row['symbol']) for row in original}
        result_keys = {(row['date'], row['symbol']) for row in trades}
        output['variants'][name] = {
            'trades': len(trades),
            'wins': sum(float(row['net_pnl']) > 0 for row in trades),
            'losses': sum(float(row['net_pnl']) < 0 for row in trades),
            'net_pnl': round(sum(float(row['net_pnl']) for row in trades), 2),
            'original_symbol_date_matches': len(symbol_matches),
            'exact_original_matches': len(exact),
            'exact_original_dates': exact,
            'exact_price_time_matches': len(exact_price_time),
            'exact_price_time_dates': exact_price_time,
            'result_only': [
                {'date': row['date'], 'symbol': row['symbol'], 'entry_time': row['entry_time'], 'net_pnl': row['net_pnl']}
                for row in trades if (row['date'], row['symbol']) not in original_keys
            ],
            'original_only': [
                {'date': row['date'], 'symbol': row['symbol']}
                for row in original if (row['date'], row['symbol']) not in result_keys
            ],
        }
    (RESULTS / 'original_comparison.json').write_text(json.dumps(output, indent=2))
    print(json.dumps(output['variants'], indent=2))
    print(json.dumps(output['breakout_ledger'], indent=2))


if __name__ == '__main__':
    main()
