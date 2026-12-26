#!/usr/bin/env python3
import argparse
import datetime as dt
import hashlib
import json
import re
import urllib.request
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / 'data/input_manifest.json').read_text())
START = dt.date(2021, 9, 27)
END = dt.date(2022, 1, 13)
EXCLUDED = {dt.date(2021, 11, 4)}
SYMBOL_RE = re.compile(r'^NIFTY(\d{2}[A-Z]{3}\d{2})(\d+)(CE|PE)$')
COLUMNS = ['date', 'time', 'symbol', 'open', 'high', 'low', 'close', 'oi', 'volume', 'timestamp', 'trading_day', 'strike', 'option_type', 'expiry']


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def fetch(record, directory):
    target = directory / record['name']
    if not target.exists():
        request = urllib.request.Request(record['url'], headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=120) as response, target.with_suffix('.part').open('wb') as handle:
            handle.write(response.read())
        target.with_suffix('.part').replace(target)
    if target.stat().st_size != record['bytes'] or sha256(target) != record['sha256']:
        raise ValueError(f'hash/byte mismatch: {target}')
    return target


def parse_kaggle(path):
    frame = pd.read_csv(path)
    frame['timestamp'] = pd.to_datetime(frame['date'] + ' ' + frame['time'])
    parsed = frame['symbol'].str.extract(SYMBOL_RE)
    if parsed.isna().any().any():
        raise ValueError(f'unparsed symbol in {path}')
    frame['expiry'] = pd.to_datetime(parsed[0], format='%d%b%y').dt.strftime('%Y-%m-%d')
    frame['strike'] = parsed[1].astype(int)
    frame['option_type'] = parsed[2]
    frame['trading_day'] = frame['date']
    return frame.reindex(columns=COLUMNS)


def read_hf(path):
    frame = pq.ParquetFile(path).read().to_pandas().drop_duplicates().copy()
    frame['day'] = pd.to_datetime(frame['trading_day']).dt.date
    frame = frame[(frame['day'] >= START) & (frame['day'] <= END) & ~frame['day'].isin(EXCLUDED)].copy()
    frame['timestamp'] = pd.to_datetime(frame['timestamp']).dt.tz_convert('Asia/Kolkata').dt.tz_localize(None)
    frame['symbol'] = 'NIFTY' + pd.to_datetime(frame['expiry']).dt.strftime('%d%b%y').str.upper() + frame['strike'].astype(str) + frame['option_type']
    frame['date'] = frame['timestamp'].dt.strftime('%Y-%m-%d')
    frame['time'] = frame['timestamp'].dt.strftime('%H:%M:%S')
    frame = frame.rename(columns={'open_interest': 'oi'})
    return frame.reindex(columns=COLUMNS)


def write_day(output, day, frame):
    target = output / f'{day}.parquet'
    if target.exists():
        frame = pd.concat([pq.ParquetFile(target).read().to_pandas(), frame], ignore_index=True)
    frame = frame.drop_duplicates().reindex(columns=COLUMNS)
    pq.write_table(pa.Table.from_pandas(frame, preserve_index=False), target, compression='snappy')


def merge_kaggle(output, kaggle_dir):
    for hf_path in sorted(output.glob('*.parquet')):
        day = dt.date.fromisoformat(hf_path.stem)
        kaggle_path = kaggle_dir / f'nifty_options_{day.day:02d}_{day.month:02d}_{day.year}.csv'
        if not kaggle_path.exists():
            continue
        hf = pq.ParquetFile(hf_path).read().to_pandas()
        kaggle = parse_kaggle(kaggle_path)
        keys = kaggle[['timestamp', 'symbol']].drop_duplicates()
        hf = hf.merge(keys.assign(_kaggle=True), on=['timestamp', 'symbol'], how='left')
        hf = hf[hf['_kaggle'].isna()].drop(columns='_kaggle')
        combined = pd.concat([hf, kaggle.reindex(columns=COLUMNS)], ignore_index=True)
        combined = combined.drop_duplicates(['timestamp', 'symbol'], keep='last').reindex(columns=COLUMNS)
        pq.write_table(pa.Table.from_pandas(combined, preserve_index=False), hf_path, compression='snappy')
    hf_days = {path.stem for path in output.glob('*.parquet')}
    for kaggle_path in sorted(kaggle_dir.glob('*.csv')):
        match = re.search(r'_(\d{2})_(\d{2})_(\d{4})\.csv$', kaggle_path.name)
        if not match:
            continue
        day = dt.date(int(match.group(3)), int(match.group(2)), int(match.group(1)))
        if day.isoformat() in hf_days or day in EXCLUDED:
            continue
        frame = parse_kaggle(kaggle_path)
        pq.write_table(pa.Table.from_pandas(frame, preserve_index=False), output / f'{day}.parquet', compression='snappy')


def coverage(output):
    rows = []
    for path in sorted(output.glob('*.parquet')):
        frame = pq.ParquetFile(path).read(columns=['trading_day', 'expiry', 'symbol', 'timestamp', 'strike', 'option_type']).to_pandas()
        rows.append({
            'date': path.stem,
            'rows': len(frame),
            'labels': sorted(frame['expiry'].unique().tolist()),
            'contracts': int(frame[['strike', 'option_type', 'expiry']].drop_duplicates().shape[0]),
            'first': str(frame['timestamp'].min()),
            'last': str(frame['timestamp'].max()),
            'key_duplicates': int(frame.duplicated(['timestamp', 'symbol']).sum()),
        })
    (output / 'coverage.json').write_text(json.dumps(rows, indent=2) + '\n')
    if any(row['key_duplicates'] for row in rows):
        raise ValueError('duplicate timestamp/symbol keys remain')
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--hf-dir', type=Path, default=Path('/tmp/hf_multi_expiry_q4/hf'))
    parser.add_argument('--kaggle-dir', type=Path, default=Path('/tmp/otm6/q4/nifty_options'))
    parser.add_argument('--output', type=Path, default=Path('/tmp/hf_multi_expiry_q4/combined'))
    parser.add_argument('--download', action='store_true')
    args = parser.parse_args()
    args.hf_dir.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    for old in args.output.glob('*.parquet'):
        old.unlink()
    records = MANIFEST['hf_files'] + [MANIFEST['hf_index']]
    for record in records:
        path = fetch(record, args.hf_dir) if args.download else args.hf_dir / record['name']
        if not path.exists() or path.stat().st_size != record['bytes'] or sha256(path) != record['sha256']:
            raise ValueError(f'missing or unverified input: {path}; rerun with --download')
    for record in MANIFEST['hf_files']:
        frame = read_hf(args.hf_dir / record['name'])
        for day, group in frame.groupby('trading_day', sort=True):
            write_day(args.output, day, group)
        print(f"prepared {record['name']}: {len(frame)} rows", flush=True)
    merge_kaggle(args.output, args.kaggle_dir)
    rows = coverage(args.output)
    print(json.dumps({'days': len(rows), 'rows': sum(row['rows'] for row in rows), 'key_duplicates': sum(row['key_duplicates'] for row in rows)}, indent=2))


if __name__ == '__main__':
    main()
