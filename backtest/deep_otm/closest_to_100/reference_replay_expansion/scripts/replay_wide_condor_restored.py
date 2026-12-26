import csv
import datetime as dt
import importlib.util
import json
import re
import sys
import types
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path('/tmp/tradebot_nifty_restored/kaggle_2020_2024/nifty_data')
OUT = Path('/tmp/verify_data')
OUT.mkdir(parents=True, exist_ok=True)
DATE_RE = re.compile(r'(\d{2})_(\d{2})_(\d{4})')
LABEL_RE = re.compile(r'NIFTY(\d{2}[A-Z]{3}\d{2})')


def file_date(path):
    m = DATE_RE.search(path.name)
    if not m:
        return None
    return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))


def label_from_symbol(symbol):
    m = LABEL_RE.match(str(symbol))
    if not m:
        return None
    try:
        return dt.datetime.strptime(m.group(1), '%d%b%y').date()
    except ValueError:
        return None


option_files = {}
spot_files = {}
for p in ROOT.glob('**/nifty_options_*.csv'):
    d = file_date(p)
    if d:
        option_files[d] = p
for p in ROOT.glob('**/nifty_spot*.csv'):
    d = file_date(p)
    if d:
        spot_files[d] = p

labels = {d: set() for d in option_files}
for d, p in option_files.items():
    # The restored files contain one nearest-weekly chain. Read a bounded prefix
    # so a malformed/multi-chain file is still represented without scanning 2.4 GB.
    with p.open(newline='') as f:
        r = csv.reader(f)
        next(r, None)
        for i, row in enumerate(r):
            if i >= 500 or not row:
                break
            lab = label_from_symbol(row[2] if len(row) > 2 else '')
            if lab:
                labels[d].add(lab)

lx = {d: sorted(v) for d, v in labels.items() if v}


def listed_expiries():
    return lx


def options_lake_for_date(d):
    return str(option_files.get(d, ''))


@lru_cache(maxsize=6)
def _load_day_cached(d):
    p = option_files.get(d)
    cols = ['symbol', 'Open', 'High', 'Low', 'Close', 'underlying_price']
    if p is None:
        return None, pd.DataFrame(columns=cols)
    x = pd.read_csv(p)
    x['ts'] = pd.to_datetime(x['date'].astype(str) + ' ' + x['time'].astype(str))
    sp = spot_files.get(d)
    if sp is not None:
        s = pd.read_csv(sp, usecols=['date', 'time', 'close'])
        s['ts'] = pd.to_datetime(s['date'].astype(str) + ' ' + s['time'].astype(str))
        s = s[['ts', 'close']].rename(columns={'close': 'spot_close'}).sort_values('ts')
        x = pd.merge_asof(x.sort_values('ts'), s, on='ts', direction='backward')
        x['underlying_price'] = x['spot_close'].ffill()
    else:
        x['underlying_price'] = np.nan
    ch = pd.DataFrame({
        'symbol': x['symbol'].to_numpy(),
        'Open': x['open'].to_numpy(),
        'High': x['high'].to_numpy(),
        'Low': x['low'].to_numpy(),
        'Close': x['close'].to_numpy(),
        'underlying_price': x['underlying_price'].to_numpy(),
    }, index=pd.DatetimeIndex(x['ts']))
    ch = ch.sort_index()
    return None, ch


def load_day(d, user_filters=None):
    return _load_day_cached(d)


# Inject the small compatibility surface used by the original strategy modules.
nsefo = types.ModuleType('nsefo_lake')
nsefo.__path__ = []
options = types.ModuleType('nsefo_lake.options')
options.load_day = load_day
options.listed_expiries = listed_expiries
options.options_lake_for_date = options_lake_for_date
bars = types.ModuleType('nsefo_lake.bars')
bars.load_bars = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('bars lake not used by this replay'))
config = types.ModuleType('nsefo_lake.config')
config.fii_file = lambda: (_ for _ in ()).throw(RuntimeError('FII lake not used by this replay'))
nsefo.options = options
nsefo.bars = bars
nsefo.config = config
sys.modules.update({
    'nsefo_lake': nsefo,
    'nsefo_lake.options': options,
    'nsefo_lake.bars': bars,
    'nsefo_lake.config': config,
})
listed = types.ModuleType('listed_expiries')
listed.listed_expiries = listed_expiries
listed.options_lake_for_date = options_lake_for_date
sys.modules['listed_expiries'] = listed

strategy_dir = Path('/tmp/common_nifty_backtests/strategies/wide-weekly-condor-1-5-sigma')
sys.path.insert(0, str(strategy_dir.parent))
spec = importlib.util.spec_from_file_location('wide_condor_original', strategy_dir / 'backtest.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

start = dt.date(2021, 10, 1)
end = dt.date(2024, 9, 30)
print(f'restored option days={len(option_files)} spot days={len(spot_files)} labels={len(lx)}', flush=True)
replay = mod.run_period(mod.Config(), start, end)
replay_path = OUT / 'wide_condor_restored_replay_2021_2024.csv'
replay.to_csv(replay_path, index=False)

log_path = strategy_dir / 'trade_logs/nifty_weekly_iron_condor_1p5sd_3dte_3x_stop_2021-10-01_2026-09-30.csv'
original = pd.read_csv(log_path)
original['date'] = pd.to_datetime(original['date']).dt.date
original = original[(original['date'] >= start) & (original['date'] <= end)].copy()
replay['date'] = pd.to_datetime(replay['date']).dt.date

keys = ['date', 'expiry', 'short_put', 'short_call', 'wing']
merged = original.merge(replay, on=keys, how='outer', suffixes=('_original', '_replay'), indicator=True)
comparison = {
    'restored_option_days': len(option_files),
    'restored_spot_days': len(spot_files),
    'date_range': [str(start), str(end)],
    'replay_trades': int(len(replay)),
    'original_trades_same_period': int(len(original)),
    'replay_wins_net': int((replay['net_pnl'] > 0).sum()),
    'replay_wr_net_pct': float(100 * (replay['net_pnl'] > 0).mean()) if len(replay) else None,
    'replay_net_pnl': float(replay['net_pnl'].sum()),
    'replay_worst_trade': float(replay['net_pnl'].min()) if len(replay) else None,
    'original_wins_net': int((original['net_pnl'] > 0).sum()),
    'original_wr_net_pct': float(100 * (original['net_pnl'] > 0).mean()) if len(original) else None,
    'original_net_pnl': float(original['net_pnl'].sum()),
    'merge_counts': merged['_merge'].value_counts().to_dict(),
    'replay_exit_reasons': replay['exit_reason'].value_counts().to_dict(),
    'original_exit_reasons': original['exit_reason'].value_counts().to_dict(),
}
# Price/strike agreement on trades present in both logs.
both = merged[merged['_merge'] == 'both'].copy()
if len(both):
    for c in ['entry_px', 'exit_px', 'gross_pnl', 'net_pnl', 'qty']:
        a = pd.to_numeric(both[c + '_original'], errors='coerce')
        b = pd.to_numeric(both[c + '_replay'], errors='coerce')
        comparison[c + '_exact_matches'] = int((np.isclose(a, b, atol=0.011, equal_nan=True)).sum())
        comparison[c + '_mean_abs_diff'] = float((a - b).abs().mean())
    comparison['both_trades'] = int(len(both))
    comparison['date_mismatches'] = both.loc[both['entry_time_original'] != both['entry_time_replay'], ['date', 'entry_time_original', 'entry_time_replay']].astype(str).to_dict('records')

summary_path = OUT / 'wide_condor_restored_replay_summary.json'
summary_path.write_text(json.dumps(comparison, indent=2, default=str))
merged.to_csv(OUT / 'wide_condor_restored_replay_comparison.csv', index=False)
print(json.dumps(comparison, indent=2, default=str), flush=True)
print('wrote', replay_path, summary_path, flush=True)
