#!/usr/bin/env python3
import csv
import importlib.util
import json
import os
import shutil
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[4]
root = repo / 'backtest/deep_otm/verification_8_9'
analysis_dir = Path(os.environ.get('BACKUP_ANALYSIS_DIR', '/tmp/restore_check/backup_analysis'))
state_path = Path(os.environ.get('BACKUP_SCAN_STATE', '/tmp/restore_check/backup_scan_state.json'))
backup_contract_dir = Path(os.environ.get('BACKUP_CONTRACT_DIR', '/tmp/deep_gap_search/backup_contracts'))
selected_dir = Path(os.environ.get('BACKUP_SELECTED_DIR', '/tmp/deep_gap_search/backup_selected'))
backup_ledger = Path(os.environ.get('BHAIRAVA_BACKUP_LEDGER', str(root / 'data/source_audit/monday_2026_all_sessions_audit_28trades_backup.csv')))
spec = importlib.util.spec_from_file_location('base_backup', root / 'scripts/analyze_bhairava.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
state = json.loads(state_path.read_text())
with backup_ledger.open() as handle:
    backup = list(csv.DictReader(handle))
selected_dir.mkdir(parents=True, exist_ok=True)
analysis_dir.mkdir(parents=True, exist_ok=True)
priority = {'addyfu': 3, 'extended': 2, 'original': 1}
selection = []
for row in backup:
    matches = [item for item in state['results'] if item['date'] == row['date'] and item['strike'] == int(row['strike']) and item['option_type'] == row['opt_type']]
    if not matches:
        selection.append({'date': row['date'], 'status': 'unmatched', 'candidates': []})
        continue
    matches.sort(key=lambda item: priority.get(item['source'].split(':', 1)[0], 0), reverse=True)
    chosen = matches[0]
    destination = selected_dir / f"{row['date']}_{chosen['expiry']}_{row['strike']}_{row['opt_type']}.csv"
    shutil.copyfile(backup_contract_dir / chosen['file'], destination)
    selection.append({'date': row['date'], 'status': 'selected', 'chosen': chosen, 'all_candidates': matches, 'destination': destination.name})
audit_path = analysis_dir / 'backup_audit.csv'
with audit_path.open('w', newline='') as handle:
    fields = ['date', 'opt_type', 'strike', 'start_time', 'start_px', 'peak_px', 'exit_px', 'pts_captured', 'max_gain_pct']
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    for row in backup:
        writer.writerow({field: row[field] for field in fields})
base.AUDIT = audit_path
base.CONTRACTS = selected_dir
base.DATA = analysis_dir / 'data'
base.RESULTS = analysis_dir / 'results'
base.DATA.mkdir(parents=True, exist_ok=True)
base.RESULTS.mkdir(parents=True, exist_ok=True)
summary = base.analyze()
summary['test_type'] = 'bounded_backup_28_variant_exact_entry_close_diagnostic_not_full_causal_backtest'
summary['status'] = 'unverified_rejected_as_proof'
summary['selection'] = selection
summary['unmatched_dates'] = [row['date'] for row in backup if not any(item['date'] == row['date'] and item['status'] == 'selected' for item in selection)]
(analysis_dir / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
(analysis_dir / 'selection.json').write_text(json.dumps(selection, indent=2) + '\n')
print(json.dumps({key: summary.get(key) for key in ['covered_contracts', 'uncovered_claims', 'entry_bar_found', 'entry_close_exact', 'entry_in_range', 'peak_bar_after_entry', 'exit_bar_after_entry', 'causal_peak_then_exit', 'timestamp_sensitivity', 'fixed_15m_replay_diagnostic', 'unmatched_dates']}, indent=2))
