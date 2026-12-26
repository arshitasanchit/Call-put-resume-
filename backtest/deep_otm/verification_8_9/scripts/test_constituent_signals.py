#!/usr/bin/env python3
import importlib.util
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
STOCKS = ["HDFCBANK", "RELIANCE", "ICICIBANK", "INFY", "TCS", "ITC", "LT", "BHARTIARTL", "AXISBANK", "SBIN"]
WEIGHTS = {"HDFCBANK": 0.206, "RELIANCE": 0.176, "ICICIBANK": 0.140, "INFY": 0.104, "TCS": 0.075, "ITC": 0.068, "LT": 0.063, "BHARTIARTL": 0.061, "AXISBANK": 0.056, "SBIN": 0.052}
DATES = {"2026-05-25": "25May", "2026-06-01": "01Jun", "2026-06-08": "08Jun", "2026-06-15": "15Jun"}


def load_engine():
    spec = importlib.util.spec_from_file_location("bhairava_top10", REPO / "backtest/deep_otm/source/bhairava_top10_constituent_engine.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Top10ConstituentEngine


def main():
    directory_value = os.environ.get("CONSTITUENT_DIR")
    if not directory_value:
        raise SystemExit("Set CONSTITUENT_DIR to the restored 40 Kaggle constituent CSVs; failing closed")
    directory = Path(directory_value)
    if not directory.is_dir():
        raise SystemExit(f"Constituent directory not found: {directory}")
    audit_path = Path(os.environ.get("BHAIRAVA_AUDIT", REPO / "backtest/deep_otm/source/bhairava_all_sessions_audit.csv"))
    audit = pd.read_csv(audit_path)
    engine_class = load_engine()
    rows = []
    sensitivity = []
    for date, short in DATES.items():
        series = {}
        volumes = {}
        for stock in STOCKS:
            path = directory / f"{stock}_{short}.csv"
            if not path.exists():
                raise SystemExit(f"Missing required constituent file: {path}")
            frame = pd.read_csv(path, usecols=["Datetime", "Close", "Volume"])
            frame["Datetime"] = pd.to_datetime(frame["Datetime"])
            frame = frame.sort_values("Datetime").set_index("Datetime")
            if frame[["Close", "Volume"]].isna().any().any():
                raise RuntimeError(f"Missing Close/Volume values: {path}")
            series[stock] = frame["Close"]
            volumes[stock] = frame["Volume"]
        claims = audit[audit["date"] == date]
        if len(claims) != 1:
            raise RuntimeError(f"Expected one Bhairava claim for {date}")
        claim = claims.iloc[0]
        raw_entry = pd.Timestamp(f"{date} {str(claim.start_time)[:5]}:00+05:30")
        for shift in [-1, 0, 1]:
            entry = raw_entry + pd.Timedelta(minutes=shift)
            start = entry - pd.Timedelta(minutes=30)
            result = engine_class(series).evaluate_window(start, entry)
            if result is None:
                raise RuntimeError(f"Constituent window unavailable: {date} {shift}")
            n = len(STOCKS)
            call_breadth = result["advancing_count"] / n
            put_breadth = result["declining_count"] / n
            breadth = call_breadth if claim.opt_type == "CE" else put_breadth
            lead = result["lead_ret_pct"]
            passed = (lead > 0 and call_breadth >= 0.60) if claim.opt_type == "CE" else (lead < 0 and put_breadth >= 0.60)
            sensitivity.append({"date": date, "option_type": claim.opt_type, "shift_min": shift, "entry_ts": str(entry), "lead_stock": result["lead_stock"], "lead_ret_pct": lead, "dB_dt": result["dB_dt"], "call_breadth_ratio": call_breadth, "put_breadth_ratio": put_breadth, "claimed_side_breadth_ratio": breadth, "direction_gate_pass": bool(passed)})
            if shift != 0:
                continue
            volume_ratios = {}
            for stock in STOCKS:
                values = volumes[stock]
                prior = values.loc[:entry].iloc[-21:-1]
                current = values.loc[entry]
                volume_ratios[stock] = float(current / prior.mean()) if len(prior) == 20 and prior.mean() else np.nan
            rows.append({
                "date": date,
                "option_type": claim.opt_type,
                "entry_ts": str(entry),
                "window_start_ts": str(start),
                "constituent_bars_per_stock": len(series[STOCKS[0]]),
                "window_bars_per_stock": int(len(series[STOCKS[0]].loc[start:entry])),
                "lead_stock": result["lead_stock"],
                "lead_ret_pct": lead,
                "dB_dt": result["dB_dt"],
                "advancing_count": result["advancing_count"],
                "declining_count": result["declining_count"],
                "call_breadth_ratio": call_breadth,
                "put_breadth_ratio": put_breadth,
                "claimed_side_breadth_ratio": breadth,
                "direction_gate_pass_using_source_thresholds": bool(passed),
                "weighted_volume_ratio_diagnostic": float(sum(WEIGHTS[s] * volume_ratios[s] for s in STOCKS)),
                "velocity_score_source_formula": float(1 / (1 + np.exp(-np.clip(25 * (result["dB_dt"] - 0.04), -20, 20)))),
                "breadth_conf_source_formula": float(1 / (1 + np.exp(-np.clip(10 * (breadth - 0.55), -20, 20)))),
                "post_surge": None,
                "omega": None,
                "status": "pre_entry_diagnostic_only_post_surge_and_causal_exit_not_available",
                "source": "opendataforresearch/nifty-50-stocks (Kaggle metadata: Yahoo Finance API); raw Close/Volume only",
            })
    data = ROOT / "data"
    results = ROOT / "results"
    data.mkdir(parents=True, exist_ok=True)
    results.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(rows)
    sensitivity_frame = pd.DataFrame(sensitivity)
    frame.to_csv(data / "constituent_signal_diagnostics.csv", index=False)
    sensitivity_frame.to_csv(data / "constituent_timestamp_sensitivity.csv", index=False)
    sensitivity_summary = {str(shift): {"sessions": int((sensitivity_frame["shift_min"] == shift).sum()), "direction_gate_pass": int(sensitivity_frame.loc[sensitivity_frame["shift_min"] == shift, "direction_gate_pass"].sum())} for shift in [-1, 0, 1]}
    summary = {
        "test_type": "bounded_pre_entry_constituent_diagnostic_not_full_causal_backtest",
        "sessions": len(frame),
        "direction_gate_pass": int(frame["direction_gate_pass_using_source_thresholds"].sum()),
        "direction_gate_fail": int((~frame["direction_gate_pass_using_source_thresholds"]).sum()),
        "timestamp_sensitivity": sensitivity_summary,
        "warning": "Only four selected ledger sessions; entry times are predetermined by the audit. post_surge is not causally defined, so Omega and a genuine signal replay cannot be computed. Kaggle source is Yahoo Finance collected third-party data, not official NSE order-book evidence.",
        "bot_status": "NOT_READY_NOT_APPROVED",
    }
    (results / "constituent_signal_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(frame.to_string(index=False))


if __name__ == "__main__":
    main()
