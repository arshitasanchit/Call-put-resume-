#!/usr/bin/env python3
import argparse
import csv
import importlib.util
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[4]
ROOT = REPO / 'backtest/deep_otm/verification_8_9'
SOURCE = REPO / 'backtest/deep_otm/source'


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


analyzer = load_module('constituent_analyzer', ROOT / 'scripts/analyze_all_constituents.py')
engine_module = load_module('bhairava_engine', SOURCE / 'bhairava_top10_constituent_engine.py')


def read_csv(name):
    with (SOURCE / name).open() as handle:
        return list(csv.DictReader(handle))


def time_only(timestamp):
    return timestamp.strftime('%H:%M')


def scan_date(date, addyfu_dir, addyfu_entries, mirror_dir, mirror_entries, mirror_hashes, cutoff):
    started = time.time()
    claims = [row for row in read_csv('bhairava_all_sessions_audit.csv') if row['date'] == date]
    cash = [row for row in read_csv('bhairava_non_traded_audit.csv') if row['date'] == date]
    entry = addyfu_entries.get(date)
    use_mirror = mirror_dir.is_dir() and date <= cutoff and len(mirror_entries) == len(engine_module.TOP_10_STOCKS)
    source = None
    fallback = False
    error = None
    if use_mirror:
        try:
            series, volumes, source = analyzer.load_mirror(date, mirror_dir, mirror_entries, engine_module.TOP_10_STOCKS, mirror_hashes)
        except Exception as exc:
            error = f'{type(exc).__name__}: {exc}'
            if entry is None:
                return {'date': date, 'status': 'load_failed', 'error': error, 'claimed_trade': bool(claims), 'claimed_cash': bool(cash)}
            use_mirror = False
            fallback = True
    if not use_mirror:
        if entry is None:
            return {'date': date, 'status': 'asset_absent', 'error': error, 'claimed_trade': bool(claims), 'claimed_cash': bool(cash)}
        try:
            series, volumes, source = analyzer.load_addyfu(date, entry, addyfu_dir, engine_module.TOP_10_STOCKS)
        except Exception as exc:
            return {'date': date, 'status': 'load_failed', 'error': f'{type(exc).__name__}: {exc}', 'claimed_trade': bool(claims), 'claimed_cash': bool(cash)}
    stocks = engine_module.TOP_10_STOCKS
    common_index = None
    for stock in stocks:
        index = series[stock].index
        common_index = index if common_index is None else common_index.intersection(index)
    common_index = common_index.sort_values()
    day_index = common_index[common_index.strftime('%Y-%m-%d') == date] if hasattr(common_index, 'strftime') else common_index[[ts.strftime('%Y-%m-%d') == date for ts in common_index]]
    candidates = [ts for ts in day_index if '09:16' <= time_only(ts) <= '15:15']
    engine = engine_module.Top10ConstituentEngine(series)
    counts = {
        'candidate_minutes': len(candidates),
        'evaluated_minutes': 0,
        'warmup_unavailable': 0,
        'volume_unevaluable': 0,
        'velocity_pass': 0,
        'breadth_ce_pass': 0,
        'breadth_pe_pass': 0,
        'volume_pass': 0,
        'direction_ce_pass': 0,
        'direction_pe_pass': 0,
        'invariant_ce_pass': 0,
        'invariant_pe_pass': 0,
    }
    pass_times = {'invariant_ce': [], 'invariant_pe': []}
    claimed_entry = None
    for ts in candidates:
        start = ts - pd.Timedelta(minutes=30)
        try:
            result = engine.evaluate_window(start, ts)
            if result is None:
                counts['warmup_unavailable'] += 1
                continue
            counts['evaluated_minutes'] += 1
            velocity = float(result['dB_dt']) >= 0.05
            call_breadth = int(result['advancing_count']) / len(stocks) >= 0.60
            put_breadth = int(result['declining_count']) / len(stocks) >= 0.60
            volume_ratios = {}
            for stock in stocks:
                values = volumes[stock]
                prior = values.loc[:ts].iloc[-21:-1]
                current = values.loc[ts]
                volume_ratios[stock] = float(current / prior.mean()) if len(prior) == 20 and prior.mean() else float('nan')
            volume_evaluable = all(len(volumes[stock].loc[:ts].iloc[-21:-1]) == 20 for stock in stocks)
            weighted_volume = float(sum(engine_module.TOP_10_WEIGHTS[stock] * volume_ratios[stock] for stock in stocks))
            volume_pass = bool(volume_evaluable and weighted_volume >= 2.5)
            if not volume_evaluable:
                counts['volume_unevaluable'] += 1
            counts['velocity_pass'] += int(velocity)
            counts['breadth_ce_pass'] += int(call_breadth)
            counts['breadth_pe_pass'] += int(put_breadth)
            counts['volume_pass'] += int(volume_pass)
            direction_ce = bool(result['lead_ret_pct'] > 0 and call_breadth)
            direction_pe = bool(result['lead_ret_pct'] < 0 and put_breadth)
            counts['direction_ce_pass'] += int(direction_ce)
            counts['direction_pe_pass'] += int(direction_pe)
            invariant_ce = bool(velocity and call_breadth and volume_pass)
            invariant_pe = bool(velocity and put_breadth and volume_pass)
            counts['invariant_ce_pass'] += int(invariant_ce)
            counts['invariant_pe_pass'] += int(invariant_pe)
            if invariant_ce:
                pass_times['invariant_ce'].append(ts.isoformat())
            if invariant_pe:
                pass_times['invariant_pe'].append(ts.isoformat())
            for claim in claims:
                if str(claim['start_time'])[:5] == time_only(ts):
                    claimed_entry = {
                        'entry_ts': ts.isoformat(),
                        'opt_type': claim['opt_type'],
                        'dB_dt': float(result['dB_dt']),
                        'lead_ret_pct': float(result['lead_ret_pct']),
                        'advancing_count': int(result['advancing_count']),
                        'declining_count': int(result['declining_count']),
                        'velocity_pass': velocity,
                        'breadth_pass': call_breadth if claim['opt_type'] == 'CE' else put_breadth,
                        'direction_pass': direction_ce if claim['opt_type'] == 'CE' else direction_pe,
                        'volume_evaluable': volume_evaluable,
                        'weighted_volume_ratio_diagnostic': weighted_volume,
                        'volume_pass': volume_pass,
                        'source_invariant_diagnostic_pass': invariant_ce if claim['opt_type'] == 'CE' else invariant_pe,
                        'post_surge': None,
                        'omega': None,
                        'status': 'pre_entry_diagnostic_only_post_surge_undefined',
                    }
        except Exception as exc:
            counts.setdefault('evaluation_failures', []).append({'timestamp': ts.isoformat(), 'error': f'{type(exc).__name__}: {exc}'})
    result = {
        'date': date,
        'status': 'ok',
        'source_dataset': source,
        'mirror_fallback': fallback,
        'load_error_before_fallback': error,
        'bars_per_stock': min(len(series[stock]) for stock in stocks),
        'claimed_trade': bool(claims),
        'claimed_cash': bool(cash),
        'claim_opt_types': sorted({row['opt_type'] for row in claims}),
        'claimed_entry': claimed_entry,
        'counts': counts,
        'pass_times': {key: {'count': len(value), 'timestamps': value} for key, value in pass_times.items()},
        'post_surge': None,
        'omega': None,
        'causal_status': 'fail_closed_post_surge_omega_ratchet_fills_costs_unavailable',
        'elapsed_seconds': round(time.time() - started, 3),
    }
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--addyfu-dir', default=os.environ.get('ADDYFU_MINUTE_PARQUET_DIR', '/tmp/deep_gap_search/addyfu_minute_all'))
    parser.add_argument('--addyfu-manifest', default=os.environ.get('ADDYFU_MINUTE_MANIFEST', '/tmp/deep_gap_search/addyfu_minute_union_manifest.json'))
    parser.add_argument('--mirror-dir', default=os.environ.get('MVIGNESH_PARQUET_DIR', '/tmp/deep_gap_search/mvignesh_stocks'))
    parser.add_argument('--mirror-manifest', default=os.environ.get('MVIGNESH_MANIFEST', '/tmp/deep_gap_search/mvignesh_top10_manifest.json'))
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--min-date', default='')
    parser.add_argument('--max-date', default='9999-12-31')
    parser.add_argument('--dates')
    args = parser.parse_args()
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    addyfu_dir = Path(args.addyfu_dir)
    mirror_dir = Path(args.mirror_dir)
    addyfu_manifest = json.loads(Path(args.addyfu_manifest).read_text())
    addyfu_entries = {entry['date']: entry for entry in addyfu_manifest.get('files', [])}
    mirror_manifest = json.loads(Path(args.mirror_manifest).read_text())
    mirror_entries = {entry['stock']: entry for entry in mirror_manifest.get('files', []) if entry.get('status') == 'verified'}
    dates = sorted({row['date'] for name in ['bhairava_all_sessions_audit.csv', 'bhairava_non_traded_audit.csv'] for row in read_csv(name)})
    if args.dates:
        dates = sorted(set(args.dates.split(',')))
    dates = [date for date in dates if args.min_date <= date <= args.max_date]
    workers = max(1, min(args.workers, 4))
    mirror_hashes = {}
    results = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(scan_date, date, addyfu_dir, addyfu_entries, mirror_dir, mirror_entries, mirror_hashes, '2026-06-19'): date for date in dates}
        for future in as_completed(futures):
            date = futures[future]
            try:
                result = future.result()
            except Exception as exc:
                result = {'date': date, 'status': 'failed', 'error': f'{type(exc).__name__}: {exc}'}
            results.append(result)
            (output / f'{date}.json').write_text(json.dumps(result, indent=2) + '\n')
            print(date, result.get('status'), result.get('counts', {}).get('evaluated_minutes'), result.get('elapsed_seconds'), flush=True)
    results.sort(key=lambda row: row['date'])
    (output / 'per_date.json').write_text(json.dumps(results, indent=2) + '\n')
    summary = {
        'test_type': 'continuous_pre_entry_constituent_diagnostic_not_full_causal_backtest',
        'status': 'fail_closed_post_surge_omega_ratchet_fills_costs_unavailable',
        'requested_dates': len(dates),
        'results': len(results),
        'loaded_dates': sum(row.get('status') == 'ok' for row in results),
        'failed_dates': [row['date'] for row in results if row.get('status') != 'ok'],
        'claimed_trade_dates': sum(row.get('claimed_trade', False) for row in results),
        'claimed_cash_dates': sum(row.get('claimed_cash', False) for row in results),
        'candidate_minutes': sum(row.get('counts', {}).get('candidate_minutes', 0) for row in results),
        'evaluated_minutes': sum(row.get('counts', {}).get('evaluated_minutes', 0) for row in results),
        'invariant_ce_pass_minutes': sum(row.get('counts', {}).get('invariant_ce_pass', 0) for row in results),
        'invariant_pe_pass_minutes': sum(row.get('counts', {}).get('invariant_pe_pass', 0) for row in results),
        'dates_with_invariant_ce_pass': [row['date'] for row in results if row.get('counts', {}).get('invariant_ce_pass', 0)],
        'dates_with_invariant_pe_pass': [row['date'] for row in results if row.get('counts', {}).get('invariant_pe_pass', 0)],
        'claimed_entries_evaluated': sum(row.get('claimed_entry') is not None for row in results),
        'claimed_entries_unevaluable_dates': [row['date'] for row in results if row.get('claimed_trade') and row.get('claimed_entry') is None],
        'claimed_entries_source_invariant_pass': sum(bool((row.get('claimed_entry') or {}).get('source_invariant_diagnostic_pass')) for row in results),
        'warning': 'Raw third-party candles only. Continuous scan uses causal 30-minute lookback and prior 20 volume bars, but post_surge, Omega, ratchet exits, fills and costs are undefined. No 100% WR validation is possible from this diagnostic.',
        'bot_status': 'NOT_READY_NOT_APPROVED',
    }
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
