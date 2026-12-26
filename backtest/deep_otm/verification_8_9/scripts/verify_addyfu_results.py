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
    manifest = load_json("data/addyfu_derived_manifest.json")
    assert manifest["raw_market_data_committed"] is False
    for entry in manifest["files"]:
        verify_hash(ROOT / entry["file"], entry)
    if os.environ.get("ADDYFU_PARQUET_DIR"):
        raw_dir = Path(os.environ["ADDYFU_PARQUET_DIR"])
        for entry in load_json("data/addyfu_download_manifest.json")["files"]:
            verify_hash(raw_dir / entry["file"], entry)
    if os.environ.get("ADDYFU_OFFICIAL_DIR"):
        official_dir = Path(os.environ["ADDYFU_OFFICIAL_DIR"])
        for entry in load_json("data/addyfu_official_manifest.json")["files"]:
            verify_hash(official_dir / entry["file"], entry)
    summary = load_json("results/bhairava_addyfu_combined_summary.json")
    assert summary["covered_contracts"] == 36
    assert summary["uncovered_claims"] == 1
    assert summary["uncovered_dates"] == ["2026-11-16"]
    assert summary["entry_bar_found"] == 36
    assert summary["entry_close_exact"] == 14
    assert summary["entry_in_range"] == 35
    assert summary["entry_near_range"] == 36
    assert summary["peak_bar_after_entry"] == 35
    assert summary["exit_bar_after_entry"] == 36
    assert summary["causal_peak_then_exit"] == 28
    assert summary["fixed_15m_replay_diagnostic"]["wins"] == 36
    assert summary["fixed_15m_replay_diagnostic"]["net_1lot_before_costs"] == 106761.0
    assert summary["official_lot_65_fixed_15m_replay_diagnostic"]["net_1lot_before_costs"] == 92526.2
    official = summary["official_verification"]
    assert official["official_files"] == 8
    assert official["target_contracts_verified"] == 8
    assert official["high_low_matches"] == 7
    assert official["official_lot_65_matches"] == 8
    assert official["official_lot_size_values"] == [65]
    assert official["source_engine_lot_75_confirmed"] is False
    assert official["intraday_missing_dates"] == ["2026-11-16"]
    new_rows = [row for row in rows("data/addyfu/bhairava_comparison.csv") if row["status"] == "ok"]
    assert len(new_rows) == 7
    assert all(row["entry_close_exact"] == "True" for row in new_rows)
    assert all(float(row["bars"]) == 385 for row in new_rows)
    assert sum(row["causal_peak_then_exit"] == "True" for row in new_rows) == 6
    assert all(float(row["replay_15m_points"]) > 0 for row in new_rows)
    assert round(sum(float(row["replay_15m_pnl_1lot_before_costs"]) for row in new_rows), 2) == 24195.0
    assert round(sum(float(row["replay_15m_points"]) * 65 for row in new_rows), 2) == 20969.0
    combined = rows("data/addyfu/bhairava_combined_comparison.csv")
    assert len(combined) == 36
    assert len({row["date"] for row in combined}) == 36
    official_rows = load_json("data/addyfu_official_verification.json")["rows"]
    assert len(official_rows) == 8
    assert sum(row.get("high_low_match") is True for row in official_rows) == 7
    assert sum(row.get("official_lot") == 65 for row in official_rows) == 8
    assert summary["bot_status"] == "NOT_READY_NOT_APPROVED"
    print("VERIFIED: addyfu raw/derived hashes, 36/37 coverage, official high/low/lot checks and diagnostics")
    print("STATUS: #9 100% WR claim remains unverified/rejected as proof; 2026-11-16 intraday missing; bot NOT_READY_NOT_APPROVED")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, KeyError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"VERIFICATION FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
