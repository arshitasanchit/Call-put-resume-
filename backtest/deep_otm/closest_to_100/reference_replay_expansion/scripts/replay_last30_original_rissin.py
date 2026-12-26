import datetime as dt
import importlib.util
import json
import sys
import types
from pathlib import Path

import pandas as pd

BASE = Path('/tmp/verify_data')
files = {p.stem: p for p in (BASE / 'expiry_dates').glob('*.parquet')}
dates = sorted(dt.date.fromisoformat(x) for x in files)
labels = {d: [d] for d in dates}


def listed_expiries(): return labels

def options_lake_for_date(d): return str(files.get(d.isoformat(), ''))

def option_days(symbol): return dates

spot = pd.read_parquet(BASE / 'trademarkk/index/NIFTY.parquet')[['timestamp', 'close']].rename(columns={'close': 'spot_close'}).sort_values('timestamp')
spot['ts'] = spot.timestamp.dt.tz_localize(None).astype('datetime64[ns]')
spot = spot[['ts', 'spot_close']]


def load_day(d, user_filters=None):
    p = files.get(d.isoformat())
    cols = ['symbol', 'Open', 'High', 'Low', 'Close', 'Volume', 'underlying_price']
    if p is None:
        return None, pd.DataFrame(columns=cols)
    x = pd.read_parquet(p)
    x['ts'] = x.timestamp.dt.tz_localize(None).astype('datetime64[ns]')
    exp = dt.datetime.strptime(x.expiry.iloc[0], '%Y-%m-%d').date()
    prefix = f"NIFTY{exp.day:02d}{exp.strftime('%b').upper()}{exp.strftime('%y')}"
    x['symbol'] = prefix + x.strike.astype(int).astype(str) + x.option_type.astype(str)
    x = pd.merge_asof(x.sort_values('ts'), spot, on='ts', direction='backward')
    x['underlying_price'] = x.spot_close.ffill()
    ch = pd.DataFrame({
        'symbol': x.symbol.to_numpy(), 'Open': x.open.to_numpy(), 'High': x.high.to_numpy(),
        'Low': x.low.to_numpy(), 'Close': x.close.to_numpy(), 'Volume': x.volume.to_numpy(),
        'underlying_price': x.underlying_price.to_numpy(),
    }, index=pd.DatetimeIndex(x.ts))
    return None, ch.sort_index()


nsefo = types.ModuleType('nsefo_lake'); nsefo.__path__ = []
options = types.ModuleType('nsefo_lake.options')
options.load_day = load_day
options.option_days = option_days
options.listed_expiries = listed_expiries
options.options_lake_for_date = options_lake_for_date
bars = types.ModuleType('nsefo_lake.bars')
bars.load_bars = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('futures lake not used'))
config = types.ModuleType('nsefo_lake.config')
config.fii_file = lambda: (_ for _ in ()).throw(RuntimeError('FII lake not used'))
nsefo.options = options; nsefo.bars = bars; nsefo.config = config
sys.modules.update({'nsefo_lake': nsefo, 'nsefo_lake.options': options, 'nsefo_lake.bars': bars, 'nsefo_lake.config': config})
listed = types.ModuleType('listed_expiries')
listed.listed_expiries = listed_expiries
listed.options_lake_for_date = options_lake_for_date
sys.modules['listed_expiries'] = listed

strategy_dir = Path('/tmp/common_nifty_backtests/strategies/final-half-hour-expiry-short')
sys.path.insert(0, str(strategy_dir.parent))
spec = importlib.util.spec_from_file_location('last30_original', strategy_dir / 'backtest.py')
mod = importlib.util.module_from_spec(spec)
sys.modules['last30_original'] = mod
spec.loader.exec_module(mod)

start, end = dt.date(2025, 1, 1), dt.date(2026, 7, 31)
replay = mod.run_period(mod.Config(), start, end)
replay_path = BASE / 'last30_original_rissin_replay.csv'
replay.to_csv(replay_path, index=False)

log_path = strategy_dir / 'trade_logs/expiry_day_last_30min_otm_sell_1pct_band_2021-10-01_2026-09-30.csv'
original = pd.read_csv(log_path)
for frame in (replay, original):
    frame['date'] = pd.to_datetime(frame.date).dt.date
original = original[(original.date >= start) & (original.date <= end)].copy()
keys = ['date', 'symbols']
merged = original.merge(replay, on=keys, how='outer', suffixes=('_original', '_replay'), indicator=True)
both = merged[merged._merge == 'both'].copy()
summary = {
    'date_range': [str(start), str(end)],
    'available_expiry_files': len(dates),
    'replay_trades': int(len(replay)),
    'replay_wins_net': int((replay.net_pnl > 0).sum()) if len(replay) else 0,
    'replay_wr_net_pct': float(100 * (replay.net_pnl > 0).mean()) if len(replay) else None,
    'replay_gross_pnl': float(replay.gross_pnl.sum()) if len(replay) else 0,
    'replay_net_pnl': float(replay.net_pnl.sum()) if len(replay) else 0,
    'replay_worst_trade': float(replay.net_pnl.min()) if len(replay) else None,
    'original_trades_same_period': int(len(original)),
    'original_wr_net_pct': float(100 * (original.net_pnl > 0).mean()) if len(original) else None,
    'original_net_pnl': float(original.net_pnl.sum()) if len(original) else None,
    'merge_counts': {str(k): int(v) for k, v in merged._merge.value_counts().items()},
    'common_trades': int(len(both)),
}
for c in ['entry_px', 'exit_px', 'gross_pnl', 'slippage', 'brokerage', 'taxes', 'net_pnl', 'qty']:
    a = pd.to_numeric(both[c + '_original'], errors='coerce'); b = pd.to_numeric(both[c + '_replay'], errors='coerce')
    summary[c + '_exact_matches'] = int(((a - b).abs() <= .011).sum()) if len(both) else 0
    summary[c + '_mean_abs_diff'] = float((a - b).abs().mean()) if len(both) else None
summary['status'] = 'BOUNDED_ORIGINAL_RULE_RISSIN_REPLAY; source and coverage limitations remain'
(BASE / 'last30_original_rissin_replay_summary.json').write_text(json.dumps(summary, indent=2, default=str))
merged.to_csv(BASE / 'last30_original_rissin_replay_comparison.csv', index=False)
print(json.dumps(summary, indent=2, default=str), flush=True)
print('wrote', replay_path, flush=True)
