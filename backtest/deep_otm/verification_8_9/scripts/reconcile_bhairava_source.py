#!/usr/bin/env python3
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[4]
parser = argparse.ArgumentParser()
parser.add_argument('--source-dir', default=str(REPO / 'backtest/deep_otm/verification_8_9/data/source_audit'))
parser.add_argument('--manifest', default='')
parser.add_argument('--output-dir', required=True)
args = parser.parse_args()
root = Path(args.source_dir)
manifest_path = Path(args.manifest) if args.manifest else root / 'manifest.json'
if manifest_path.exists():
    manifest_data = json.loads(manifest_path.read_text())
    manifest = manifest_data.get('files', []) if isinstance(manifest_data, dict) else manifest_data
else:
    manifest = [{'path': path.name, 'bytes': path.stat().st_size, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(root.glob('*.csv'))]
output = Path(args.output_dir)
output.mkdir(parents=True, exist_ok=True)


def load(name):
    return pd.read_csv(root / name)


def norm_time(value):
    return str(value)[:5]


def norm_date(value):
    return pd.to_datetime(value).strftime('%Y-%m-%d')


def prepare(frame):
    frame = frame.copy()
    if 'opt_type' not in frame and 'strike' in frame:
        frame['opt_type'] = frame['strike'].astype(str).str.extract(r'(CE|PE)$', expand=False)
    if 'strike' in frame:
        frame['strike'] = frame['strike'].astype(str).str.extract(r'(\d+)', expand=False)
    aliases = {'entry_target_px': 'start_px', 'exit_target_px': 'exit_px', 'exit_candle_peak': 'peak_px'}
    for source, target in aliases.items():
        if source in frame and target not in frame:
            frame[target] = frame[source]
    return frame


def compare(left_name, right_name, left_label, right_label):
    left = prepare(load(left_name))
    right = prepare(load(right_name))
    left['date'] = left['date'].map(norm_date)
    right['date'] = right['date'].map(norm_date)
    if 'start_time' not in left and 'window' in left:
        left['start_time'] = left['window'].astype(str).str.split(' - ').str[0]
    if 'start_time' not in right and 'window' in right:
        right['start_time'] = right['window'].astype(str).str.split(' - ').str[0]
    if 'start_time' not in left:
        left['start_time'] = ''
    if 'start_time' not in right:
        right['start_time'] = ''
    left['start_time'] = left['start_time'].map(norm_time)
    right['start_time'] = right['start_time'].map(norm_time)
    merged = left.merge(right, on='date', how='inner', suffixes=('_left', '_right'))
    rows = []
    for _, row in merged.iterrows():
        item = {'date': row['date']}
        for field in ['strike', 'opt_type', 'start_time', 'start_px', 'peak_px', 'exit_px', 'pts_captured', 'max_gain_pct']:
            l = row.get(field + '_left')
            r = row.get(field + '_right')
            item[field + '_left'] = l
            item[field + '_right'] = r
            if field in ['strike']:
                same = pd.notna(l) and pd.notna(r) and int(float(l)) == int(float(r))
            elif field in ['opt_type', 'start_time']:
                same = pd.notna(l) and pd.notna(r) and str(l) == str(r)
            else:
                try:
                    same = pd.notna(l) and pd.notna(r) and abs(float(l) - float(r)) <= 0.02
                except (TypeError, ValueError):
                    same = False
            item[field + '_match'] = bool(same)
        rows.append(item)
    result = {
        'left_file': left_name,
        'right_file': right_name,
        'left_rows': len(left),
        'right_rows': len(right),
        'common_dates': len(merged),
        'left_only_dates': sorted(set(left['date']) - set(right['date'])),
        'right_only_dates': sorted(set(right['date']) - set(left['date'])),
    }
    for field in ['strike', 'opt_type', 'start_time', 'start_px', 'peak_px', 'exit_px', 'pts_captured', 'max_gain_pct']:
        result[field + '_matches'] = sum(row[field + '_match'] for row in rows)
    result['all_key_fields_match'] = sum(all(row[field + '_match'] for field in ['strike', 'opt_type', 'start_time', 'start_px', 'peak_px', 'exit_px']) for row in rows)
    return result, rows


main_name = 'monday_2026_all_sessions_audit.csv'
comparisons = {}
row_sets = {}
for right_name in [
    'monday_2026_continuous_otm2_audit.csv',
    'monday_2026_otm2_audit.csv',
    'monday_2026_near_otm1_audit.csv',
    'monday_2026_all_sessions_audit_28trades_backup.csv',
    'monday_2026_top10_burst_conformance.csv',
    'monday_2026_volume_gamma_audit.csv',
    'monday_2026_24lot_execution_audit.csv',
]:
    result, rows = compare(main_name, right_name, 'main', right_name)
    comparisons['main_vs_' + right_name] = result
    row_sets['main_vs_' + right_name] = rows
for right_name in ['monday_2026_top10_burst_conformance.csv', 'monday_2026_volume_gamma_audit.csv', 'monday_2026_24lot_execution_audit.csv']:
    result, rows = compare('monday_2026_all_sessions_audit_28trades_backup.csv', right_name, 'backup', right_name)
    comparisons['backup_vs_' + right_name] = result
    row_sets['backup_vs_' + right_name] = rows

main = load(main_name)
backup = load('monday_2026_all_sessions_audit_28trades_backup.csv')
nontraded = load('monday_2026_non_traded_audit.csv')
continuous = load('monday_2026_continuous_otm2_audit.csv')
main_bytes = (root / main_name).read_bytes()
continuous_bytes = (root / 'monday_2026_continuous_otm2_audit.csv').read_bytes()
summary = {
    'source_repository': 'ca-manmohan/bhairava-1dte-monday-555',
    'source_commit': '4cb16121fcf9bd97007f493777b5392062a8d2fb',
    'source_tree_url': 'https://github.com/ca-manmohan/bhairava-1dte-monday-555/tree/4cb16121fcf9bd97007f493777b5392062a8d2fb',
    'files': manifest,
    'main_rows': len(main),
    'backup_rows': len(backup),
    'main_and_continuous_byte_identical': main_bytes == continuous_bytes,
    'main_pts_captured_vs_exit_minus_entry_mismatch_count': int(((main['pts_captured'] - (main['exit_px'] - main['start_px'])).abs() > 0.02).sum()),
    'main_max_gain_below_45_count': int((main['max_gain_pct'] < 45).sum()),
    'backup_post_surge_present_count': int(backup['post_surge'].notna().sum()),
    'backup_post_surge_missing_count': int(backup['post_surge'].isna().sum()),
    'main_and_nontraded_overlap_dates': sorted(set(main['date'].map(norm_date)) & set(nontraded['date'].map(norm_date))),
    'comparisons': comparisons,
    'warning': 'These are source-internal ledger consistency checks, not independent market-data validation. Conflicting ledgers and missing causal implementation fail closed.',
}
(output / 'source_reconciliation.json').write_text(json.dumps(summary, indent=2) + '\n')
all_rows = []
for name, rows in row_sets.items():
    for row in rows:
        all_rows.append({'comparison': name, **row})
pd.DataFrame(all_rows).to_csv(output / 'source_reconciliation_rows.csv', index=False)
print(json.dumps(summary, indent=2))
