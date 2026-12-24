#!/usr/bin/env python3
import csv
import hashlib
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = Path(os.environ.get('GENUINE_REPO', str(ROOT.parents[2])))
RESULTS = Path(os.environ.get('GENUINE_RESULTS', str(ROOT / 'results')))
FIELDS = ['date', 'entry_time', 'exit_time', 'side', 'exit_reason', 'symbol', 'qty', 'orders', 'entry_px', 'exit_px', 'gross_pnl', 'slippage', 'brokerage', 'taxes', 'net_pnl', 'margin']
NUMERIC = {'entry_px', 'exit_px', 'gross_pnl', 'slippage', 'brokerage', 'taxes', 'net_pnl'}
INTEGER = {'qty', 'orders', 'margin'}


def read_rows(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))


def metrics(rows):
    net = [float(row['net_pnl']) for row in rows]
    cumulative = 0.0
    peak = 0.0
    drawdown = 0.0
    for value in net:
        cumulative += value
        peak = max(peak, cumulative)
        drawdown = max(drawdown, peak - cumulative)
    gross_profit = round(sum(value for value in net if value > 0), 2)
    gross_loss = round(-sum(value for value in net if value < 0), 2)
    return {
        'trades': len(rows),
        'wins': sum(value > 0 for value in net),
        'losses': sum(value < 0 for value in net),
        'flat': sum(value == 0 for value in net),
        'wr': round(100 * sum(value > 0 for value in net) / len(net), 4) if net else 0.0,
        'net_pnl': round(sum(net), 2),
        'gross_profit': gross_profit,
        'gross_loss': gross_loss,
        'profit_factor': round(gross_profit / gross_loss, 4) if gross_loss else None,
        'max_drawdown': round(drawdown, 2),
        'worst': round(min(net), 2) if net else 0.0,
        'best': round(max(net), 2) if net else 0.0,
        'exit_reasons': dict(Counter(row['exit_reason'] for row in rows)),
    }


def assert_metrics(actual, expected, label, fields=None):
    for field in fields or list(actual):
        if field in expected and actual[field] != expected[field]:
            raise AssertionError(f'{label}: {field}: {actual[field]!r} != {expected[field]!r}')


def normalized(row):
    result = {}
    for field in FIELDS:
        value = row[field]
        if field in INTEGER:
            result[field] = int(float(value))
        elif field in NUMERIC:
            result[field] = round(float(value), 2)
        else:
            result[field] = str(value)
    return result


def key(row, full=True):
    fields = FIELDS if full else ['date', 'symbol', 'entry_time', 'exit_time', 'side', 'exit_reason', 'entry_px', 'exit_px']
    return tuple(row[field] for field in fields)


def trade_key(row):
    return tuple(row[field] for field in ['date', 'symbol', 'entry_time', 'exit_time', 'side', 'exit_reason'])


def verify_file(path, entry):
    data = path.read_bytes()
    if len(data) != entry['bytes'] or hashlib.sha256(data).hexdigest() != entry['sha256']:
        raise AssertionError(f'hash/byte mismatch: {path}')


def main():
    summaries = sorted(RESULTS.glob('*_summary.json'))
    if len(summaries) != 6:
        raise AssertionError(f'expected 6 summaries, found {len(summaries)}')
    computed = {}
    trade_rows = {}
    for summary_path in summaries:
        summary = json.loads(summary_path.read_text())
        tag = summary_path.name[:-len('_summary.json')]
        rows = [normalized(row) for row in read_rows(RESULTS / f'{tag}_trades.csv')]
        actual = metrics(rows)
        assert_metrics(actual, summary, tag)
        computed[tag] = actual
        trade_rows[tag] = rows
    comparisons = json.loads((RESULTS / 'original_comparisons.json').read_text())
    original_files = {'filtered-orb': 'filtered_orb.csv', 'swing-break': 'swing_break_call.csv'}
    comparison_fields = ['trades', 'wins', 'losses', 'wr', 'net_pnl', 'max_drawdown', 'worst', 'profit_factor']
    for strategy, entry in comparisons.items():
        original = [normalized(row) for row in read_rows(REPO / 'backtest/deep_otm/source' / original_files[strategy]) if '2021-10-01' <= row['date'] <= '2021-12-30']
        assert_metrics(metrics(original), entry['original'], f'{strategy} original', comparison_fields)
        for variant, variant_entry in entry['variants'].items():
            new = trade_rows[variant]
            assert_metrics(computed[variant], variant_entry['result'], f'{strategy}/{variant}', comparison_fields)
            exact = sum((Counter(key(row, True) for row in original) & Counter(key(row, True) for row in new)).values())
            price = sum((Counter(key(row, False) for row in original) & Counter(key(row, False) for row in new)).values())
            symbol_date = sum((Counter((row['date'], row['symbol']) for row in original) & Counter((row['date'], row['symbol']) for row in new)).values())
            if exact != variant_entry['exact_original_matches'] or price != variant_entry['exact_price_time_matches'] or symbol_date != variant_entry['original_symbol_date_matches']:
                raise AssertionError(f'{strategy}/{variant}: original match count mismatch')
            if len(variant_entry['result_only']) != sum((Counter(trade_key(row) for row in new) - Counter(trade_key(row) for row in original)).values()):
                raise AssertionError(f'{strategy}/{variant}: result-only ledger mismatch')
            if len(variant_entry['original_only']) != sum((Counter(trade_key(row) for row in original) - Counter(trade_key(row) for row in new)).values()):
                raise AssertionError(f'{strategy}/{variant}: original-only ledger mismatch')
    source_manifest = json.loads((ROOT / 'source_manifest.json').read_text())
    for entry in source_manifest['files']:
        verify_file(REPO / entry['path'], entry)
    input_manifest = json.loads((ROOT / 'data/input_manifest.json').read_text())
    if len(input_manifest['hf_files']) != 14 or input_manifest['kaggle_files'] != 210:
        raise AssertionError('input manifest count mismatch')
    hf_root = os.environ.get('HF_DIR')
    if hf_root:
        for entry in input_manifest['hf_files'] + [input_manifest['hf_index']]:
            verify_file(Path(hf_root) / entry['name'], entry)
        print('VERIFIED: 14 HF option files and NIFTY index match manifests')
    kaggle_root = os.environ.get('GENUINE_DATA')
    if kaggle_root:
        kaggle_manifest = json.loads((REPO / 'backtest/deep_otm/genuine_nifty_candidates/data/input_manifest.json').read_text())
        for entry in kaggle_manifest['files']:
            verify_file(Path(kaggle_root) / entry['path'], entry)
        print('VERIFIED: 210 Kaggle raw input files match manifests')
    coverage = json.loads((ROOT / 'data/coverage.json').read_text())
    q4 = [row for row in coverage if '2021-10-01' <= row['date'] <= '2021-12-30']
    if len(coverage) != 75 or len(q4) != 61 or any(row['key_duplicates'] for row in coverage):
        raise AssertionError('coverage ledger mismatch')
    labels = {row['date']: row['labels'] for row in coverage}
    for day, next_day in [('2021-11-03', '2021-11-11'), ('2021-12-02', '2021-12-09'), ('2021-12-23', '2021-12-30')]:
        if next_day not in labels[day]:
            raise AssertionError(f'missing restored next-weekly label: {day} -> {next_day}')
    print('VERIFIED: candidate metrics, original comparisons, coverage, and source hashes match')
    print('VERIFIED: 61 in-window Q4 sessions; 75 lookback days; zero duplicate keys')


if __name__ == '__main__':
    main()
