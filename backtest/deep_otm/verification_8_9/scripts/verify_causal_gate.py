#!/usr/bin/env python3
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
DATA = ROOT / "data/causal_gate"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    manifest = load(DATA / "derived_manifest.json")
    assert manifest["raw_market_data_committed"] is False
    for entry in manifest["files"]:
        path = ROOT / entry["file"]
        data = path.read_bytes()
        assert len(data) == entry["bytes"], path
        assert hashlib.sha256(data).hexdigest() == entry["sha256"], path
    main = load(DATA / "main_raw_replay_summary.json")
    assert main["covered_contracts"] == 37
    assert main["uncovered_claims"] == 0
    assert main["causal_peak_then_exit"] == 29
    assert main["restoration_comparison"]["matches_committed_derived_metrics"] is True
    assert main["timestamp_sensitivity_outcome_counts"]["-1"] == {"positive": 34, "negative": 0, "unevaluable": 3}
    continuous = load(DATA / "continuous_summary.json")
    assert continuous["loaded_dates"] == 43
    assert continuous["evaluated_minutes"] == 15024
    assert continuous["claimed_entries_evaluated"] == 31
    assert continuous["claimed_entries_source_invariant_pass"] == 0
    assert len(continuous["claimed_entries_unevaluable_dates"]) == 6
    assert continuous["invariant_ce_pass_minutes"] == 21
    assert continuous["invariant_pe_pass_minutes"] == 2
    backup = load(DATA / "backup_variant_summary.json")
    assert backup["covered_contracts"] == 13
    assert backup["uncovered_claims"] == 15
    assert backup["causal_peak_then_exit"] == 13
    reconciliation = load(DATA / "source_reconciliation.json")
    comparison = reconciliation["comparisons"]["main_vs_monday_2026_all_sessions_audit_28trades_backup.csv"]
    assert comparison["common_dates"] == 27
    assert comparison["strike_matches"] == 4
    assert comparison["peak_px_matches"] == 0
    assert comparison["exit_px_matches"] == 0
    assert len(reconciliation["main_and_nontraded_overlap_dates"]) == 9
    assert reconciliation["backup_post_surge_present_count"] == 21
    assert reconciliation["backup_post_surge_missing_count"] == 7
    source_manifest = load(ROOT / "data/source_audit/manifest.json")
    assert source_manifest["raw_market_data_committed"] is False
    for entry in source_manifest["files"]:
        path = ROOT / entry["file"]
        data = path.read_bytes()
        assert len(data) == entry["bytes"], path
        assert hashlib.sha256(data).hexdigest() == entry["sha256"], path
    union = load(ROOT / "data/addyfu_minute_union_manifest.json")
    assert union["raw_market_data_committed"] is False
    assert len(union["files"]) == 36
    assert union["total_bytes"] == 346544909
    assert len(union["missing_assets"]) == 7
    raw_artifacts = [path for path in ROOT.rglob("*") if path.is_file() and (path.suffix in {".parquet", ".tar", ".zip", ".gz"} or path.name.endswith(".json.gz"))]
    assert not raw_artifacts, raw_artifacts
    staged = load(REPO / "harness/data/deep_otm_causal_gate.json")
    assert staged["status"] == "unverified_rejected_as_proof"
    assert staged["bot_status"] == "NOT_READY_NOT_APPROVED"
    print("VERIFIED: causal-gate derived hashes, 37-contract replay, 43-date continuous scan, 13/28 backup coverage and raw-data policy")
    print("STATUS: #9 100% WR remains unverified/rejected as proof; bot NOT_READY_NOT_APPROVED")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, KeyError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"VERIFICATION FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
