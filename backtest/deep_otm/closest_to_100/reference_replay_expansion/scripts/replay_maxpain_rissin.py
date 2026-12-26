import os,csv,datetime,math,json,time
import pandas as pd
import pyarrow.parquet as pq
BASE='/tmp/verify_data'
DATE_DIR=BASE+'/maxpain_dates';os.makedirs(DATE_DIR,exist_ok=True)
LOG='/tmp/common_nifty_backtests/strategies/max-pain-offset-call-write/trade_logs/max_pain_buffered_call_written_monthly_2021-10-01_2026-09-30.csv'
LOG='/tmp/common_nifty_backtests/strategies/max-pain-offset-call-write/trade_logs/max_pain_buffered_call_writing_monthly_2021-10-01_2026-09-30.csv'
rows=list(csv.DictReader(open(LOG)))
# fully covered by rissin: expiry through 2026-06-30 and from 2024-10-01
sel=[r for r in rows if r['expiry']>='2024-10-01' and r['expiry']<='2026-06-30']
needed={}
for r in sel:
 for d in [r['date'],r['expiry']]: needed.setdefault(d,set()).add(int(d[:4]))
cols=['date','timestamp','expiry','strike','option_type','open','close','volume','oi','source','granularity']
print('selected trades',len(sel),'dates',len(needed))
for d,years in sorted(needed.items()):
 for y in years:
  out=f'{DATE_DIR}/{d}.parquet'
  if os.path.exists(out):continue
  p=f'{BASE}/rissin/upstox_intraday/NIFTY/NIFTY_{y}.parquet'
  if not os.path.exists(p):continue
  pf=pq.ParquetFile(p);parts=[]
  for i in range(pf.metadata.num_row_groups):
   t=pf.read_row_group(i,columns=cols).to_pandas()
   sub=t[t.date==d]
   if len(sub):parts.append(sub)
  if parts:
   df=pd.concat(parts,ignore_index=True)
   df.to_parquet(out,index=False)
   print('extracted',d,y,len(df))
  else: print('NO ROWS',d,y)
# spot
spot=pd.read_parquet(BASE+'/trademarkk/index/NIFTY.parquet')
spot=spot[['timestamp','close']].rename(columns={'close':'spot_close'})
# costs import
import sys
sys.path.insert(0,'/tmp/common_nifty_backtests/strategies')
from costs import trade_costs,strategy_charges
charges=strategy_charges('/tmp/common_nifty_backtests/strategies/max-pain-offset-call-write')

def load_date(d):
 p=f'{DATE_DIR}/{d}.parquet'
 return pd.read_parquet(p) if os.path.exists(p) else None

def quote(df,d,E,K,typ,ts):
 if df is None:return None
 sub=df[(df.expiry==E)&(df.strike==K)&(df.option_type==typ)&(df.timestamp>=ts)]
 if sub.empty:return None
 sub=sub.sort_values('timestamp')
 return float(sub.open.iloc[0]),sub.timestamp.iloc[0]

def max_pain(df,d,spot_ts,S,n=12,expiry=None):
 if df is None:return None
 if expiry is not None:
  df=df[df.expiry==expiry]
 at=df[df.timestamp<spot_ts]
 if at.empty:return None
 at=at[at.timestamp==at.timestamp.max()]
 ks=sorted(k for k in set(at.strike) if abs(k-S)<=n*50)
 if len(ks)<3:return None
 ce=[];pe=[]
 for k in ks:
  ce.append(at[(at.strike==k)&(at.option_type=='CE')].oi.sum())
  pe.append(at[(at.strike==k)&(at.option_type=='PE')].oi.sum())
 a=list(map(float,ks));ce=list(map(float,ce));pe=list(map(float,pe))
 loss=[(sum(c*max(s-k,0) for c,k in zip(ce,a))+sum(p*max(k-s,0) for p,k in zip(pe,a))) for s in a]
 return float(a[int(min(range(len(a)), key=lambda i: loss[i]))])

out=[]
for r in sel:
 d=r['date'];E=r['expiry'];K0=int(r['call_strike'])
 entry_df=load_date(d);exit_df=load_date(E)
 rec={'date':d,'expiry':E,'orig_max_pain':float(r['max_pain']),'orig_strike':K0,'orig_entry':float(r['entry_px']),'orig_exit':float(r['exit_px']),'orig_net':float(r['net_pnl'])}
 if entry_df is None or exit_df is None:
  rec['status']='missing_date_data';out.append(rec);continue
 ts=pd.Timestamp(f'{d} 15:00',tz='Asia/Kolkata');tx=pd.Timestamp(f'{E} 15:15',tz='Asia/Kolkata')
 sp=spot[spot.timestamp<ts]
 if sp.empty:
  rec['status']='missing_spot';out.append(rec);continue
 S=float(sp.spot_close.iloc[-1])
 mp=max_pain(entry_df,d,ts,S,expiry=E)
 rec['spot_before_entry']=S;rec['computed_max_pain']=mp
 if mp is None:
  rec['status']='no_oi';out.append(rec);continue
 K=math.ceil(mp*1.05/50)*50
 rec['computed_strike']=K
 e=quote(entry_df,d,E,K,'CE',ts);x=quote(exit_df,E,E,K,'CE',tx)
 rec['entry_quote']=e;rec['exit_quote']=x
 if e is None or x is None:
  rec['status']='missing_quote';out.append(rec);continue
 ep,et=e[0],e[1];xp,xt=x[0],x[1]
 rec.update(entry_time=str(et),exit_time=str(xt),entry_px=ep,exit_px=xp)
 for mode,qty in [('fixed65',65),('official',75 if datetime.date.fromisoformat(d)<datetime.date(2025,12,31) else 65)]:
  gross=(ep-xp)*qty
  brk,tax,slip=trade_costs(charges,datetime.date.fromisoformat(d),sell=ep*qty,buy=xp*qty,orders=2,qty=qty,kind='option')
  net=gross-slip-brk-tax
  rec[mode]={'qty':qty,'gross':round(gross,2),'brokerage':brk,'taxes':tax,'slippage':slip,'net':round(net,2)}
 rec['status']='ok'
 out.append(rec)
json.dump(out,open(BASE+'/maxpain_rissin_replay.json','w'),indent=2,default=str)
for rec in out:
 print(rec)
print('\nSUMMARY')
ok=[r for r in out if r['status']=='ok']
print('ok',len(ok),'of',len(sel))
for mode in ['fixed65','official']:
 vals=[r[mode]['net'] for r in ok]
 print(mode,'trades',len(vals),'wins',sum(v>0 for v in vals),'WR',100*sum(v>0 for v in vals)/len(vals) if vals else None,'net',round(sum(vals),2),'worst',round(min(vals),2) if vals else None)
print('max pain matches',sum(r.get('computed_max_pain')==r['orig_max_pain'] for r in ok),'strike matches',sum(r.get('computed_strike')==r['orig_strike'] for r in ok),'entry matches',sum(abs(r.get('entry_px',-999)-r['orig_entry'])<0.011 for r in ok),'exit matches',sum(abs(r.get('exit_px',-999)-r['orig_exit'])<0.011 for r in ok))
