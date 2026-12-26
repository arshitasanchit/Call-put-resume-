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
NO_TRADE_PATH = REPO / "backtest/deep_otm/source/bhairava_non_traded_audit.csv"


def load_engine():
    spec = importlib.util.spec_from_file_location("bhairava_top10", REPO / "backtest/deep_otm/source/bhairava_top10_constituent_engine.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_bytes(path, entry):
    data = path.read_bytes()
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise RuntimeError(f"Hash/byte mismatch: {path}")


def load_mirror(date, directory, entries, stocks, hashes):
    series = {}
    volumes = {}
    for stock in stocks:
        entry = entries[stock]
        path = directory / entry["file"]
        if stock not in hashes:
            verify_bytes(path, entry)
            hashes[stock] = True
        frame = pq.read_table(path, columns=["timestamp", "close", "volume"]).to_pandas()
        frame["timestamp"] = pd.to_datetime(frame["timestamp"])
        frame = frame[frame["timestamp"].dt.strftime("%Y-%m-%d") == date]
        if frame.empty:
            raise RuntimeError(f"Missing mirror rows for {stock} on {date}")
        frame = frame.sort_values("timestamp").set_index("timestamp")
        if frame[["close", "volume"]].isna().any().any():
            raise RuntimeError(f"Missing Close/Volume values for {stock} on {date}")
        series[stock] = frame["close"]
        volumes[stock] = frame["volume"]
    return series, volumes, "mvignesh2k19/nifty50-stocks-1min-2021-2026-mirror"


def load_addyfu(date, entry, directory, stocks):
    path = directory / entry["file"]
    verify_bytes(path, entry)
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
    return series, volumes, "addyfu/zerodha-data minute releases"


def main():
    addyfu_dir = Path(os.environ.get("ADDYFU_MINUTE_PARQUET_DIR", ""))
    mirror_dir = Path(os.environ.get("MVIGNESH_PARQUET_DIR", ""))
    if not addyfu_dir.is_dir() and not mirror_dir.is_dir():
        raise SystemExit("Set ADDYFU_MINUTE_PARQUET_DIR and/or MVIGNESH_PARQUET_DIR; failing closed")
    manifest_path = Path(os.environ.get("ADDYFU_MINUTE_MANIFEST", ROOT / "data/addyfu_minute_download_manifest.json"))
    manifest = json.loads(manifest_path.read_text())
    mirror_manifest_path = Path(os.environ.get("MVIGNESH_MANIFEST", ""))
    mirror_manifest = json.loads(mirror_manifest_path.read_text()) if mirror_manifest_path else {"files": []}
    mirror_entries = {entry["stock"]: entry for entry in mirror_manifest.get("files", []) if entry.get("status") == "verified"}
    mirror_hashes = {}
    addyfu_entries = {entry["date"]: entry for entry in manifest.get("files", [])}
    output_data = Path(os.environ.get("CONSTITUENT_DATA_OUT", ROOT / "data/all_constituents"))
    output_results = Path(os.environ.get("CONSTITUENT_RESULTS_OUT", ROOT / "results/all_constituents"))
    cutoff = os.environ.get("MIRROR_CUTOFF", "2026-06-19")
    engine_module = load_engine()
    stocks = engine_module.TOP_10_STOCKS
    audit = pd.read_csv(AUDIT_PATH)
    audit["date"] = pd.to_datetime(audit["date"]).dt.strftime("%Y-%m-%d")
    no_trade = set(pd.read_csv(NO_TRADE_PATH)["date"].astype(str))
    claim_dates = sorted(audit["date"].unique())
    rows = []
    coverage = []
    source_loaded_dates = set()
    for date in claim_dates:
        use_mirror = mirror_dir.is_dir() and date <= cutoff and len(mirror_entries) == len(stocks)
        entry = addyfu_entries.get(date)
        if not use_mirror and entry is None:
            coverage.append({"date": date, "status": "asset_absent"})
            continue
        fallback = False
        if use_mirror:
            try:
                series, volumes, source = load_mirror(date, mirror_dir, mirror_entries, stocks, mirror_hashes)
            except Exception as exc:
                if entry is None:
                    coverage.append({"date": date, "status": "load_failed", "error": f"{type(exc).__name__}: {exc}"})
                    continue
                use_mirror = False
                fallback = True
        if not use_mirror:
            try:
                series, volumes, source = load_addyfu(date, entry, addyfu_dir, stocks)
            except Exception as exc:
                coverage.append({"date": date, "status": "load_failed", "error": f"{type(exc).__name__}: {exc}"})
                continue
        source_loaded_dates.add(date)
        try:
            claims = audit[audit["date"] == date]
            if len(claims) != 1:
                raise RuntimeError(f"Expected one audit claim for {date}")
            claim = claims.iloc[0]
            engine = engine_module.Top10ConstituentEngine(series)
        except Exception as exc:
            coverage.append({"date": date, "status": "load_failed", "error": f"{type(exc).__name__}: {exc}"})
            continue
        local_rows = []
        successful_shifts = 0
        raw_entry = pd.Timestamp(f"{date} {str(claim['start_time'])[:5]}:00+05:30")
        for shift in [-1, 0, 1]:
            try:
                entry_ts = raw_entry + pd.Timedelta(minutes=shift)
                start = entry_ts - pd.Timedelta(minutes=30)
                result = engine.evaluate_window(start, entry_ts)
                if result is None:
                    raise RuntimeError("Constituent window unavailable")
                count = len(stocks)
                call_breadth = result["advancing_count"] / count
                put_breadth = result["declining_count"] / count
                breadth_pass = call_breadth >= 0.60 if claim["opt_type"] == "CE" else put_breadth >= 0.60
                direction_pass = (result["lead_ret_pct"] > 0 and breadth_pass) if claim["opt_type"] == "CE" else (result["lead_ret_pct"] < 0 and breadth_pass)
                volume_ratios = {}
                for stock in stocks:
                    values = volumes[stock]
                    prior = values.loc[:entry_ts].iloc[-21:-1]
                    current = values.loc[entry_ts]
                    volume_ratios[stock] = float(current / prior.mean()) if len(prior) == 20 and prior.mean() else float("nan")
                weighted_volume = float(sum(engine_module.TOP_10_WEIGHTS[stock] * volume_ratios[stock] for stock in stocks))
                volume_evaluable = all(len(volumes[stock].loc[:entry_ts].iloc[-21:-1]) == 20 for stock in stocks)
                velocity_pass = float(result["dB_dt"]) >= 0.05
                volume_pass = bool(volume_evaluable and weighted_volume >= 2.5)
                invariant_pass = bool(velocity_pass and breadth_pass and volume_pass)
                local_rows.append({
                    "date": date,
                    "option_type": claim["opt_type"],
                    "shift_min": shift,
                    "entry_ts": str(entry_ts),
                    "window_start_ts": str(start),
                    "source_no_trade_cash": date in no_trade,
                    "source_dataset": source,
                    "mirror_fallback": fallback,
                    "constituent_bars_per_stock": min(len(series[stock]) for stock in stocks),
                    "window_bars_per_stock": min(len(series[stock].loc[start:entry_ts]) for stock in stocks),
                    "lead_stock": result["lead_stock"],
                    "lead_ret_pct": float(result["lead_ret_pct"]),
                    "dB_dt": float(result["dB_dt"]),
                    "advancing_count": int(result["advancing_count"]),
                    "declining_count": int(result["declining_count"]),
                    "call_breadth_ratio": float(call_breadth),
                    "put_breadth_ratio": float(put_breadth),
                    "direction_gate_pass_using_source_thresholds": bool(direction_pass),
                    "velocity_gate_pass": velocity_pass,
                    "breadth_gate_pass": bool(breadth_pass),
                    "volume_shock_evaluable": bool(volume_evaluable),
                    "weighted_volume_ratio_diagnostic": weighted_volume,
                    "volume_shock_pass": volume_pass,
                    "source_invariant_diagnostic_pass": invariant_pass,
                    "post_surge": None,
                    "omega": None,
                    "status": "pre_entry_diagnostic_only_not_full_causal_backtest",
                })
                successful_shifts += 1
            except Exception as exc:
                local_rows.append({"date": date, "shift_min": shift, "source_no_trade_cash": date in no_trade, "source_dataset": source, "mirror_fallback": fallback, "status": "shift_failed", "error": f"{type(exc).__name__}: {exc}"})
        rows.extend(local_rows)
        status = "ok" if successful_shifts == 3 else "partial" if successful_shifts else "failed"
        coverage.append({"date": date, "status": status, "successful_shifts": successful_shifts, "bars_per_stock": min(len(series[stock]) for stock in stocks), "source_dataset": source, "mirror_fallback": fallback})
    for entry in manifest.get("missing_assets", []):
        if entry["date"] not in {row["date"] for row in coverage}:
            coverage.append({"date": entry["date"], "status": "asset_absent"})
    for entry in manifest.get("failures", []):
        coverage.append({"date": entry["date"], "status": "restore_failed"})
    frame = pd.DataFrame(rows)
    coverage_frame = pd.DataFrame(coverage).sort_values(["date", "status"])
    output_data.mkdir(parents=True, exist_ok=True)
    output_results.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_data / "constituent_diagnostic.csv", index=False)
    coverage_frame.to_csv(output_data / "coverage.csv", index=False)
    valid = frame[frame["status"] != "shift_failed"] if len(frame) else frame
    sensitivity = {}
    for shift in [-1, 0, 1]:
        part = valid[valid["shift_min"] == shift] if len(valid) else valid
        failures = frame[(frame["shift_min"] == shift) & (frame["status"] == "shift_failed")] if len(frame) else frame
        sensitivity[str(shift)] = {
            "sessions": len(part),
            "shift_failures": len(failures),
            "direction_gate_pass": int(part["direction_gate_pass_using_source_thresholds"].sum()) if len(part) else 0,
            "velocity_gate_pass": int(part["velocity_gate_pass"].sum()) if len(part) else 0,
            "breadth_gate_pass": int(part["breadth_gate_pass"].sum()) if len(part) else 0,
            "volume_shock_evaluable": int(part["volume_shock_evaluable"].sum()) if len(part) else 0,
            "volume_shock_pass": int(part["volume_shock_pass"].sum()) if len(part) else 0,
            "source_invariant_diagnostic_pass": int(part["source_invariant_diagnostic_pass"].sum()) if len(part) else 0,
        }
    summary = {
        "test_type": "bounded_pre_entry_constituent_diagnostic_not_full_causal_backtest",
        "claimed_sessions": len(claim_dates),
        "restored_sessions": len(source_loaded_dates),
        "analyzed_sessions": int(valid["date"].nunique()) if len(valid) else 0,
        "partial_dates": sorted(coverage_frame.loc[coverage_frame["status"] == "partial", "date"].tolist()),
        "uncovered_dates": sorted(coverage_frame.loc[coverage_frame["status"] == "asset_absent", "date"].tolist()),
        "load_failed_dates": sorted(coverage_frame.loc[coverage_frame["status"] == "load_failed", "date"].tolist()),
        "failed_dates": sorted(coverage_frame.loc[coverage_frame["status"] == "failed", "date"].tolist()),
        "shift_failures": int((frame["status"] == "shift_failed").sum()) if len(frame) else 0,
        "source_no_trade_cash_dates": sorted(no_trade),
        "claim_and_source_no_trade_overlap": sorted(set(claim_dates) & no_trade),
        "timestamp_sensitivity": sensitivity,
        "warning": "Pre-entry diagnostics only. Mirror and addyfu are third-party candles. The source engine has no complete causal raw-data-to-signal implementation; post_surge, Omega, ratchet exits, fills and costs remain unavailable. Source is_traded=False means cash/no-trade, not an exchange holiday.",
        "bot_status": "NOT_READY_NOT_APPROVED",
    }
    (output_results / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    if len(frame):
        print(frame[["date", "shift_min", "status", "source_no_trade_cash", "direction_gate_pass_using_source_thresholds", "velocity_gate_pass", "breadth_gate_pass", "volume_shock_evaluable", "volume_shock_pass", "source_invariant_diagnostic_pass"]].to_string(index=False))


if __name__ == "__main__":
    main()
