import argparse
import contextlib
import csv
import datetime as dt
import importlib.util
import io as text_io
import json
import os
import re
import shutil
import sys
import types
from pathlib import Path

import pandas as pd

REPO = Path(os.environ.get('GENUINE_REPO', str(Path(__file__).resolve().parents[3])))
HELPERS = REPO / 'backtest/deep_otm/kaggle_nifty_genuine_chunk/source/strategies'
SOURCE = REPO / 'backtest/deep_otm/source'
DATA = Path(os.environ.get('GENUINE_DATA', '/tmp/otm6/q4'))
VIX = REPO / 'backtest/weekly_strangle/data/IndiaVIX_HF_decoded.csv'
EXCLUDED = {dt.date(2021, 11, 4)}
STRATEGIES = {
    'writer-flow': ('writer-flow-otm-buy_backtest.py', 'writer-flow-otm-buy_strategy_exact.json'),
    'filtered-orb': ('filtered-opening-range-option-buy_backtest.py', 'filtered-opening-range-option-buy_strategy_exact.json'),
    'swing-break': ('swing-high-break-call_backtest.py', 'swing-high-break-call_strategy_exact.json'),
}
SYMBOL_RE = re.compile(r'^(?:NIFTY)?(\d{2}[A-Z]{3}\d{2})\d+(?:CE|PE)$')


def day_from_option_name(path):
    match = re.search(r'_(\d{2})_(\d{2})_(\d{4})\.csv$', path.name)
    if not match:
        raise ValueError(path)
    day, month, year = map(int, match.groups())
    return dt.date(year, month, day)


def day_from_fut_name(path):
    match = re.search(r'_(\d{2})_(\d{2})_(\d{4})\.csv$', path.name)
    if not match:
        raise ValueError(path)
    day, month, year = map(int, match.groups())
    return dt.date(year, month, day)


def day_from_spot_name(path):
    match = re.search(r'(\d{2})_(\d{2})_(\d{4})\.csv$', path.name)
    if not match:
        raise ValueError(path)
    day, month, year = map(int, match.groups())
    return dt.date(year, month, day)


def label_from_symbol(symbol):
    match = SYMBOL_RE.match(symbol)
    if not match:
        return None
    return dt.datetime.strptime(match.group(1), '%d%b%y').date()


def build_expiries():
    result = {}
    metadata = []
    for path in sorted((DATA / 'nifty_options').glob('*.csv')):
        day = day_from_option_name(path)
        labels = set()
        with path.open(newline='') as handle:
            for row in csv.DictReader(handle):
                label = label_from_symbol(row['symbol'])
                if label:
                    labels.add(label)
        if day in EXCLUDED:
            metadata.append({'date': day.isoformat(), 'status': 'excluded_non_standard_session', 'labels': sorted(x.isoformat() for x in labels)})
            continue
        if len(labels) != 1:
            metadata.append({'date': day.isoformat(), 'status': 'excluded_ambiguous_or_missing_expiry', 'labels': sorted(x.isoformat() for x in labels)})
            continue
        label = next(iter(labels))
        result[day] = [label]
        metadata.append({'date': day.isoformat(), 'status': 'included', 'label': label.isoformat(), 'file': path.name})
    return result, metadata


def read_frame(path, shift_minutes=0):
    frame = pd.read_csv(path)
    frame['timestamp'] = pd.to_datetime(frame['date'] + ' ' + frame['time'])
    frame = frame.set_index('timestamp').sort_index()
    frame = frame.rename(columns={'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close', 'volume': 'Volume', 'oi': 'OI'})
    if shift_minutes:
        frame.index = frame.index + pd.Timedelta(minutes=shift_minutes)
    return frame


def option_path(day):
    return DATA / 'nifty_options' / f'nifty_options_{day.day:02d}_{day.month:02d}_{day.year}.csv'


def fut_path(day):
    return DATA / 'nifty_fut' / f'nifty_fut_{day.day:02d}_{day.month:02d}_{day.year}.csv'


def spot_path(day):
    return DATA / 'nifty_spot' / f'nifty_spot{day.day:02d}_{day.month:02d}_{day.year}.csv'


def load_spot(day):
    return read_frame(spot_path(day), 0)


def load_futures(shift_minutes):
    frames = []
    for path in sorted((DATA / 'nifty_fut').glob('*.csv')):
        if day_from_fut_name(path) in EXCLUDED:
            continue
        frames.append(read_frame(path, shift_minutes))
    frame = pd.concat(frames).sort_index()
    return frame[~frame.index.duplicated(keep='last')]


def load_spot_all():
    frames = [load_spot(day_from_spot_name(path)) for path in sorted((DATA / 'nifty_spot').glob('*.csv')) if day_from_spot_name(path) not in EXCLUDED]
    frame = pd.concat(frames).sort_index()
    return frame[~frame.index.duplicated(keep='last')]


def load_vix():
    frame = pd.read_csv(VIX)
    frame['timestamp'] = pd.to_datetime(frame['date']) + pd.Timedelta(hours=9, minutes=15)
    frame = frame.set_index('timestamp').sort_index()
    frame = frame.rename(columns={'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close'})
    frame['Volume'] = 0
    return frame


def install_lake_stubs(expiries):
    package = types.ModuleType('nsefo_lake')
    package.__path__ = []
    config = types.ModuleType('nsefo_lake.config')
    config.fii_file = lambda: (_ for _ in ()).throw(FileNotFoundError('FII data is not used'))
    bars = types.ModuleType('nsefo_lake.bars')
    bars.load_bars = lambda *args, **kwargs: (_ for _ in ()).throw(FileNotFoundError('local bars supplied'))
    options = types.ModuleType('nsefo_lake.options')

    def load_day(day, user_filters=None):
        frame = read_frame(option_path(day), 0)
        spot = load_spot(day)
        frame['underlying_price'] = spot['Close'].reindex(frame.index).to_numpy()
        if user_filters:
            for column, operator, value in user_filters:
                if column == 'symbol' and operator == '>=':
                    frame = frame[frame['symbol'] >= value]
                elif column == 'symbol' and operator == '<':
                    frame = frame[frame['symbol'] < value]
        return None, frame

    options.load_day = load_day
    options.listed_expiries = lambda: expiries
    options.options_lake_for_date = load_day
    package.config = config
    package.bars = bars
    package.options = options
    sys.modules.update({'nsefo_lake': package, 'nsefo_lake.config': config, 'nsefo_lake.bars': bars, 'nsefo_lake.options': options})


def max_drawdown(values):
    if not values:
        return 0.0
    cumulative = pd.Series(values).cumsum()
    running_peak = cumulative.cummax().clip(lower=0)
    return max(0.0, float((running_peak - cumulative).max()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('strategy', choices=STRATEGIES)
    parser.add_argument('--lot-mode', choices=['fixed', 'official'], default='fixed')
    parser.add_argument('--shift', type=int, choices=[0, 1], default=0)
    parser.add_argument('--start', default='2021-10-01')
    parser.add_argument('--end', default='2021-12-30')
    parser.add_argument('--avoid-0dte', choices=['true', 'false'], default=None)
    parser.add_argument('--output', default=os.environ.get('GENUINE_OUTPUT', '/tmp/otm6/candidate_results'))
    args = parser.parse_args()
    start = dt.date.fromisoformat(args.start)
    end = dt.date.fromisoformat(args.end)
    expiries, metadata = build_expiries()
    install_lake_stubs(expiries)
    sys.path.insert(0, str(HELPERS))
    import fut_common as fc
    futures = load_futures(args.shift)
    spot = load_spot_all()
    vix = load_vix()

    def local_load(symbol, start='2021-06-01', end=None):
        if symbol == 'NIFTY_F1':
            frame = futures.copy()
        elif symbol == 'NIFTY':
            frame = spot.copy()
        elif symbol == 'INDIAVIX':
            frame = vix.copy()
        else:
            raise FileNotFoundError(symbol)
        if start is not None:
            frame = frame[frame.index.date >= dt.date.fromisoformat(start)]
        if end is not None:
            frame = frame[frame.index.date <= end]
        return frame

    fc.load_cached = local_load
    fc.lot = lambda day, mode: 50 if mode == 'official' else 65
    source_script, source_config = STRATEGIES[args.strategy]
    work = Path(os.environ.get('GENUINE_WORK', '/tmp/otm6/work')) / args.strategy
    work.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE / source_script, work / 'backtest.py')
    shutil.copyfile(SOURCE / source_config, work / 'strategy.json')
    spec = importlib.util.spec_from_file_location(f'{args.strategy}_source', work / 'backtest.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cfg = module.Config(lot_mode=args.lot_mode)
    if args.avoid_0dte is not None and hasattr(cfg, 'avoid_0dte'):
        cfg.avoid_0dte = args.avoid_0dte == 'true'
    capture = text_io.StringIO()
    with contextlib.redirect_stdout(capture):
        trades = module.run_period(cfg, start, end)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    tag = f'{args.strategy}_{args.lot_mode}_shift{args.shift}'
    if args.avoid_0dte is not None:
        tag += f'_avoid0dte_{args.avoid_0dte}'
    trades.to_csv(output / f'{tag}_trades.csv', index=False)
    (output / f'{tag}_stdout.txt').write_text(capture.getvalue())
    records = trades.to_dict(orient='records') if len(trades) else []
    net = [float(row['net_pnl']) for row in records]
    gross_profit = round(sum(x for x in net if x > 0), 2)
    gross_loss = round(-sum(x for x in net if x < 0), 2)
    summary = {
        'strategy': args.strategy,
        'lot_mode': args.lot_mode,
        'shift_minutes': args.shift,
        'start': args.start,
        'end': args.end,
        'avoid_0dte': getattr(cfg, 'avoid_0dte', None),
        'available_sessions': [day.isoformat() for day in sorted(expiries) if start <= day <= end],
        'excluded_sessions': [row for row in metadata if row['status'] != 'included' and start <= dt.date.fromisoformat(row['date']) <= end],
        'trades': len(records),
        'wins': sum(x > 0 for x in net),
        'losses': sum(x < 0 for x in net),
        'flat': sum(x == 0 for x in net),
        'wr': round(100 * sum(x > 0 for x in net) / len(net), 4) if net else 0.0,
        'net_pnl': round(sum(net), 2),
        'gross_profit': gross_profit,
        'gross_loss': gross_loss,
        'profit_factor': round(gross_profit / gross_loss, 4) if gross_loss else None,
        'max_drawdown': round(max_drawdown(net), 2),
        'worst': round(min(net), 2) if net else 0.0,
        'best': round(max(net), 2) if net else 0.0,
        'exit_reasons': trades['exit_reason'].value_counts().to_dict() if len(trades) else {},
        'records': records,
    }
    (output / f'{tag}_summary.json').write_text(json.dumps(summary, indent=2, default=str) + '\n')
    (output / f'{tag}_coverage.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'records'}, indent=2, default=str))
    print('STDOUT:', capture.getvalue())


if __name__ == '__main__':
    main()
