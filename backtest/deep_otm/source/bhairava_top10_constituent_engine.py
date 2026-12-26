"""
top10_constituent_engine.py
===========================
Top 10 Constituent Tracking & Microstructural Partition Engine.
Computes:
  1. Top 10 Index Trajectory & Net Balance B(t)
  2. Signed Graph Laplacian Bisection (Driving vs Opposing Blocs)
  3. Hermitian Lead-Lag Asymmetry Matrix (Primary Locomotive)
  4. Heavyweight Constituent Breadth (BR)
"""

import numpy as np
import pandas as pd
import scipy.linalg as la

TOP_10_STOCKS = [
    'HDFCBANK', 'RELIANCE', 'ICICIBANK', 'INFY', 'TCS',
    'ITC', 'LT', 'BHARTIARTL', 'AXISBANK', 'SBIN'
]

# Official approximate free-float index weights (normalized to 1.0)
TOP_10_WEIGHTS = {
    'HDFCBANK': 0.206,
    'RELIANCE': 0.176,
    'ICICIBANK': 0.140,
    'INFY': 0.104,
    'TCS': 0.075,
    'ITC': 0.068,
    'LT': 0.063,
    'BHARTIARTL': 0.061,
    'AXISBANK': 0.056,
    'SBIN': 0.052
}

class Top10ConstituentEngine:
    def __init__(self, stock_minute_series: dict[str, pd.Series]):
        """
        stock_minute_series: dict mapping stock symbol to 1m Close prices Series
        """
        self.stocks = [s for s in TOP_10_STOCKS if s in stock_minute_series]
        self.series = stock_minute_series

    def evaluate_window(self, start_ts, entry_ts, peak_ts=None):
        """
        Evaluates constituent pinning, unpinning, and lead-lag over the observation window.
        start_ts: 30 minutes before entry
        entry_ts: entry execution candle
        peak_ts: target climax candle (optional, for post-surge measurement)
        """
        closes = {}
        for s in self.stocks:
            s_data = self.series[s].loc[start_ts:entry_ts]
            if len(s_data) < 10:
                return None
            closes[s] = s_data.values

        min_len = min(len(v) for v in closes.values())
        df = pd.DataFrame({s: closes[s][:min_len] for s in self.stocks})
        norm = (df - df.iloc[0]) / df.iloc[0] * 100.0

        # 1. Weighted Trajectory & Pre-Drift
        w_traj = np.zeros(min_len)
        for s in self.stocks:
            w = TOP_10_WEIGHTS.get(s, 0.10)
            w_traj += norm[s].values * w

        pre_drift = abs(w_traj[-1] - w_traj[0])

        # Unpinning velocity in final 5 minutes
        if min_len >= 5:
            dB_dt = abs(w_traj[-1] - w_traj[-5]) / 5.0
        else:
            dB_dt = 0.0

        # 2. Signed Graph Laplacian Bisection
        rets = df.pct_change().dropna()
        N = len(self.stocks)
        if len(rets) > 5:
            corr = rets.corr().fillna(0.0).values
            D_bar = np.diag(np.sum(np.abs(corr), axis=1))
            d_inv = np.diag(1.0 / np.sqrt(np.maximum(1e-5, np.diag(D_bar))))
            L_sym = np.eye(N) - d_inv @ corr @ d_inv
            _, evecs = la.eigh(L_sym)
            v1 = evecs[:, 0]
            med = np.median(v1)
            driving_bloc = [self.stocks[i] for i in range(N) if v1[i] >= med]
            opposing_bloc = [self.stocks[i] for i in range(N) if v1[i] < med]
        else:
            driving_bloc = self.stocks[:N//2]
            opposing_bloc = self.stocks[N//2:]

        # 3. Hermitian Asymmetry Leader (tau = 2 min lag)
        tau = 2
        r_arr = rets.values
        if len(r_arr) > tau + 5:
            W_asym = np.zeros((N, N))
            for i in range(N):
                for j in range(N):
                    c_lead = np.corrcoef(r_arr[tau:, i], r_arr[:-tau, j])[0, 1]
                    c_lag = np.corrcoef(r_arr[:-tau, i], r_arr[tau:, j])[0, 1]
                    W_asym[i, j] = np.nan_to_num(c_lead - c_lag)
            H = (W_asym - W_asym.T) / (2.0j)
            _, h_evecs = la.eigh(H)
            lead_idx = np.argmax(np.abs(h_evecs[:, -1]))
            lead_stock = self.stocks[lead_idx]
        else:
            lead_stock = 'RELIANCE'

        # 4. Top 10 Breadth in final 5m
        p_now = df.iloc[-1].values
        p_prev = df.iloc[max(0, len(df)-6)].values
        ret_5m = (p_now - p_prev) / p_prev
        advancing = sum(1 for r in ret_5m if r > 0)
        declining = sum(1 for r in ret_5m if r < 0)

        return {
            'pre_drift': pre_drift,
            'dB_dt': dB_dt,
            'lead_stock': lead_stock,
            'lead_ret_pct': float(norm[lead_stock].iloc[-1] - norm[lead_stock].iloc[max(0, len(norm)-6)]),
            'driving_bloc': driving_bloc,
            'opposing_bloc': opposing_bloc,
            'advancing_count': advancing,
            'declining_count': declining,
            'call_breadth_pct': (advancing / N) * 100.0,
            'put_breadth_pct': (declining / N) * 100.0
        }
