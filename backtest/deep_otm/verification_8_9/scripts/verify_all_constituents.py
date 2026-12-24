#!/usr/bin/env python3
import csv
import hashlib
import json
import os
import sys
from collections import Counter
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
    derived = load_json("data/all_constituents_derived_manifest.json")
    assert derived["raw_market_data_committed"] is False
    for entry in derived["files"]:
        verify_hash(ROOT / entry["file"], entry)
    addyfu_manifest = load_json("data/addyfu_minute_all_manifest.json")
    mirror_manifest = load_json("data/mvignesh_top10_manifest.json")
    assert addyfu_manifest["raw_market_data_committed"] is False
    assert mirror_manifest["raw_market_data_committed"] is False
    if os.environ.get("ADDYFU_MINUTE_PARQUET_DIR"):
        directory = Path(os.environ["ADDYFU_MINUTE_PARQUET_DIR"])
        for entry in addyfu_manifest["files"]:
            verify_hash(directory / entry["file"], entry)
    if os.environ.get("MVIGNESH_PARQUET_DIR"):
        directory = Path(os.environ["MVIGNESH_PARQUET_DIR"])
        for entry in mirror_manifest["files"]:
            if entry.get("status") == "verified":
                verify_hash(directory / entry["file"], entry)
    summary = load_json("results/all_constituents/summary.json")
    assert summary["claimed_sessions"] == 37
    assert summary["restored_sessions"] == 37
    assert summary["analyzed_sessions"] == 32
    assert summary["uncovered_dates"] == []
    assert summary["load_failed_dates"] == []
    assert summary["partial_dates"] == ["2026-09-28"]
    assert summary["failed_dates"] == ["2026-02-23", "2026-04-20", "2026-06-29", "2026-10-12", "2026-10-19"]
    assert summary["shift_failures"] == 17
    expected = {
        "-1": {"sessions": 31, "shift_failures": 6, "direction_gate_pass": 15, "velocity_gate_pass": 0, "breadth_gate_pass": 19, "volume_shock_evaluable": 30, "volume_shock_pass": 4, "source_invariant_diagnostic_pass": 0},
        "0": {"sessions": 31, "shift_failures": 6, "direction_gate_pass": 10, "velocity_gate_pass": 1, "breadth_gate_pass": 13, "volume_shock_evaluable": 30, "volume_shock_pass": 2, "source_invariant_diagnostic_pass": 0},
        "1": {"sessions": 32, "shift_failures": 5, "direction_gate_pass": 13, "velocity_gate_pass": 1, "breadth_gate_pass": 18, "volume_shock_evaluable": 31, "volume_shock_pass": 3, "source_invariant_diagnostic_pass": 0},
    }
    assert summary["timestamp_sensitivity"] == expected
    assert summary["claim_and_source_no_trade_overlap"] == ["2026-03-09", "2026-04-06", "2026-05-11", "2026-05-18", "2026-05-25", "2026-06-01", "2026-06-08", "2026-06-15", "2026-07-27"]
    coverage = rows("data/all_constituents/coverage.csv")
    assert Counter(row["status"] for row in coverage) == Counter({"ok": 31, "failed": 5, "partial": 1})
    assert len({row["date"] for row in coverage}) == 37
    assert summary["bot_status"] == "NOT_READY_NOT_APPROVED"
    print("VERIFIED: all-constituent raw/derived hashes, 37 restored sessions, 32 analyzed sessions, shift failures and diagnostics")
    print("STATUS: #9 remains unverified/rejected as proof; early warmup gaps and causal signal/exit/fill/cost implementation remain open; bot NOT_READY_NOT_APPROVED")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, KeyError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"VERIFICATION FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
