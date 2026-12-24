#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main():
    payload = load("data/free_source_search.json")
    summary = load("results/free_source_search_summary.json")
    expected_dates = {
        "2026-10-05", "2026-10-12", "2026-10-19", "2026-10-26",
        "2026-11-02", "2026-11-09", "2026-11-16",
    }
    source = next(s for s in payload["sources"] if s["id"] == "vaibhav_raw_ticks")
    assert set(source["coverage_dates_found"]) == expected_dates
    assert source["coverage_date_not_accessible"] == ["2026-09-28 (HTTP 403)"]
    assert source["raw_files_committed"] is False
    assert set(source["dataset_urls"]) == expected_dates
    for date, url in source["dataset_urls"].items():
        assert url == f"https://www.kaggle.com/datasets/vaibhav9401/nifty-raw-ticks-2026-{date}"
    assert payload["raw_market_data_committed"] is False
    assert payload["coverage_conclusion"]["full_exact_contract_replay_completed"] is False
    assert payload["coverage_conclusion"]["causal_signal_exit_fill_cost_validation"] == "NOT_PASS"
    assert payload["coverage_conclusion"]["bot_status"] == "NOT_READY_NOT_APPROVED"
    assert summary["bot_status"] == "NOT_READY_NOT_APPROVED"
    assert summary["multi_instrument_gate"] == "NOT_MET"
    assert set(summary["raw_tick_dataset_dates_found"]) == expected_dates
    assert summary["raw_tick_dataset_not_accessible"] == ["2026-09-28"]
    sizes = source["file_sizes_bytes"]
    assert set(sizes) == expected_dates
    for date, entry in sizes.items():
        assert entry["jsonl"] > 2_000_000_000, date
        if entry["metadata_parquet"] is not None:
            assert entry["metadata_parquet"] > 0, date
    metadata = payload["target_metadata"]
    assert len(metadata) == 6
    assert len({m["instrument_token"] for m in metadata}) == 6
    assert len({m["tradingsymbol"] for m in metadata}) == 6
    for item in metadata:
        assert item["date"] in expected_dates
        assert re.fullmatch(r"[0-9a-f]{64}", item["metadata_parquet_sha256"])
        assert item["lot_size_dataset_metadata"] == 65
        assert item["metadata_parquet_bytes"] == sizes[item["date"]]["metadata_parquet"]
    probes = payload["entry_probes"]
    assert len(probes) == 2
    assert {p["date"] for p in probes} == {"2026-10-12", "2026-11-16"}
    for probe in probes:
        assert probe["selected_entry_minute_rows"] > 0
        assert probe["last_price_min"] <= probe["last_price_max"]
        assert probe["range_requests"] == 41
        assert probe["bytes_downloaded"] == 23_592_960
        assert probe["status"] == "entry_minute_diagnostic_only_not_full_trade_validation"
        for key in ("start_price_exact_matches", "peak_price_exact_matches", "exit_price_exact_matches"):
            assert 0 <= probe[key] <= probe["selected_entry_minute_rows"]
    assert summary["entry_probes"] == probes
    assert summary["target_metadata_contracts"] == len(metadata)
    print("VERIFIED: free-source coverage, target metadata, bounded probe aggregates, and fail-closed status")
    print("STATUS: #9 100% WR claim remains unverified; #8 remains unverified; bot NOT_READY_NOT_APPROVED")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, KeyError, ValueError, json.JSONDecodeError) as exc:
        print(f"VERIFICATION FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
