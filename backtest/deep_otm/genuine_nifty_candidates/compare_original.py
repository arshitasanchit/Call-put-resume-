import json
import os
from collections import Counter
from pathlib import Path
import pandas as pd

repo=Path(os.environ.get('GENUINE_REPO', str(Path(__file__).resolve().parents[3])))
out=Path(os.environ.get('GENUINE_RESULTS', str(Path(__file__).resolve().parent / 'results')))
configs={
 'writer-flow':('writer_flow_otm.csv',[
  ('writer-flow_fixed_shift0','writer-flow_fixed_shift0_trades.csv'),
  ('writer-flow_fixed_shift1','writer-flow_fixed_shift1_trades.csv'),
  ('writer-flow_official_shift1','writer-flow_official_shift1_trades.csv')]),
 'filtered-orb':('filtered_orb.csv',[
  ('filtered-orb_fixed_shift0','filtered-orb_fixed_shift0_trades.csv'),
  ('filtered-orb_fixed_shift1','filtered-orb_fixed_shift1_trades.csv'),
  ('filtered-orb_official_shift1','filtered-orb_official_shift1_trades.csv')]),
 'swing-break':('swing_break_call.csv',[
  ('swing-break_fixed_shift0','swing-break_fixed_shift0_trades.csv'),
  ('swing-break_fixed_shift1','swing-break_fixed_shift1_trades.csv'),
  ('swing-break_official_shift1','swing-break_official_shift1_trades.csv'),
  ('swing-break_fixed_shift1_avoid0dte_false','swing-break_fixed_shift1_avoid0dte_false_trades.csv')]),
}

def rows(df):
    result=[]
    for _,r in df.iterrows():
        result.append({
            'date':str(r['date']), 'entry_time':str(r['entry_time']), 'exit_time':str(r['exit_time']),
            'side':str(r['side']), 'exit_reason':str(r['exit_reason']), 'symbol':str(r['symbol']),
            'qty':int(r['qty']), 'orders':int(r['orders']), 'entry_px':round(float(r['entry_px']),2),
            'exit_px':round(float(r['exit_px']),2), 'gross_pnl':round(float(r['gross_pnl']),2),
            'slippage':round(float(r['slippage']),2), 'brokerage':round(float(r['brokerage']),2),
            'taxes':round(float(r['taxes']),2), 'net_pnl':round(float(r['net_pnl']),2), 'margin':round(float(r['margin']),2),
        })
    return result

def key(r, full=False):
    fields=['date','symbol','entry_time','exit_time','side','exit_reason']
    if full:
        fields += ['qty','orders','entry_px','exit_px','gross_pnl','slippage','brokerage','taxes','net_pnl','margin']
    else:
        fields += ['entry_px','exit_px']
    return tuple(r[x] for x in fields)

def trade_key(r):
    return (r['date'],r['symbol'],r['entry_time'],r['exit_time'],r['side'],r['exit_reason'])

def metrics(rs):
    net=[r['net_pnl'] for r in rs]
    cum=pd.Series(net).cumsum(); peak=cum.cummax().clip(lower=0)
    dd=max(0.0,float((peak-cum).max())) if net else 0.0
    gp=round(sum(x for x in net if x>0),2); gl=round(-sum(x for x in net if x<0),2)
    return {'trades':len(rs),'wins':sum(x>0 for x in net),'losses':sum(x<0 for x in net),'wr':round(100*sum(x>0 for x in net)/len(net),4) if net else 0.0,'net_pnl':round(sum(net),2),'max_drawdown':round(dd,2),'worst':round(min(net),2) if net else 0.0,'profit_factor':round(gp/gl,4) if gl else None}

result={}
for strategy,(original_file,variants) in configs.items():
    original_df=pd.read_csv(repo/'backtest/deep_otm/source'/original_file)
    original_df=original_df[(original_df.date>='2021-10-01')&(original_df.date<='2021-12-30')]
    original=rows(original_df)
    entry={'original_file':original_file,'original':metrics(original),'variants':{}}
    for name,filename in variants:
        new=rows(pd.read_csv(out/filename))
        exact=Counter(key(r,True) for r in original)
        new_exact=Counter(key(r,True) for r in new)
        price=Counter(key(r,False) for r in original)
        new_price=Counter(key(r,False) for r in new)
        symbol_date=Counter((r['date'],r['symbol']) for r in original)
        new_symbol_date=Counter((r['date'],r['symbol']) for r in new)
        original_keys=Counter(trade_key(r) for r in original)
        new_keys=Counter(trade_key(r) for r in new)
        only_new_keys=new_keys-original_keys
        only_original_keys=original_keys-new_keys
        def expand(counter, source):
            lookup={trade_key(r):r for r in source}
            return [lookup[k] for k,n in counter.items() for _ in range(n)]
        entry['variants'][name]={
            'result':metrics(new),
            'exact_original_matches':sum((exact & new_exact).values()),
            'exact_price_time_matches':sum((price & new_price).values()),
            'original_symbol_date_matches':sum((symbol_date & new_symbol_date).values()),
            'result_only':expand(only_new_keys,new),
            'original_only':expand(only_original_keys,original),
        }
    result[strategy]=entry
(out/'original_comparisons.json').write_text(json.dumps(result,indent=2)+'\n')
for strategy,entry in result.items():
    print('\n',strategy,'ORIGINAL',entry['original'])
    for name,v in entry['variants'].items():
        print(name,v['result'],'exact',v['exact_original_matches'],'price_time',v['exact_price_time_matches'],'symbol_date',v['original_symbol_date_matches'],'result_only',len(v['result_only']),'original_only',len(v['original_only']))
