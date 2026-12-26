import csv
import datetime as dt
import json
import os
import re
import statistics
from pathlib import Path

ROOT = Path(os.environ.get('OTM6_ROOT', '/tmp/otm6'))
DATA = Path(os.environ.get('OTM6_DATA', str(ROOT / 'data')))
OFFICIAL = Path(os.environ.get('OTM6_OFFICIAL', str(ROOT / 'official')))
RESULTS = Path(os.environ.get('OTM6_RESULTS', str(ROOT / 'results')))
SYMBOL_RE = re.compile(r'^NIFTY(\d{2}[A-Z]{3}\d{2})(\d+)(CE|PE)$')


def read_official(path):
    rows = []
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.reader(handle)
        headers = [value.strip() for value in next(reader)]
        for values in reader:
            if len(values) < len(headers):
                continue
            row = {headers[index]: values[index].strip() for index in range(len(headers))}
            if row.get('INSTRUMENT') in ('FUTIDX', 'OPTIDX') and row.get('SYMBOL') == 'NIFTY':
                rows.append(row)
    return rows


def parse_symbol(symbol):
    match = SYMBOL_RE.match(symbol)
    if not match:
        raise ValueError(symbol)
    expiry, strike, option_type = match.groups()
    return dt.datetime.strptime(expiry, '%d%b%y').date(), int(strike), option_type


def kaggle_option_stats(path, symbol):
    high = low = None
    with path.open(newline='') as handle:
        for row in csv.DictReader(handle):
            if row['symbol'] != symbol:
                continue
            value_high = float(row['high'])
            value_low = float(row['low'])
            high = value_high if high is None else max(high, value_high)
            low = value_low if low is None else min(low, value_low)
    return high, low


def kaggle_futures_stats(path):
    high = low = None
    with path.open(newline='') as handle:
        for row in csv.DictReader(handle):
            value_high = float(row['high'])
            value_low = float(row['low'])
            high = value_high if high is None else max(high, value_high)
            low = value_low if low is None else min(low, value_low)
    return high, low


def main():
    official_by_date = {}
    for path in OFFICIAL.glob('fo*bhav.csv'):
        day = dt.datetime.strptime(path.name[2:11], '%d%b%Y').date()
        official_by_date[day] = read_official(path)
    trades = []
    for name in ('fixed_shift0_trades.csv', 'fixed_shift1_trades.csv'):
        with (RESULTS / name).open(newline='') as handle:
            for row in csv.DictReader(handle):
                trades.append((name, row))
    output = {'sessions': [], 'trades': [], 'futures': []}
    for day in sorted(official_by_date):
        rows = official_by_date[day]
        option_rows = [row for row in rows if row['INSTRUMENT'] == 'OPTIDX']
        future_rows = [row for row in rows if row['INSTRUMENT'] == 'FUTIDX']
        current_expiry_rows = [row for row in option_rows if dt.datetime.strptime(row['EXPIRY_DT'], '%d-%b-%Y').date() == day]
        underlying_settle = float(current_expiry_rows[0]['SETTLE_PR']) if current_expiry_rows else None
        lot_values = []
        for row in option_rows:
            try:
                contracts = float(row['CONTRACTS'])
                value_lakh = float(row['VAL_INLAKH'])
            except ValueError:
                continue
            if underlying_settle and contracts:
                lot = value_lakh * 100000 / (underlying_settle * contracts)
                if 1 <= lot <= 200:
                    lot_values.append(lot)
        output['sessions'].append({
            'date': day.isoformat(),
            'official_option_rows': len(option_rows),
            'official_futures_rows': len(future_rows),
            'underlying_settle': underlying_settle,
            'underlying_settle_values': sorted({row['SETTLE_PR'] for row in current_expiry_rows}),
            'derived_lot_median': round(statistics.median(lot_values), 4) if lot_values else None,
            'derived_lot_min': round(min(lot_values), 4) if lot_values else None,
            'derived_lot_max': round(max(lot_values), 4) if lot_values else None,
            'lot_sample_count': len(lot_values),
        })
        futures_path = DATA / f'nifty_fut_{day.day:02d}_{day.month:02d}_{day.year}.csv'
        kaggle_high, kaggle_low = kaggle_futures_stats(futures_path)
        for row in future_rows:
            expiry = dt.datetime.strptime(row['EXPIRY_DT'], '%d-%b-%Y').date()
            official_high = float(row['HIGH'])
            official_low = float(row['LOW'])
            output['futures'].append({
                'date': day.isoformat(),
                'expiry': expiry.isoformat(),
                'official_high': official_high,
                'official_low': official_low,
                'kaggle_high': kaggle_high,
                'kaggle_low': kaggle_low,
                'high_match': abs(kaggle_high - official_high) < 0.001,
                'low_match': abs(kaggle_low - official_low) < 0.001,
            })
    for name, trade in trades:
        day = dt.date.fromisoformat(trade['date'])
        expiry, strike, option_type = parse_symbol(trade['symbol'])
        option_path = DATA / f'nifty_options_{day.day:02d}_{day.month:02d}_{day.year}.csv'
        high, low = kaggle_option_stats(option_path, trade['symbol'])
        matches = []
        lot_estimates = []
        for row in official_by_date[day]:
            if row['INSTRUMENT'] != 'OPTIDX':
                continue
            official_expiry = dt.datetime.strptime(row['EXPIRY_DT'], '%d-%b-%Y').date()
            if official_expiry != expiry or int(float(row['STRIKE_PR'])) != strike or row['OPTION_TYP'] != option_type:
                continue
            official_high = float(row['HIGH'])
            official_low = float(row['LOW'])
            settle = float(row['SETTLE_PR'])
            contracts = float(row['CONTRACTS'])
            value_lakh = float(row['VAL_INLAKH'])
            lot = value_lakh * 100000 / (settle * contracts) if settle and contracts else None
            matches.append({
                'official_high': official_high,
                'official_low': official_low,
                'high_match': abs(high - official_high) < 0.001,
                'low_match': abs(low - official_low) < 0.001,
                'official_settle': settle,
                'kaggle_high': high,
                'kaggle_low': low,
                'derived_lot': round(lot, 4) if lot else None,
            })
            if lot:
                lot_estimates.append(lot)
        output['trades'].append({
            'variant': name,
            'date': day.isoformat(),
            'symbol': trade['symbol'],
            'kaggle_high': high,
            'kaggle_low': low,
            'official_matches': matches,
            'derived_lot_values': lot_estimates,
        })
    futures_path = DATA / 'nifty_fut_14_10_2021.csv'
    output['summary'] = {
        'trade_checks': len(output['trades']),
        'trades_with_official_match': sum(bool(item['official_matches']) for item in output['trades']),
        'trades_with_high_low_match': sum(any(m['high_match'] and m['low_match'] for m in item['official_matches']) for item in output['trades']),
        'derived_lot_values': sorted({round(value, 4) for item in output['trades'] for value in item['derived_lot_values']}),
        'futures_rows_checked': len(output['futures']),
        'futures_with_high_low_match': sum(item['high_match'] and item['low_match'] for item in output['futures']),
    }
    (RESULTS / 'official_verification.json').write_text(json.dumps(output, indent=2))
    print(json.dumps(output['summary'], indent=2))
    for item in output['trades']:
        print(item['variant'], item['date'], item['symbol'], item['official_matches'], item['derived_lot_values'])


if __name__ == '__main__':
    main()
