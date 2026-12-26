#!/usr/bin/env python3
import importlib.util
import json
import os
import tempfile
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[4]
root = repo / 'backtest/deep_otm/verification_8_9'
rissin_dir = Path(os.environ.get('BHAIRAVA_RISSIN_CONTRACT_DIR', '/tmp/deep_gap_search/rissin_contracts'))
manish_dir = Path(os.environ.get('BHAIRAVA_MANISH_CONTRACT_DIR', '/tmp/deep_gap_search/manish_contracts'))
addyfu_dir = Path(os.environ.get('ADDYFU_PARQUET_DIR', '/tmp/deep_gap_search/addyfu_options'))
ved_tar = Path(os.environ.get('VED_TAR', '/tmp/deep_gap_search/ved/dhan_live_expiry_contracts.tar'))

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

base = load('base_raw', root / 'scripts/analyze_bhairava.py')
addyfu = load('addyfu_raw', root / 'scripts/analyze_addyfu_bhairava.py')
ved = load('ved_raw', root / 'scripts/analyze_ved_bhairava.py')
audit = pd.read_csv(base.AUDIT)
audit['date'] = pd.to_datetime(audit['date']).dt.strftime('%Y-%m-%d')
audit['start_time'] = audit['start_time'].astype(str).str[:5]
out = Path(os.environ.get('CAUSAL_GATE_OUTPUT_DIR', '/tmp/restore_check/combined_raw'))
out.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix='bhairava_raw_combined_') as temporary:
    contracts = Path(temporary)
    for directory in [rissin_dir, manish_dir]:
        for source in directory.glob('*.csv'):
            destination = contracts / source.name
            if destination.exists() or destination.is_symlink():
                raise RuntimeError(f'duplicate {source.name}')
            destination.symlink_to(source)
    selected, selection = addyfu.select_contracts(addyfu_dir, audit)
    if len(selected) != 7:
        raise RuntimeError(f'expected 7 addyfu contracts, got {len(selected)}: {selection}')
    addyfu.write_contracts(selected, contracts)
    ved_manifest = json.loads((root / 'data/ved_download_manifest.json').read_text())
    ved.extract_nov16(ved_tar, contracts, ved_manifest)
    files = list(contracts.glob('*.csv'))
    if len(files) != 37:
        raise RuntimeError(f'expected 37 contracts, got {len(files)}')
    base.CONTRACTS = contracts
    base.DATA = out / 'data'
    base.RESULTS = out / 'results'
    base.DATA.mkdir(parents=True, exist_ok=True)
    base.RESULTS.mkdir(parents=True, exist_ok=True)
    summary = base.analyze()

old = pd.read_csv(root / 'data/ved/bhairava_comparison.csv')
new = pd.read_csv(base.DATA / 'bhairava_comparison.csv')
keys = ['date', 'expiry', 'strike', 'option_type', 'bars', 'entry_bar_found', 'entry_close', 'entry_low', 'entry_high', 'entry_close_exact', 'entry_in_range', 'entry_near_range', 'peak_bar_after_entry', 'exit_bar_after_entry', 'causal_peak_then_exit', 'replay_15m_points']
differences = []
for key in keys:
    if key not in new or key not in old:
        continue
    left = new[key]
    right = old[key]
    if pd.api.types.is_numeric_dtype(left) and pd.api.types.is_numeric_dtype(right) and not pd.api.types.is_bool_dtype(left) and not pd.api.types.is_bool_dtype(right):
        same = ((left - right).abs() < 1e-8) | (left.isna() & right.isna())
    else:
        same = (left.fillna('').astype(str) == right.fillna('').astype(str))
    if not same.all():
        differences.append({'field': key, 'count': int((~same).sum())})
summary['restoration_comparison'] = {
    'contracts': len(files),
    'old_derived_rows': len(old),
    'new_derived_rows': len(new),
    'differences': differences,
    'matches_committed_derived_metrics': not differences,
    'note': 'Original remote row-group CSV serialization differs from the old compact CSV hashes; row counts and derived market metrics are compared instead.',
}
summary['test_type'] = 'raw_restored_37_contract_candle_range_diagnostic_not_causal_signal_validation'
summary['status'] = 'unverified_rejected_as_proof'
(out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
(out / 'selection.json').write_text(json.dumps(selection, indent=2) + '\n')
print(json.dumps({'summary': summary, 'differences': differences}, indent=2))
