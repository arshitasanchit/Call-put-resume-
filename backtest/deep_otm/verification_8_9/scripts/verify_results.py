#!/usr/bin/env python3
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
SOURCE = REPO / "backtest/deep_otm/source"


def rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def boolean(value):
    return str(value).lower() == "true"


def verify_hashes():
    manifest = json.loads((ROOT / "source_manifest.json").read_text())
    for entry in manifest["files"]:
        path = ROOT / entry["path"]
        data = path.read_bytes()
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise AssertionError(f"hash/byte mismatch: {path}")
    return len(manifest["files"])


def verify_bhairava():
    summary = json.loads((RESULTS / "bhairava_summary.json").read_text())
    comparison = rows(DATA / "bhairava_comparison.csv")
    covered = [row for row in comparison if row["status"] == "ok"]
    if len(covered) != 24 or len(comparison) != 37:
        raise AssertionError("Bhairava coverage count mismatch")
    if {int(float(row["bars"])) for row in covered} != {375}:
        raise AssertionError("Bhairava bar coverage mismatch")
    contract_manifest = json.loads((DATA / "bhairava_contract_manifest.json").read_text())
    if contract_manifest["total_contracts"] != 24 or contract_manifest["total_bars"] != 9000:
        raise AssertionError("Bhairava compact restore manifest mismatch")
    if len(contract_manifest["contracts"]) != 24 or any(int(row["rows"]) != 375 for row in contract_manifest["contracts"]):
        raise AssertionError("Bhairava contract manifest rows mismatch")
    checks = {
        "entry_bar_found": sum(boolean(row["entry_bar_found"]) for row in covered),
        "entry_close_exact": sum(boolean(row["entry_close_exact"]) for row in covered),
        "entry_in_range": sum(boolean(row["entry_in_range"]) for row in covered),
        "entry_near_range": sum(boolean(row["entry_near_range"]) for row in covered),
        "peak_bar_after_entry": sum(boolean(row["peak_bar_after_entry"]) for row in covered),
        "exit_bar_after_entry": sum(boolean(row["exit_bar_after_entry"]) for row in covered),
        "causal_peak_then_exit": sum(boolean(row["causal_peak_then_exit"]) for row in covered),
    }
    for key, value in checks.items():
        if summary[key] != value:
            raise AssertionError(f"Bhairava {key}: {summary[key]} != {value}")
    replay = [float(row["replay_15m_points"]) for row in covered]
    if summary["fixed_15m_replay_diagnostic"]["wins"] != sum(value > 0 for value in replay):
        raise AssertionError("Bhairava replay win count mismatch")
    if round(sum(value * 75 for value in replay), 2) != summary["fixed_15m_replay_diagnostic"]["net_1lot_before_costs"]:
        raise AssertionError("Bhairava replay net mismatch")
    sensitivity = rows(DATA / "bhairava_timestamp_sensitivity.csv")
    for shift in (-1, 0, 1):
        part = [row for row in sensitivity if int(row["shift_min"]) == shift]
        entry = summary["timestamp_sensitivity"][str(shift)]
        if len(part) != 24 or sum(boolean(row["entry_close_exact"]) for row in part) != entry["entry_close_exact"]:
            raise AssertionError(f"timestamp sensitivity entry mismatch: {shift}")
        if sum(boolean(row["causal_sequence"]) for row in part) != entry["causal_sequence"]:
            raise AssertionError(f"timestamp sensitivity causal mismatch: {shift}")
        replay_points = [float(row["replay_points"]) if row["replay_points"] else float("nan") for row in part]
        if sum(value > 0 for value in replay_points) != entry["fixed_15m_replay_wins_before_costs"]:
            raise AssertionError(f"timestamp sensitivity replay mismatch: {shift}")
    audit = rows(SOURCE / "bhairava_all_sessions_audit.csv")
    mismatch = sum(abs(float(row["pts_captured"]) - (float(row["exit_px"]) - float(row["start_px"]))) > 0.02 for row in audit)
    below_45 = sum(float(row["max_gain_pct"]) < 45 for row in audit)
    engine = summary["engine_arithmetic_from_selected_ledger"]
    if engine["pts_captured_vs_exit_entry_mismatch_count"] != mismatch or engine["max_gain_below_45pct"] != below_45:
        raise AssertionError("Bhairava ledger arithmetic counts mismatch")
    actual_exit = round(sum((float(row["exit_px"]) - float(row["start_px"])) * 75 - 65 for row in audit), 2)
    if engine["actual_exit_based_pnl_1lot"] != actual_exit:
        raise AssertionError("Bhairava actual-exit diagnostic mismatch")
    return summary


def verify_p123():
    audit = json.loads((RESULTS / "p123_audit.json").read_text())
    raw = rows(SOURCE / "p123_input_positions.csv")
    summary = rows(SOURCE / "p123_backtest_summary.csv")
    zero = [row for row in raw if float(row["quantity"]) <= 0]
    if len(raw) != 492 or len(zero) != 13 or len(summary) != 479:
        raise AssertionError("p123 input reconciliation mismatch")
    if audit["raw_input_rows"] != len(raw) or audit["zero_quantity_rows_excluded_by_source_parser"] != len(zero) or audit["analyzed_positions"] != len(summary):
        raise AssertionError("p123 audit counts mismatch")
    executed = [row for row in summary if row["skipped"] == "False"]
    skipped = [row for row in summary if row["skipped"] == "True"]
    if len(executed) != 155 or len(skipped) != 324:
        raise AssertionError("p123 executed/skipped mismatch")
    if round(100 * len(skipped) / len(summary), 4) != audit["skip_rate_pct"]:
        raise AssertionError("p123 skip rate mismatch")
    summary_keys = {(row["symbol"], row["entry_date"]) for row in summary}
    if {(row["symbol"], row["entry_date"]) for row in zero} != {(row["symbol"], row["entry_date"]) for row in raw} - summary_keys:
        raise AssertionError("p123 omitted rows are not exactly zero quantity")
    return audit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", action="store_true")
    args = parser.parse_args()
    hashed_files = verify_hashes()
    bhairava = verify_bhairava()
    p123 = verify_p123()
    if args.stage:
        payload = {
            "research": "Deep OTM Leveraged Option Buying — candidates #8/#9 verification",
            "research_date": "2026-12-24",
            "bot_status": "NOT_READY_NOT_APPROVED",
            "multi_instrument_gate": "NOT_MET",
            "candidates": {
                "p123_options_backtesting": p123,
                "bhairava-1dte-monday-555": bhairava,
            },
            "source_manifest": "backtest/deep_otm/verification_8_9/source_manifest.json",
            "hashed_data_files": hashed_files,
        }
        destination = REPO / "harness/data/deep_otm_verification_8_9.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"VERIFIED: {hashed_files} bundled data files match SHA256 manifests")
    print("VERIFIED: #9 24 exact contracts, 375 bars each, comparison and timestamp diagnostics")
    print("VERIFIED: #8 492 raw rows = 479 analyzed + 13 zero-quantity exclusions; 155 executed + 324 skipped")
    print("STATUS: #8 not independently verified; #9 100% WR claim unverified and rejected as proof; bot NOT_READY_NOT_APPROVED")


if __name__ == "__main__":
    main()
