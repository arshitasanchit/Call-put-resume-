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


def rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def boolean(value):
    return str(value).lower() == "true"


def verify_hashes():
    manifest = json.loads((ROOT / "extended_source_manifest.json").read_text())
    for entry in manifest["files"]:
        path = ROOT / entry["path"]
        data = path.read_bytes()
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise AssertionError(f"hash/byte mismatch: {path}")
    return len(manifest["files"])


def verify_bhairava_extended():
    summary = json.loads((RESULTS / "bhairava_extended_summary.json").read_text())
    comparison = rows(DATA / "extended/bhairava_comparison.csv")
    covered = [row for row in comparison if row["status"] == "ok"]
    if len(comparison) != 37 or len(covered) != 29 or len(comparison) - len(covered) != 8:
        raise AssertionError("Extended Bhairava coverage count mismatch")
    if {int(float(row["bars"])) for row in covered} != {375, 385}:
        raise AssertionError("Extended Bhairava bar coverage mismatch")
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
            raise AssertionError(f"Extended Bhairava {key}: {summary[key]} != {value}")
    replay = [float(row["replay_15m_points"]) for row in covered]
    if summary["fixed_15m_replay_diagnostic"]["wins"] != sum(value > 0 for value in replay):
        raise AssertionError("Extended Bhairava replay win count mismatch")
    if round(sum(value * 75 for value in replay), 2) != summary["fixed_15m_replay_diagnostic"]["net_1lot_before_costs"]:
        raise AssertionError("Extended Bhairava replay net mismatch")
    sensitivity = rows(DATA / "extended/bhairava_timestamp_sensitivity.csv")
    for shift in (-1, 0, 1):
        part = [row for row in sensitivity if int(row["shift_min"]) == shift]
        entry = summary["timestamp_sensitivity"][str(shift)]
        if len(part) != 29 or sum(boolean(row["entry_close_exact"]) for row in part) != entry["entry_close_exact"]:
            raise AssertionError(f"Extended timestamp entry mismatch: {shift}")
        if sum(boolean(row["causal_sequence"]) for row in part) != entry["causal_sequence"]:
            raise AssertionError(f"Extended timestamp causal mismatch: {shift}")
        points = [float(row["replay_points"]) if row["replay_points"] else float("nan") for row in part]
        if sum(value > 0 for value in points) != entry["fixed_15m_replay_wins_before_costs"]:
            raise AssertionError(f"Extended timestamp replay mismatch: {shift}")
    manifest = json.loads((DATA / "bhairava_extended_contract_manifest.json").read_text())
    if manifest["total_contracts"] != 5 or manifest["total_bars"] != 1915 or len(manifest["contracts"]) != 5:
        raise AssertionError("Extended compact restore manifest mismatch")
    if any(int(row["rows"]) not in {375, 385} for row in manifest["contracts"]):
        raise AssertionError("Extended compact contract row mismatch")
    return summary


def verify_constituents():
    summary = json.loads((RESULTS / "constituent_signal_summary.json").read_text())
    diagnostics = rows(DATA / "constituent_signal_diagnostics.csv")
    sensitivity = rows(DATA / "constituent_timestamp_sensitivity.csv")
    if len(diagnostics) != 4 or len(sensitivity) != 12:
        raise AssertionError("Constituent diagnostic row count mismatch")
    passed = sum(boolean(row["direction_gate_pass_using_source_thresholds"]) for row in diagnostics)
    if summary["direction_gate_pass"] != passed or summary["direction_gate_fail"] != 4 - passed:
        raise AssertionError("Constituent direction summary mismatch")
    for shift in (-1, 0, 1):
        part = [row for row in sensitivity if int(row["shift_min"]) == shift]
        expected = summary["timestamp_sensitivity"][str(shift)]
        if len(part) != expected["sessions"] or sum(boolean(row["direction_gate_pass"]) for row in part) != expected["direction_gate_pass"]:
            raise AssertionError(f"Constituent timestamp summary mismatch: {shift}")
    if any(row["post_surge"] or row["omega"] for row in diagnostics):
        raise AssertionError("Causal post_surge/Omega must remain unavailable")
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", action="store_true")
    args = parser.parse_args()
    hashed = verify_hashes()
    bhairava = verify_bhairava_extended()
    constituents = verify_constituents()
    if args.stage:
        payload = {
            "research": "Deep OTM candidates #8/#9 — extended bounded diagnostics",
            "research_date": "2026-12-24",
            "bot_status": "NOT_READY_NOT_APPROVED",
            "multi_instrument_gate": "NOT_MET",
            "candidates": {
                "bhairava_extended": bhairava,
                "bhairava_constituent_pre_entry": constituents,
            },
            "source_manifest": "backtest/deep_otm/verification_8_9/extended_source_manifest.json",
            "hashed_data_files": hashed,
            "raw_market_data_committed": False,
        }
        destination = REPO / "harness/data/deep_otm_verification_8_9_extended.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"VERIFIED: {hashed} extended bundled files match SHA256 manifests")
    print("VERIFIED: #9 extended 29 exact contracts / 8 uncovered; constituent 4-session pre-entry diagnostics")
    print("STATUS: #8 remains unverified; #9 100% WR claim remains unverified/rejected as proof; bot NOT_READY_NOT_APPROVED")


if __name__ == "__main__":
    main()
