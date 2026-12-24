import datetime as dt
import importlib.util
import json
import os
import sys
import types
from pathlib import Path

import pandas as pd

ROOT = Path(os.environ.get('OTM6_ROOT', '/tmp/otm6'))
DATA = Path(os.environ.get('OTM6_DATA', str(ROOT / 'data')))
SOURCE = Path(os.environ.get('OTM6_SOURCE', str(ROOT / 'source' / 'strategies')))
STRATEGY = SOURCE / 'expiry-lottery-option-buy'
SESSIONS = [
    dt.date(2021, 10, 14), dt.date(2021, 10, 21), dt.date(2021, 10, 28),
    dt.date(2021, 11, 3), dt.date(2021, 11, 11), dt.date(2021, 11, 18),
    dt.date(2021, 11, 25), dt.date(2021, 12, 2), dt.date(2021, 12, 9),
    dt.date(2021, 12, 16), dt.date(2021, 12, 23), dt.date(2021, 12, 30),
]


def option_path(day):
    return DATA / f'nifty_options_{day.day:02d}_{day.month:02d}_{day.year}.csv'


def fut_path(day):
    return DATA / f'nifty_fut_{day.day:02d}_{day.month:02d}_{day.year}.csv'


def spot_path(day):
    return DATA / f'nifty_spot{day.day:02d}_{day.month:02d}_{day.year}.csv'


def read_frame(path, shift_minutes=0):
    frame = pd.read_csv(path)
    frame['timestamp'] = pd.to_datetime(frame['date'] + ' ' + frame['time'])
    frame = frame.set_index('timestamp').sort_index()
    frame = frame.rename(columns={'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close', 'volume': 'Volume'})
    if shift_minutes:
        frame.index = frame.index + pd.Timedelta(minutes=shift_minutes)
    return frame


def install_lake_stubs(shift_minutes):
    package = types.ModuleType('nsefo_lake')
    package.__path__ = []
    config = types.ModuleType('nsefo_lake.config')
    config.fii_file = lambda: (_ for _ in ()).throw(FileNotFoundError('FII data is not used'))
    bars = types.ModuleType('nsefo_lake.bars')
    bars.load_bars = lambda *args, **kwargs: (_ for _ in ()).throw(FileNotFoundError('local bars supplied'))
    options = types.ModuleType('nsefo_lake.options')

    def load_day(day, user_filters=None):
        frame = read_frame(option_path(day), 0)
        spot = read_frame(spot_path(day), 0)
        spot_close = spot['Close']
        frame['underlying_price'] = spot_close.reindex(frame.index).to_numpy()
        if user_filters:
            for column, operator, value in user_filters:
                if column == 'symbol' and operator == '>=':
                    frame = frame[frame['symbol'] >= value]
                elif column == 'symbol' and operator == '<':
                    frame = frame[frame['symbol'] < value]
        return None, frame

    def listed_expiries():
        return {day: [day] for day in SESSIONS}

    options.load_day = load_day
    options.listed_expiries = listed_expiries
    options.options_lake_for_date = load_day
    package.config = config
    package.bars = bars
    package.options = options
    sys.modules.update({
        'nsefo_lake': package,
        'nsefo_lake.config': config,
        'nsefo_lake.bars': bars,
        'nsefo_lake.options': options,
    })


def load_futures(shift_minutes):
    frames = [read_frame(fut_path(day), shift_minutes) for day in SESSIONS]
    frame = pd.concat(frames).sort_index()
    return frame[~frame.index.duplicated(keep='last')]


def run_variant(lot_mode, shift_minutes):
    install_lake_stubs(shift_minutes)
    sys.path.insert(0, str(SOURCE))
    sys.path.insert(0, str(STRATEGY))
    for name in list(sys.modules):
        if name in ('fut_common', 'intra_options', 'listed_expiries', 'costs', 'backtest'):
            del sys.modules[name]
    import fut_common as fc

    futures = load_futures(shift_minutes)

    def local_load(symbol, start='2021-06-01', end=None):
        if symbol != 'NIFTY_F1':
            raise FileNotFoundError(symbol)
        frame = futures.copy()
        if start is not None:
            frame = frame[frame.index.date >= dt.date.fromisoformat(start)]
        if end is not None:
            frame = frame[frame.index.date <= end]
        return frame

    fc.load_cached = local_load
    if lot_mode == 'official':
        fc.lot = lambda day, mode: 50
    spec = importlib.util.spec_from_file_location('expiry_lottery_source', STRATEGY / 'backtest.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cfg = module.Config(lot_mode=lot_mode)
    trades = module.run_period(cfg, SESSIONS[0], SESSIONS[-1])
    return trades


def main():
    output = Path(os.environ.get('OTM6_OUTPUT', str(ROOT / 'results')))
    output.mkdir(exist_ok=True)
    for lot_mode in ('fixed', 'official'):
        for shift in (0, 1):
            trades = run_variant(lot_mode, shift)
            tag = f'{lot_mode}_shift{shift}'
            trades.to_csv(output / f'{tag}_trades.csv', index=False)
            records = trades.to_dict(orient='records') if len(trades) else []
            summary = {
                'lot_mode': lot_mode,
                'shift_minutes': shift,
                'sessions': [d.isoformat() for d in SESSIONS],
                'trades': len(records),
                'wins': sum(float(r['net_pnl']) > 0 for r in records),
                'losses': sum(float(r['net_pnl']) < 0 for r in records),
                'net_pnl': round(sum(float(r['net_pnl']) for r in records), 2),
                'records': records,
            }
            (output / f'{tag}_summary.json').write_text(json.dumps(summary, indent=2, default=str))
            print(tag, 'trades', len(records), 'net', summary['net_pnl'])
            for record in records:
                print(record['date'], record['symbol'], record['entry_time'], record['exit_time'], record['entry_px'], record['exit_px'], record['net_pnl'], record['exit_reason'])


if __name__ == '__main__':
    main()
