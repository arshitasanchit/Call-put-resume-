#!/usr/bin/env python3
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def rows(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def verify_hash(path, entry):
    data = path.read_bytes()
    assert len(data) == entry["bytes"], path
    assert hashlib.sha256(data).hexdigest() == entry["sha256"], path


def main():
    download = load_json("data/ved_download_manifest.json")
    assert download["raw_market_data_committed"] is False
    derived = load_json("data/ved_derived_manifest.json")
    assert derived["raw_market_data_committed"] is False
    for entry in derived["files"]:
        verify_hash(ROOT / entry["file"], entry)
    if os.environ.get("VED_TAR"):
        verify_hash(Path(os.environ["VED_TAR"]), download["tar"])
    if os.environ.get("ADDYFU_PARQUET_DIR"):
        raw_dir = Path(os.environ["ADDYFU_PARQUET_DIR"])
        for entry in load_json("data/addyfu_download_manifest.json")["files"]:
            verify_hash(raw_dir / entry["file"], entry)
    if os.environ.get("ADDYFU_OFFICIAL_DIR"):
        official_dir = Path(os.environ["ADDYFU_OFFICIAL_DIR"])
        for entry in load_json("data/addyfu_official_manifest.json")["files"]:
            verify_hash(official_dir / entry["file"], entry)
    if os.environ.get("ADDYFU_MINUTE_PARQUET_DIR"):
        minute_dir = Path(os.environ["ADDYFU_MINUTE_PARQUET_DIR"])
        for entry in load_json("data/addyfu_minute_download_manifest.json")["files"]:
            verify_hash(minute_dir / entry["file"], entry)
    summary = load_json("results/bhairava_ved_combined_summary.json")
    assert summary["covered_contracts"] == 37
    assert summary["uncovered_claims"] == 0
    assert summary["covered_date_min"] == "2026-01-05"
    assert summary["covered_date_max"] == "2026-11-16"
    assert summary["entry_bar_found"] == 37
    assert summary["entry_close_exact"] == 14
    assert summary["entry_in_range"] == 36
    assert summary["entry_near_range"] == 37
    assert summary["peak_bar_after_entry"] == 36
    assert summary["exit_bar_after_entry"] == 37
    assert summary["causal_peak_then_exit"] == 29
    assert summary["timestamp_sensitivity"]["-1"]["causal_sequence"] == 30
    assert summary["timestamp_sensitivity"]["0"]["causal_sequence"] == 29
    assert summary["timestamp_sensitivity"]["1"]["causal_sequence"] == 28
    assert summary["fixed_15m_replay_diagnostic"]["wins"] == 37
    assert summary["fixed_15m_replay_diagnostic"]["losses"] == 0
    assert summary["fixed_15m_replay_diagnostic"]["net_1lot_before_costs"] == 108542.25
    assert summary["official_lot_65_fixed_15m_replay_diagnostic"]["net_1lot_before_costs"] == 94069.95
    official = summary["official_verification"]
    assert official["official_files"] == 8
    assert official["target_contracts_verified"] == 8
    assert official["high_low_matches"] == 8
    assert official["official_lot_65_matches"] == 8
    assert official["official_lot_size_values"] == [65]
    assert official["source_engine_lot_75_confirmed"] is False
    assert official["intraday_missing_dates"] == []
    constituent = summary["constituent_diagnostic"]
    assert constituent["sessions"] == 1
    assert constituent["timestamp_sensitivity"]["-1"]["direction_gate_pass"] == 0
    assert constituent["timestamp_sensitivity"]["0"]["direction_gate_pass"] == 0
    assert constituent["timestamp_sensitivity"]["1"]["direction_gate_pass"] == 1
    comparison = rows("data/ved/bhairava_comparison.csv")
    assert len(comparison) == 37
    assert len({row["date"] for row in comparison}) == 37
    nov16 = [row for row in comparison if row["date"] == "2026-11-16"]
    assert len(nov16) == 1
    row = nov16[0]
    assert float(row["bars"]) == 385
    assert row["entry_in_range"] == "True"
    assert row["causal_peak_then_exit"] == "True"
    assert float(row["replay_15m_points"]) == 23.75
    assert summary["bot_status"] == "NOT_READY_NOT_APPROVED"
    print("VERIFIED: VED tar/member hashes, derived hashes, 37/37 coverage, official high/low/lot checks and diagnostics")
    print("STATUS: #9 remains unverified/rejected as proof; causal signals/fills/costs/all-session constituents incomplete; bot NOT_READY_NOT_APPROVED")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, KeyError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"VERIFICATION FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
