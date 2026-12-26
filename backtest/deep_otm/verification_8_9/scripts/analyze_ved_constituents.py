#!/usr/bin/env python3
import hashlib
import importlib.util
import json
import os
from pathlib import Path

import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
AUDIT_PATH = REPO / "backtest/deep_otm/source/bhairava_all_sessions_audit.csv"


def load_engine():
    spec = importlib.util.spec_from_file_location("bhairava_top10", REPO / "backtest/deep_otm/source/bhairava_top10_constituent_engine.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    directory = Path(os.environ.get("ADDYFU_MINUTE_PARQUET_DIR", ""))
    if not directory.is_dir():
        raise SystemExit("Set ADDYFU_MINUTE_PARQUET_DIR to hash-verified addyfu minute parquet files; failing closed")
    manifest = json.loads((ROOT / "data/addyfu_minute_download_manifest.json").read_text())
    engine_module = load_engine()
    stocks = engine_module.TOP_10_STOCKS
    audit = pd.read_csv(AUDIT_PATH)
    audit["date"] = pd.to_datetime(audit["date"]).dt.strftime("%Y-%m-%d")
    rows = []
    for entry in manifest["files"]:
        path = directory / entry["file"]
        data = path.read_bytes()
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise RuntimeError(f"Hash/byte mismatch: {path}")
        date = entry["date"]
        claims = audit[audit["date"] == date]
        if len(claims) != 1:
            raise RuntimeError(f"Expected one audit claim for {date}")
        claim = claims.iloc[0]
        table = pq.read_table(path, columns=["symbol", "datetime", "close", "volume"])
        series = {}
        volumes = {}
        for stock in stocks:
            frame = table.filter(pc.equal(table.column("symbol"), stock)).to_pandas()
            if frame.empty:
                raise RuntimeError(f"Missing constituent {stock} for {date}")
            frame["datetime"] = pd.to_datetime(frame["datetime"])
            frame = frame.sort_values("datetime").set_index("datetime")
            if frame[["close", "volume"]].isna().any().any():
                raise RuntimeError(f"Missing Close/Volume values for {stock} on {date}")
            series[stock] = frame["close"]
            volumes[stock] = frame["volume"]
        engine = engine_module.Top10ConstituentEngine(series)
        raw_entry = pd.Timestamp(f"{date} {str(claim['start_time'])[:5]}:00+05:30")
        for shift in [-1, 0, 1]:
            entry_ts = raw_entry + pd.Timedelta(minutes=shift)
            start = entry_ts - pd.Timedelta(minutes=30)
            result = engine.evaluate_window(start, entry_ts)
            if result is None:
                raise RuntimeError(f"Constituent window unavailable: {date} {shift}")
            count = len(stocks)
            call_breadth = result["advancing_count"] / count
            put_breadth = result["declining_count"] / count
            passed = (result["lead_ret_pct"] > 0 and call_breadth >= 0.60) if claim["opt_type"] == "CE" else (result["lead_ret_pct"] < 0 and put_breadth >= 0.60)
            volume_ratios = {}
            for stock in stocks:
                values = volumes[stock]
                prior = values.loc[:entry_ts].iloc[-21:-1]
                current = values.loc[entry_ts]
                volume_ratios[stock] = float(current / prior.mean()) if len(prior) == 20 and prior.mean() else float("nan")
            rows.append({
                "date": date,
                "option_type": claim["opt_type"],
                "shift_min": shift,
                "entry_ts": str(entry_ts),
                "window_start_ts": str(start),
                "constituent_bars_per_stock": min(len(series[stock]) for stock in stocks),
                "window_bars_per_stock": min(len(series[stock].loc[start:entry_ts]) for stock in stocks),
                "lead_stock": result["lead_stock"],
                "lead_ret_pct": float(result["lead_ret_pct"]),
                "dB_dt": float(result["dB_dt"]),
                "advancing_count": int(result["advancing_count"]),
                "declining_count": int(result["declining_count"]),
                "call_breadth_ratio": float(call_breadth),
                "put_breadth_ratio": float(put_breadth),
                "direction_gate_pass_using_source_thresholds": bool(passed),
                "weighted_volume_ratio_diagnostic": float(sum(engine_module.TOP_10_WEIGHTS[stock] * volume_ratios[stock] for stock in stocks)),
                "post_surge": None,
                "omega": None,
                "status": "pre_entry_diagnostic_only_post_surge_and_causal_exit_not_available",
                "source": "addyfu/zerodha-data minute-2026-11; third-party candles",
            })
    frame = pd.DataFrame(rows)
    destination = ROOT / "data/ved/nov16_constituent_diagnostic.csv"
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination, index=False)
    sensitivity = {}
    for shift in [-1, 0, 1]:
        part = frame[frame["shift_min"] == shift]
        sensitivity[str(shift)] = {
            "sessions": len(part),
            "direction_gate_pass": int(part["direction_gate_pass_using_source_thresholds"].sum()),
        }
    summary = {
        "test_type": "bounded_pre_entry_constituent_diagnostic_not_full_causal_backtest",
        "sessions": len(frame["date"].unique()),
        "source_dataset": "addyfu/zerodha-data minute-2026-11",
        "raw_market_data_committed": False,
        "timestamp_sensitivity": sensitivity,
        "warning": "Only the 2026-11-16 ledger session is covered. post_surge is not causally defined, so Omega, genuine entry signals, ratchet exits and fills cannot be replayed. Third-party candles are not official NSE order-book evidence.",
        "bot_status": "NOT_READY_NOT_APPROVED",
    }
    results = ROOT / "results/ved"
    results.mkdir(parents=True, exist_ok=True)
    (results / "nov16_constituent_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(frame.to_string(index=False))


if __name__ == "__main__":
    main()
