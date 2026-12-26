import datetime as dt
import importlib.util
import json
import os
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path('/tmp/verify_data')
OUT = BASE
DATE_DIR = BASE / 'expiry_dates'
files = {p.stem: p for p in DATE_DIR.glob('*.parquet')}
dates = sorted(dt.date.fromisoformat(x) for x in files)
labels = {d: [d] for d in dates}


def listed_expiries():
    return labels


def option_days(symbol):
    return dates


def option_expiries(symbol):
    return dates


spot = pd.read_parquet(BASE / 'trademarkk/index/NIFTY.parquet')[['timestamp', 'close']].rename(columns={'close': 'spot_close'}).sort_values('timestamp')


def load_day(d, user_filters=None):
    p = files.get(d.isoformat())
    cols = ['symbol', 'Open', 'High', 'Low', 'Close', 'Volume', 'underlying_price']
    if p is None:
        return None, pd.DataFrame(columns=cols)
    x = pd.read_parquet(p)
    # Rissin timestamps are already Asia/Kolkata local time. The original engine
    # uses naive exchange-local timestamps.
    x['ts'] = x['timestamp'].dt.tz_localize(None).astype('datetime64[ns]')
    exp = dt.datetime.strptime(x['expiry'].iloc[0], '%Y-%m-%d').date()
    prefix = f"NIFTY{exp.day:02d}{exp.strftime('%b').upper()}{exp.strftime('%y')}"
    x['symbol'] = prefix + x['strike'].astype(int).astype(str) + x['option_type'].astype(str)
    # Backward-only spot merge: no future underlying price is used at entry.
    s = spot[['timestamp', 'spot_close']].copy()
    s['ts'] = s['timestamp'].dt.tz_localize(None).astype('datetime64[ns]')
    s = s[['ts', 'spot_close']].sort_values('ts')
    x = pd.merge_asof(x.sort_values('ts'), s, on='ts', direction='backward')
    x['underlying_price'] = x['spot_close'].ffill()
    ch = pd.DataFrame({
        'symbol': x['symbol'].to_numpy(),
        'Open': x['open'].to_numpy(),
        'High': x['high'].to_numpy(),
        'Low': x['low'].to_numpy(),
        'Close': x['close'].to_numpy(),
        'Volume': x['volume'].to_numpy(),
        'underlying_price': x['underlying_price'].to_numpy(),
    }, index=pd.DatetimeIndex(x['ts']))
    return None, ch.sort_index()


# Compatibility modules expected by the unmodified original engine.
nsefo = types.ModuleType('nsefo_lake'); nsefo.__path__ = []
options = types.ModuleType('nsefo_lake.options')
options.load_day = load_day
options.option_days = option_days
expiries = types.ModuleType('nsefo_lake.expiries')
expiries.option_expiries = option_expiries
nsefo.options = options; nsefo.expiries = expiries
sys.modules.update({'nsefo_lake': nsefo, 'nsefo_lake.options': options, 'nsefo_lake.expiries': expiries})
listed = types.ModuleType('listed_expiries')
listed.listed_expiries = listed_expiries
sys.modules['listed_expiries'] = listed

strategy_dir = Path('/tmp/common_nifty_backtests/strategies/expiry-penny-option-short')
sys.path.insert(0, str(strategy_dir.parent))
spec = importlib.util.spec_from_file_location('rs1_original', strategy_dir / 'backtest.py')
mod = importlib.util.module_from_spec(spec)
sys.modules['rs1_original'] = mod
spec.loader.exec_module(mod)
cfg = mod.config()
cfg.workers = 1
cfg.entry_px = os.environ.get('ENTRY_PX', cfg.entry_px)
cfg.fill = os.environ.get('FILL', cfg.fill)
entry_mode = f'{cfg.entry_px}_{cfg.fill}'

rows = []
skips = []
for d in dates:
    if not (dt.date(2025, 1, 1) <= d <= dt.date(2026, 7, 31)):
        continue
    try:
        trade, why = mod.engine.run_day(d, cfg)
    except Exception as e:
        trade, why = None, f'error: {type(e).__name__}: {e}'
    if trade:
        rows.append(trade)
    else:
        skips.append({'date': str(d), 'reason': why})
    print(d, 'TRADE' if trade else 'SKIP', why or '', flush=True)

replay = pd.DataFrame(rows)
replay_path = OUT / f'rs1_original_rissin_replay_{entry_mode}.csv'
replay.to_csv(replay_path, index=False)

log_path = strategy_dir / 'trade_logs/expiry_day_sell_rs1_far_otm_sl_2x_2021-10-01_2026-09-30.csv'
original = pd.read_csv(log_path)
for frame in (replay, original):
    frame['date'] = pd.to_datetime(frame['date']).dt.date
original = original[(original.date >= dt.date(2025, 1, 1)) & (original.date <= dt.date(2026, 7, 31))].copy()
keys = ['date', 'expiry', 'ce_strike', 'pe_strike']
for frame in (replay, original):
    frame['expiry'] = pd.to_datetime(frame['expiry']).dt.date
merged = original.merge(replay, on=keys, how='outer', suffixes=('_original', '_replay'), indicator=True)
both = merged[merged._merge == 'both'].copy()
summary = {
    'entry_px_mode': entry_mode,
    'date_range': ['2025-01-01', '2026-07-31'],
    'available_expiry_files': len(dates),
    'replay_trades': int(len(replay)),
    'replay_skips': skips,
    'original_trades_same_period': int(len(original)),
    'replay_net_wr_pct': float(100 * (replay.net_pnl > 0).mean()) if len(replay) else None,
    'replay_net_pnl': float(replay.net_pnl.sum()) if len(replay) else None,
    'replay_worst_trade': float(replay.net_pnl.min()) if len(replay) else None,
    'original_net_wr_pct': float(100 * (original.net_pnl > 0).mean()) if len(original) else None,
    'original_net_pnl': float(original.net_pnl.sum()) if len(original) else None,
    'merge_counts': {str(k): int(v) for k, v in merged._merge.value_counts().items()},
    'common_trades': int(len(both)),
}
for c in ['ce_entry', 'pe_entry', 'ce_exit', 'pe_exit', 'gross_pnl', 'slippage', 'brokerage', 'taxes', 'net_pnl', 'qty']:
    a = pd.to_numeric(both[c + '_original'], errors='coerce')
    b = pd.to_numeric(both[c + '_replay'], errors='coerce')
    summary[c + '_exact_matches'] = int(np.isclose(a, b, atol=0.011, equal_nan=True).sum())
    summary[c + '_mean_abs_diff'] = float((a - b).abs().mean()) if len(both) else None
for c in ['ce_reason', 'pe_reason', 'exit_reason']:
    summary[c + '_exact_matches'] = int((both[c + '_original'].astype(str) == both[c + '_replay'].astype(str)).sum()) if len(both) else 0
summary['status'] = 'RAW_RISSIN_REPLAY_WITH_ORIGINAL_RULES; compare coverage and mismatches before claiming verification'
(OUT / f'rs1_original_rissin_replay_summary_{entry_mode}.json').write_text(json.dumps(summary, indent=2, default=str))
merged.to_csv(OUT / f'rs1_original_rissin_replay_comparison_{entry_mode}.csv', index=False)
print(json.dumps(summary, indent=2, default=str), flush=True)
print('wrote', replay_path, flush=True)
