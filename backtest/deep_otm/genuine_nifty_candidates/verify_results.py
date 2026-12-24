import csv
import hashlib
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = Path(os.environ.get('GENUINE_REPO', str(ROOT.parents[2])))
RESULTS = Path(os.environ.get('GENUINE_RESULTS', str(ROOT / 'results')))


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
    fields = fields or list(actual)
    for field in fields:
        if field not in expected:
            continue
        if actual[field] != expected[field]:
            raise AssertionError(f'{label}: {field}: {actual[field]!r} != {expected[field]!r}')


def main():
    summaries = sorted(RESULTS.glob('*_summary.json'))
    if len(summaries) != 10:
        raise AssertionError(f'expected 10 summaries, found {len(summaries)}')
    computed = {}
    for summary_path in summaries:
        summary = json.loads(summary_path.read_text())
        tag = summary_path.name[:-len('_summary.json')]
        rows = read_rows(RESULTS / f'{tag}_trades.csv')
        actual = metrics(rows)
        assert_metrics(actual, summary, tag)
        computed[tag] = actual
    comparisons = json.loads((RESULTS / 'original_comparisons.json').read_text())
    original_files = {
        'writer-flow': 'writer_flow_otm.csv',
        'filtered-orb': 'filtered_orb.csv',
        'swing-break': 'swing_break_call.csv',
    }
    comparison_fields = ['trades', 'wins', 'losses', 'wr', 'net_pnl', 'max_drawdown', 'worst', 'profit_factor']
    for strategy, entry in comparisons.items():
        original_rows = [row for row in read_rows(REPO / 'backtest/deep_otm/source' / original_files[strategy]) if '2021-10-01' <= row['date'] <= '2021-12-30']
        assert_metrics(metrics(original_rows), entry['original'], f'{strategy} original', comparison_fields)
        for variant, variant_entry in entry['variants'].items():
            assert_metrics(computed[variant], variant_entry['result'], f'{strategy}/{variant}', comparison_fields)
    source_manifest = json.loads((ROOT / 'source_manifest.json').read_text())
    for entry in source_manifest['files']:
        path = REPO / entry['path']
        data = path.read_bytes()
        if len(data) != entry['bytes'] or hashlib.sha256(data).hexdigest() != entry['sha256']:
            raise AssertionError(f'source hash mismatch: {entry["path"]}')
    input_manifest = json.loads((ROOT / 'data/input_manifest.json').read_text())
    if len(input_manifest['files']) != 210:
        raise AssertionError('expected 210 targeted input files')
    raw_root = os.environ.get('GENUINE_DATA')
    if raw_root:
        for entry in input_manifest['files']:
            path = Path(raw_root) / entry['path']
            data = path.read_bytes()
            if len(data) != entry['bytes'] or hashlib.sha256(data).hexdigest() != entry['sha256']:
                raise AssertionError(f'raw input hash mismatch: {entry["name"]}')
    coverage = json.loads((ROOT / 'data/coverage.json').read_text())
    if coverage['regular_sessions'] != 62 or len(coverage['excluded_sessions']) != 1:
        raise AssertionError('coverage ledger mismatch')
    print('VERIFIED: candidate metrics, original comparisons, coverage, and source hashes match')
    if raw_root:
        print('VERIFIED: 210 raw input files match manifests')


if __name__ == '__main__':
    main()
