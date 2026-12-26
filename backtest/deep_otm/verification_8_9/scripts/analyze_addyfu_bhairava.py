import hashlib
import importlib.util
import json
import os
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
AUDIT_PATH = REPO / "backtest/deep_otm/source/bhairava_all_sessions_audit.csv"
FALLBACK_SYMBOLS = {"2026-11-16": "NIFTY26N1725200PE"}


def load_module():
    spec = importlib.util.spec_from_file_location("bhairava_analyzer", ROOT / "scripts/analyze_bhairava.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_file(path, entry):
    if not path.is_file():
        raise FileNotFoundError(path)
    data = path.read_bytes()
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise RuntimeError(f"Hash/byte mismatch: {path}")


def select_contracts(raw_dir, audit):
    selected = []
    selection = []
    for _, row in audit.iterrows():
        date = row["date"]
        path = raw_dir / f"options_{date}.parquet"
        if not path.exists():
            selection.append({"date": date, "status": "no_public_parquet"})
            continue
        frame = pd.read_parquet(path)
        frame["ts"] = pd.to_datetime(frame["ts"])
        entry_ts = pd.Timestamp(f"{date} {row['start_time']}:00+05:30")
        candidates = frame[(frame["strike"] == row["strike"]) & (frame["opt_type"] == row["opt_type"])]
        matches = []
        for (symbol, expiry), group in candidates.groupby(["tradingsymbol", "expiry"]):
            group = group.sort_values("ts")
            entry = group[group["ts"] == entry_ts]
            if len(entry) == 1 and abs(entry["close"].iloc[0] - row["start_px"]) < 1e-9:
                matches.append((symbol, expiry, group))
        if len(matches) != 1:
            selection.append({"date": date, "status": "ambiguous_or_missing_exact_contract", "candidates": len(matches)})
            continue
        symbol, expiry, group = matches[0]
        selected.append((row, symbol, expiry, group))
        selection.append({"date": date, "status": "unique_entry_close_match", "symbol": symbol, "expiry": expiry, "bars": len(group)})
    return selected, selection


def write_contracts(selected, directory):
    for row, symbol, expiry, group in selected:
        frame = group.copy()
        frame["timestamp"] = frame["ts"].astype(str)
        frame["expiry"] = expiry
        frame.to_csv(directory / f"{row['date']}_{expiry}_{int(row['strike'])}_{row['opt_type']}.csv", index=False)


def combine_results(module, selection):
    new_comparison = pd.read_csv(ROOT / "data/addyfu/bhairava_comparison.csv")
    old_comparison = pd.read_csv(ROOT / "data/extended/bhairava_comparison.csv")
    old_ok = old_comparison[old_comparison["status"] == "ok"]
    new_ok = new_comparison[new_comparison["status"] == "ok"]
    combined = pd.concat([old_ok, new_ok], ignore_index=True)
    if combined["date"].duplicated().any():
        raise RuntimeError("Duplicate covered dates")
    combined.to_csv(ROOT / "data/addyfu/bhairava_combined_comparison.csv", index=False)
    old_sequences = pd.read_csv(ROOT / "data/extended/bhairava_causal_range_sequence.csv")
    new_sequences = pd.read_csv(ROOT / "data/addyfu/bhairava_causal_range_sequence.csv")
    pd.concat([old_sequences, new_sequences], ignore_index=True).to_csv(ROOT / "data/addyfu/bhairava_combined_causal_range_sequence.csv", index=False)
    old_sensitivity = pd.read_csv(ROOT / "data/extended/bhairava_timestamp_sensitivity.csv")
    new_sensitivity = pd.read_csv(ROOT / "data/addyfu/bhairava_timestamp_sensitivity.csv")
    sensitivity = pd.concat([old_sensitivity, new_sensitivity], ignore_index=True)
    sensitivity.to_csv(ROOT / "data/addyfu/bhairava_combined_timestamp_sensitivity.csv", index=False)
    audit = pd.read_csv(AUDIT_PATH)
    covered_dates = set(combined["date"])
    uncovered_dates = sorted(set(audit["date"]) - covered_dates)
    sensitivity_summary = {}
    for shift in (-1, 0, 1):
        part = sensitivity[sensitivity["shift_min"] == shift]
        sensitivity_summary[str(shift)] = {
            "covered_contracts": len(part),
            "entry_close_exact": int(part["entry_close_exact"].sum()),
            "entry_in_range": int(part["entry_in_range"].sum()),
            "causal_sequence": int(part["causal_sequence"].sum()),
            "fixed_15m_replay_wins_before_costs": int((part["replay_points"] > 0).sum()),
            "fixed_15m_replay_net_1lot_before_costs": round(float((part["replay_points"] * 75).sum()), 2),
        }
    summary = {
        "test_type": "bounded_third_party_1m_candle_range_diagnostic_not_full_causal_backtest",
        "status": "unverified_rejected_as_proof",
        "source_dataset": "addyfu/zerodha-data public options releases + official NSE F&O UDiFF bhavcopy",
        "selection_method": "unique entry-bar close match to ledger start_px; diagnostic only, not independent signal selection",
        "covered_contracts": len(combined),
        "covered_bars_per_contract": sorted(int(value) for value in combined["bars"].unique()),
        "uncovered_claims": len(uncovered_dates),
        "covered_date_min": combined["date"].min(),
        "covered_date_max": combined["date"].max(),
        "uncovered_dates": uncovered_dates,
        "entry_bar_found": int(combined["entry_bar_found"].sum()),
        "entry_close_exact": int(combined["entry_close_exact"].sum()),
        "entry_in_range": int(combined["entry_in_range"].sum()),
        "entry_near_range": int(combined["entry_near_range"].sum()),
        "peak_bar_after_entry": int(combined["peak_bar_after_entry"].sum()),
        "exit_bar_after_entry": int(combined["exit_bar_after_entry"].sum()),
        "causal_peak_then_exit": int(combined["causal_peak_then_exit"].sum()),
        "timestamp_sensitivity": sensitivity_summary,
        "fixed_15m_replay_diagnostic": {
            "formula": "enter at stated entry bar close; exit at stated entry +15 minute bar close; 75 quantity; before costs",
            "wins": int((combined["replay_15m_points"] > 0).sum()),
            "losses": int((combined["replay_15m_points"] < 0).sum()),
            "net_1lot_before_costs": round(float(combined["replay_15m_pnl_1lot_before_costs"].sum()), 2),
            "warning": "Predetermined ledger entry times and a different exit rule; does not validate signals, ratchet exits, fills, all sessions, or the 37/37 claim.",
        },
        "official_lot_65_fixed_15m_replay_diagnostic": {
            "formula": "enter at stated entry bar close; exit at stated entry +15 minute bar close; official NSE lot 65; before costs",
            "wins": int((combined["replay_15m_points"] > 0).sum()),
            "losses": int((combined["replay_15m_points"] < 0).sum()),
            "net_1lot_before_costs": round(float((combined["replay_15m_points"] * 65).sum()), 2),
            "warning": "Official-lot sensitivity only; predetermined ledger entries and a different exit rule, not validation.",
        },
        "new_source_coverage": [item for item in selection if item["status"] == "unique_entry_close_match"],
        "bot_status": "NOT_READY_NOT_APPROVED",
    }
    (ROOT / "results/bhairava_addyfu_combined_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary, combined


def official_verification(raw_dir, official_dir, combined, selection):
    if not official_dir:
        return {"status": "not_run_official_directory_not_supplied"}
    symbols = {item["date"]: item["symbol"] for item in selection if "symbol" in item}
    symbols.update(FALLBACK_SYMBOLS)
    audit = pd.read_csv(AUDIT_PATH)
    target_dates = set(FALLBACK_SYMBOLS) | {item["date"] for item in selection if "symbol" in item}
    rows = []
    for _, audit_row in audit.iterrows():
        date = audit_row["date"]
        if date not in target_dates:
            continue
        symbol = symbols.get(date)
        if not symbol:
            rows.append({"date": date, "status": "no_verified_symbol"})
            continue
        compact = date.replace("-", "")
        path = official_dir / f"BhavCopy_NSE_FO_0_0_0_{compact}_F_0000.csv.zip"
        with zipfile.ZipFile(path) as archive:
            with archive.open(archive.namelist()[0]) as handle:
                official = pd.read_csv(handle)
        matches = official[official["FinInstrmNm"] == symbol]
        if len(matches) != 1:
            rows.append({"date": date, "symbol": symbol, "status": "official_contract_not_unique"})
            continue
        official_row = matches.iloc[0]
        raw_path = raw_dir / f"options_{date}.parquet"
        result = {
            "date": date,
            "symbol": symbol,
            "expiry": official_row["XpryDt"],
            "official_high": float(official_row["HghPric"]),
            "official_low": float(official_row["LwPric"]),
            "official_lot": int(official_row["NewBrdLotQty"]),
            "official_close": float(official_row["ClsPric"]),
            "official_last": float(official_row["LastPric"]),
        }
        if raw_path.exists():
            raw = pd.read_parquet(raw_path)
            raw = raw[raw["tradingsymbol"] == symbol]
            result.update({
                "raw_bars": len(raw),
                "raw_high": float(raw["high"].max()),
                "raw_low": float(raw["low"].min()),
                "high_low_match": bool(raw["high"].max() == official_row["HghPric"] and raw["low"].min() == official_row["LwPric"]),
                "intraday_status": "official_high_low_verified",
            })
        else:
            result.update({"raw_bars": 0, "high_low_match": None, "intraday_status": "official_eod_only_intraday_missing"})
        rows.append(result)
    output = {
        "status": "official_eod_and_bounded_intraday_crosscheck_complete_not_fill_proof",
        "official_files": len(rows),
        "target_contracts_verified": sum(row.get("official_lot") is not None for row in rows),
        "high_low_matches": sum(row.get("high_low_match") is True for row in rows),
        "official_lot_65_matches": sum(row.get("official_lot") == 65 for row in rows),
        "official_lot_size_values": sorted({row["official_lot"] for row in rows if "official_lot" in row}),
        "source_engine_lot_75_confirmed": False,
        "intraday_missing_dates": [row["date"] for row in rows if row.get("intraday_status") == "official_eod_only_intraday_missing"],
        "rows": rows,
        "warning": "Official EOD high/low and lot verification does not prove intraday fills, causal signals, exits or costs.",
    }
    (ROOT / "data/addyfu_official_verification.json").write_text(json.dumps(output, indent=2) + "\n")
    return output


def main():
    raw_dir = Path(os.environ.get("ADDYFU_PARQUET_DIR", ""))
    official_dir = Path(os.environ["ADDYFU_OFFICIAL_DIR"]) if os.environ.get("ADDYFU_OFFICIAL_DIR") else None
    if not raw_dir.is_dir():
        raise SystemExit("Set ADDYFU_PARQUET_DIR to hash-verified addyfu parquet files; failing closed")
    manifest = json.loads((ROOT / "data/addyfu_download_manifest.json").read_text())
    for entry in manifest["files"]:
        verify_file(raw_dir / entry["file"], entry)
    if official_dir:
        official_manifest = json.loads((ROOT / "data/addyfu_official_manifest.json").read_text())
        for entry in official_manifest["files"]:
            verify_file(official_dir / entry["file"], entry)
    audit = pd.read_csv(AUDIT_PATH)
    audit["date"] = pd.to_datetime(audit["date"]).dt.strftime("%Y-%m-%d")
    audit["start_time"] = audit["start_time"].astype(str).str[:5]
    selected, selection = select_contracts(raw_dir, audit)
    module = load_module()
    with tempfile.TemporaryDirectory(prefix="addyfu_contracts_") as temporary:
        contracts = Path(temporary)
        write_contracts(selected, contracts)
        module.CONTRACTS = contracts
        module.DATA = ROOT / "data/addyfu"
        module.RESULTS = ROOT / "results/addyfu"
        module.DATA.mkdir(parents=True, exist_ok=True)
        module.RESULTS.mkdir(parents=True, exist_ok=True)
        module.analyze()
    summary, combined = combine_results(module, selection)
    summary["official_verification"] = official_verification(raw_dir, official_dir, combined, selection)
    (ROOT / "results/bhairava_addyfu_combined_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
