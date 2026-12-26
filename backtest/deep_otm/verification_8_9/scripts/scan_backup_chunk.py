#!/usr/bin/env python3
import argparse
import csv
import importlib.util
import json
import os
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

repo = Path(__file__).resolve().parents[4]
root = repo / 'backtest/deep_otm/verification_8_9'
spec = importlib.util.spec_from_file_location('range_reader', root / 'scripts/restore_manish_contracts.py')
range_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(range_module)
backup_ledger = Path(os.environ.get('BHAIRAVA_BACKUP_LEDGER', str(root / 'data/source_audit/monday_2026_all_sessions_audit_28trades_backup.csv')))
with backup_ledger.open() as handle:
    backup = list(csv.DictReader(handle))
for row in backup:
    row['strike'] = int(row['strike'])
    row['start_time'] = row['start_time'][:5]
    row['entry_ts'] = pd.Timestamp(f"{row['date']} {row['start_time']}:00+05:30")
by_date = {}
for row in backup:
    by_date.setdefault(row['date'], []).append(row)


def process_frame(frame, source, output):
    frame = frame.copy()
    frame['date'] = pd.to_datetime(frame['date'] if 'date' in frame else frame['timestamp']).dt.strftime('%Y-%m-%d')
    frame['timestamp'] = pd.to_datetime(frame['timestamp'])
    frame = frame[frame['date'].isin(by_date)]
    found = []
    for date, rows in by_date.items():
        for row in rows:
            candidates = frame[(frame['date'] == date) & (frame['strike'].astype(float) == row['strike']) & (frame['option_type'] == row['opt_type'])]
            for expiry, group in candidates.groupby('expiry'):
                group = group.sort_values('timestamp')
                entry = group[group['timestamp'] == row['entry_ts']]
                if len(entry) != 1 or abs(float(entry['close'].iloc[0]) - float(row['start_px'])) >= 1e-9:
                    continue
                expiry_string = pd.to_datetime(expiry).strftime('%Y-%m-%d')
                filename = f"{source.replace(':', '_')}__{date}_{expiry_string}_{row['strike']}_{row['opt_type']}.csv"
                keep = ['timestamp', 'expiry', 'strike', 'option_type', 'open', 'high', 'low', 'close', 'volume']
                for column in ['date', 'oi', 'trading_symbol']:
                    if column in group:
                        keep.append(column)
                group[keep].to_csv(output / filename, index=False)
                found.append({'date': date, 'strike': row['strike'], 'option_type': row['opt_type'], 'expiry': expiry_string, 'source': source, 'file': filename, 'entry_close': float(entry['close'].iloc[0]), 'bars': len(group), 'first': str(group['timestamp'].min()), 'last': str(group['timestamp'].max())})
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--kind', choices=['original', 'extended', 'addyfu'], required=True)
    parser.add_argument('--groups', required=True)
    parser.add_argument('--output-dir', default='/tmp/deep_gap_search/backup_contracts')
    parser.add_argument('--state', default='/tmp/restore_check/backup_scan_state.json')
    parser.add_argument('--summary', default='')
    parser.add_argument('--addyfu-dir', default=os.environ.get('ADDYFU_PARQUET_DIR', '/tmp/deep_gap_search/addyfu_options'))
    args = parser.parse_args()
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    state_path = Path(args.state)
    state = json.loads(state_path.read_text()) if state_path.exists() else {'processed': [], 'results': []}
    processed = set(state['processed'])
    groups = [] if args.kind == 'addyfu' else [int(value) for value in args.groups.split(',') if value]
    if args.kind == 'addyfu':
        paths = [Path(args.addyfu_dir) / f'options_{date}.parquet' for date in args.groups.split(',')]
        for path in paths:
            key = f'addyfu:{path.name}'
            if key in processed:
                continue
            frame = pq.read_table(path).to_pandas().rename(columns={'ts': 'timestamp', 'opt_type': 'option_type'})
            found = process_frame(frame, key, output)
            state['processed'].append(key)
            state['results'].extend(found)
            print(key, 'rows', len(frame), 'found', len(found), flush=True)
    else:
        remote_name = 'bhairava_remote_download_manifest.json' if args.kind == 'original' else 'bhairava_extended_contract_manifest.json'
        remote = json.loads((root / 'data' / remote_name).read_text())
        url = remote.get('url') or remote.get('source_url')
        size = remote.get('size') or remote.get('remote_bytes')
        columns = ['date', 'expiry', 'strike', 'option_type', 'timestamp', 'open', 'high', 'low', 'close', 'volume'] if args.kind == 'original' else ['timestamp', 'expiry', 'strike', 'option_type', 'open', 'high', 'low', 'close', 'volume', 'oi', 'trading_symbol']
        reader = range_module.HTTPRangeReader(url, size)
        parquet = pq.ParquetFile(reader)
        for group_id in groups:
            key = f'{args.kind}:{group_id}'
            if key in processed:
                continue
            frame = parquet.read_row_group(group_id, columns=columns).to_pandas()
            found = process_frame(frame, key, output)
            state['processed'].append(key)
            state['results'].extend(found)
            state_path.write_text(json.dumps(state, indent=2) + '\n')
            print(key, 'rows', len(frame), 'found', len(found), 'bytes', reader.bytes_downloaded, flush=True)
    state_path.write_text(json.dumps(state, indent=2) + '\n')
    coverage = {}
    for row in backup:
        matches = [item for item in state['results'] if item['date'] == row['date'] and item['strike'] == row['strike'] and item['option_type'] == row['opt_type']]
        coverage[row['date']] = {'strike': row['strike'], 'option_type': row['opt_type'], 'matches': matches}
    summary = {'processed': state['processed'], 'candidate_files': len(state['results']), 'covered_backup_rows': sum(bool(value['matches']) for value in coverage.values()), 'unmatched_dates': [date for date, value in coverage.items() if not value['matches']], 'coverage': coverage}
    summary_path = Path(args.summary) if args.summary else state_path.with_name('backup_scan_summary.json')
    summary_path.write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({key: value for key, value in summary.items() if key != 'coverage'}, indent=2))


if __name__ == '__main__':
    main()
