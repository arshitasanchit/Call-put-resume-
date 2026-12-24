#!/usr/bin/env python3
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
AUDIT = REPO / "backtest/deep_otm/source/bhairava_all_sessions_audit.csv"
CONTRACTS = Path(os.environ.get("BHAIRAVA_CONTRACT_DIR", ROOT / "data/bhairava_contracts"))
DATA = ROOT / "data"
RESULTS = ROOT / "results"


def load_audit():
    audit = pd.read_csv(AUDIT).rename(columns={"opt_type": "option_type"})
    audit["date"] = pd.to_datetime(audit["date"]).dt.strftime("%Y-%m-%d")
    audit["start_time"] = audit["start_time"].astype(str).str[:5]
    return audit


def contract_path(row):
    matches = list(CONTRACTS.glob(f"{row['date']}_*_{int(row['strike'])}_{row['option_type']}.csv"))
    if len(matches) > 1:
        raise RuntimeError(matches)
    return matches[0] if matches else None


def load_contract(path):
    frame = pd.read_csv(path)
    frame["ts"] = pd.to_datetime(frame["timestamp"])
    return frame.sort_values("ts").reset_index(drop=True)


def causal_sequence(after, peak, exit_price):
    peak_bars = after[(after["low"] <= peak) & (after["high"] >= peak)]
    for _, peak_bar in peak_bars.iterrows():
        exits = after[(after["ts"] > peak_bar["ts"]) & (after["low"] <= exit_price) & (after["high"] >= exit_price)]
        if len(exits):
            return True, peak_bar["timestamp"], exits.iloc[0]["timestamp"]
    return False, None, None


def analyze():
    if not CONTRACTS.is_dir():
        raise SystemExit(f"Set BHAIRAVA_CONTRACT_DIR to restored contract CSVs; not found: {CONTRACTS}")
    audit = load_audit()
    comparison = []
    sequences = []
    sensitivity = []
    for _, row in audit.iterrows():
        path = contract_path(row)
        if path is None:
            comparison.append({"date": row["date"], "strike": row["strike"], "option_type": row["option_type"], "status": "no_exact_contract_file"})
            continue
        frame = load_contract(path)
        entry_ts = pd.Timestamp(f"{row['date']} {row['start_time']}:00+05:30")
        entry = frame[frame["ts"] == entry_ts]
        after = frame[frame["ts"] > entry_ts]
        window = after[after["ts"] <= entry_ts + pd.Timedelta(minutes=15)]
        near = frame[(frame["ts"] >= entry_ts - pd.Timedelta(minutes=1)) & (frame["ts"] <= entry_ts + pd.Timedelta(minutes=1))]
        near_entry = near[(near["low"] <= row["start_px"]) & (near["high"] >= row["start_px"])]
        peak_bars = after[(after["low"] <= row["peak_px"]) & (after["high"] >= row["peak_px"])]
        exit_bars = after[(after["low"] <= row["exit_px"]) & (after["high"] >= row["exit_px"])]
        sequence, peak_time, exit_time = causal_sequence(after, row["peak_px"], row["exit_px"])
        actual_close_15m = window["close"].iloc[-1] if len(window) else np.nan
        entry_close = entry["close"].iloc[0] if len(entry) else np.nan
        comparison.append({
            "date": row["date"],
            "expiry": frame["expiry"].iloc[0],
            "strike": row["strike"],
            "option_type": row["option_type"],
            "start_time": row["start_time"],
            "ledger_start": row["start_px"],
            "ledger_peak": row["peak_px"],
            "ledger_exit": row["exit_px"],
            "ledger_pts": row["pts_captured"],
            "bars": len(frame),
            "entry_bar_found": len(entry) == 1,
            "entry_close": entry_close,
            "entry_low": entry["low"].iloc[0] if len(entry) else np.nan,
            "entry_high": entry["high"].iloc[0] if len(entry) else np.nan,
            "entry_close_exact": bool(len(entry) and abs(entry_close - row["start_px"]) < 1e-9),
            "entry_in_range": bool(len(entry) and entry["low"].iloc[0] <= row["start_px"] <= entry["high"].iloc[0]),
            "entry_near_range": len(near_entry) > 0,
            "actual_max_high_after_entry": after["high"].max() if len(after) else np.nan,
            "actual_max_high_15m": window["high"].max() if len(window) else np.nan,
            "peak_bar_after_entry": len(peak_bars) > 0,
            "peak_first_time": peak_bars["timestamp"].iloc[0] if len(peak_bars) else None,
            "exit_bar_after_entry": len(exit_bars) > 0,
            "exit_first_time": exit_bars["timestamp"].iloc[0] if len(exit_bars) else None,
            "causal_peak_then_exit": sequence,
            "peak_sequence_time": peak_time,
            "exit_sequence_time": exit_time,
            "actual_close_15m": actual_close_15m,
            "replay_15m_entry_close": entry_close,
            "replay_15m_exit_close": actual_close_15m,
            "replay_15m_points": actual_close_15m - entry_close if len(entry) and len(window) else np.nan,
            "replay_15m_pnl_1lot_before_costs": (actual_close_15m - entry_close) * 75 if len(entry) and len(window) else np.nan,
            "status": "ok",
        })
        sequences.append({
            "date": row["date"],
            "strike": row["strike"],
            "type": row["option_type"],
            "entry_exact_bar": bool(len(entry) and entry["low"].iloc[0] <= row["start_px"] <= entry["high"].iloc[0]),
            "entry_near_bar": len(near_entry) > 0,
            "peak_bar_after_entry": len(peak_bars) > 0,
            "exit_bar_after_entry": len(exit_bars) > 0,
            "causal_peak_then_exit": sequence,
            "peak_first_time": peak_bars["timestamp"].iloc[0] if len(peak_bars) else None,
            "exit_first_time": exit_bars["timestamp"].iloc[0] if len(exit_bars) else None,
        })
        for shift in (-1, 0, 1):
            shifted_ts = entry_ts + pd.Timedelta(minutes=shift)
            shifted_entry = frame[frame["ts"] == shifted_ts]
            shifted_after = frame[frame["ts"] > shifted_ts]
            shifted_window = shifted_after[shifted_after["ts"] <= shifted_ts + pd.Timedelta(minutes=15)]
            shifted_peak_bars = shifted_after[(shifted_after["low"] <= row["peak_px"]) & (shifted_after["high"] >= row["peak_px"])]
            shifted_sequence = False
            for _, peak_bar in shifted_peak_bars.iterrows():
                if len(shifted_after[(shifted_after["ts"] > peak_bar["ts"]) & (shifted_after["low"] <= row["exit_px"]) & (shifted_after["high"] >= row["exit_px"])]):
                    shifted_sequence = True
                    break
            sensitivity.append({
                "shift_min": shift,
                "date": row["date"],
                "entry_found": len(shifted_entry) == 1,
                "entry_close_exact": bool(len(shifted_entry) and abs(shifted_entry["close"].iloc[0] - row["start_px"]) < 1e-9),
                "entry_in_range": bool(len(shifted_entry) and shifted_entry["low"].iloc[0] <= row["start_px"] <= shifted_entry["high"].iloc[0]),
                "causal_sequence": shifted_sequence,
                "replay_points": shifted_window["close"].iloc[-1] - shifted_entry["close"].iloc[0] if len(shifted_entry) and len(shifted_window) else np.nan,
            })
    comparison_frame = pd.DataFrame(comparison)
    sequence_frame = pd.DataFrame(sequences)
    sensitivity_frame = pd.DataFrame(sensitivity)
    comparison_frame.to_csv(DATA / "bhairava_comparison.csv", index=False)
    sequence_frame.to_csv(DATA / "bhairava_causal_range_sequence.csv", index=False)
    sensitivity_frame.to_csv(DATA / "bhairava_timestamp_sensitivity.csv", index=False)
    covered = comparison_frame[comparison_frame["status"] == "ok"]
    sensitivity_summary = {}
    for shift in (-1, 0, 1):
        part = sensitivity_frame[sensitivity_frame["shift_min"] == shift]
        sensitivity_summary[str(shift)] = {
            "covered_contracts": len(part),
            "entry_close_exact": int(part["entry_close_exact"].sum()),
            "entry_in_range": int(part["entry_in_range"].sum()),
            "causal_sequence": int(part["causal_sequence"].sum()),
            "fixed_15m_replay_wins_before_costs": int((part["replay_points"] > 0).sum()),
            "fixed_15m_replay_net_1lot_before_costs": round(float((part["replay_points"] * 75).sum()), 2),
        }
    audit_values = audit.copy()
    points = audit_values["pts_captured"]
    entry_prices = audit_values["start_px"]
    lots_20k = np.maximum(1, np.minimum(24, np.floor(20000 / (entry_prices * 75)).astype(int)))
    pnl_1lot = points * 75 - 65
    pnl_20k = points * (lots_20k * 75) - (lots_20k * 45 + 20)
    pnl_24lot = np.maximum(0.5, points - 0.5) * (24 * 75) - (24 * 45 + 50)
    exit_based = (audit_values["exit_px"] - audit_values["start_px"]) * 75 - 65
    summary = {
        "test_type": "bounded_upstox_1m_candle_range_diagnostic_not_full_causal_backtest",
        "status": "unverified_rejected_as_proof",
        "source_dataset": "rissin/nse-options-intraday upstox_intraday/NIFTY/NIFTY_2026.parquet",
        "covered_contracts": len(covered),
        "covered_bars_per_contract": sorted(int(value) for value in covered["bars"].unique()),
        "uncovered_claims": int((comparison_frame["status"] != "ok").sum()),
        "covered_date_min": covered["date"].min(),
        "covered_date_max": covered["date"].max(),
        "entry_bar_found": int(covered["entry_bar_found"].sum()),
        "entry_close_exact": int(covered["entry_close_exact"].sum()),
        "entry_in_range": int(covered["entry_in_range"].sum()),
        "entry_near_range": int(covered["entry_near_range"].sum()),
        "peak_bar_after_entry": int(covered["peak_bar_after_entry"].sum()),
        "exit_bar_after_entry": int(covered["exit_bar_after_entry"].sum()),
        "causal_peak_then_exit": int(covered["causal_peak_then_exit"].sum()),
        "timestamp_sensitivity": sensitivity_summary,
        "fixed_15m_replay_diagnostic": {
            "formula": "enter at stated entry bar close; exit at stated entry +15 minute bar close; 75 quantity; before costs",
            "wins": int((covered["replay_15m_points"] > 0).sum()),
            "losses": int((covered["replay_15m_points"] < 0).sum()),
            "net_1lot_before_costs": round(float(covered["replay_15m_pnl_1lot_before_costs"].sum()), 2),
            "warning": "Predetermined ledger entry times and a different exit rule; does not validate signals, ratchet exits, fills, all sessions, or the 37/37 claim.",
        },
        "engine_arithmetic_from_selected_ledger": {
            "pnl_1lot": round(float(pnl_1lot.sum()), 2),
            "pnl_20k": round(float(pnl_20k.sum()), 2),
            "pnl_24lot_engine_formula": round(float(pnl_24lot.sum()), 2),
            "actual_exit_based_pnl_1lot": round(float(exit_based.sum()), 2),
            "pts_captured_vs_exit_entry_mismatch_count": int(((points - (audit_values["exit_px"] - entry_prices)).abs() > 0.02).sum()),
            "max_gain_below_45pct": int((audit_values["max_gain_pct"] < 45).sum()),
            "warning": "Arithmetic reproduction of selected ledger fields, not independent market-data verification.",
        },
        "bot_status": "NOT_READY_NOT_APPROVED",
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "bhairava_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
