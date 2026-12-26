#!/usr/bin/env python3
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
SOURCE = REPO / "backtest/deep_otm/source"
RESULTS = ROOT / "results"
DATA = ROOT / "data"


def main():
    raw = pd.read_csv(SOURCE / "p123_input_positions.csv")
    summary = pd.read_csv(SOURCE / "p123_backtest_summary.csv")
    skipped = pd.read_csv(SOURCE / "p123_skipped_positions.csv")
    quotes = pd.read_parquet(SOURCE / "p123_cache/quotes.parquet")
    zero = raw[raw["quantity"] <= 0].copy()
    analyzed = raw[raw["quantity"] > 0].copy()
    summary_keys = set(zip(summary["symbol"], summary["entry_date"]))
    zero_keys = set(zip(zero["symbol"], zero["entry_date"]))
    missing_keys = set(zip(raw["symbol"], raw["entry_date"])) - summary_keys
    if missing_keys != zero_keys:
        raise AssertionError("Summary omissions are not exactly the zero-quantity rows")
    if len(analyzed) != len(summary):
        raise AssertionError("Analyzed input and summary counts differ")
    quote_keys = set(zip(quotes["symbol"], quotes["quote_date"].astype(str)))
    entry_dates = pd.to_datetime(analyzed["entry_date"]).dt.strftime("%Y%m%d")
    exit_dates = pd.to_datetime(analyzed["exit_date"]).dt.strftime("%Y%m%d")
    entry_coverage = sum((symbol, date) in quote_keys for symbol, date in zip(analyzed["symbol"], entry_dates))
    exit_coverage = sum((symbol, date) in quote_keys for symbol, date in zip(analyzed["symbol"], exit_dates))
    fields = {}
    for field in ("iv", "delta", "gamma", "theta", "vega", "open_interest", "volume", "bid", "ask"):
        values = quotes[field]
        fields[field] = {
            "nonzero_rows": int((values.fillna(0) != 0).sum()),
            "null_rows": int(values.isna().sum()),
            "min": float(values.min()),
            "max": float(values.max()),
        }
    audit = {
        "test_type": "source_offline_cache_audit_not_new_genuine_data_backtest",
        "status": "not_independently_verified",
        "raw_input_rows": len(raw),
        "zero_quantity_rows_excluded_by_source_parser": len(zero),
        "analyzed_positions": len(analyzed),
        "summary_rows": len(summary),
        "executed": int((~summary["skipped"]).sum()),
        "skipped": int(summary["skipped"].sum()),
        "skip_rate_pct": round(100 * summary["skipped"].sum() / len(summary), 4),
        "summary_omissions_exactly_zero_quantity": True,
        "zero_quantity_rows": zero[["symbol", "entry_date", "exit_date", "quantity"]].to_dict(orient="records"),
        "cache": {
            "quote_rows": len(quotes),
            "quote_symbols": int(quotes["symbol"].nunique()),
            "quote_dates": int(quotes["quote_date"].nunique()),
            "quote_date_min": int(quotes["quote_date"].min()),
            "quote_date_max": int(quotes["quote_date"].max()),
            "rights": {str(key): int(value) for key, value in quotes["right"].value_counts().items()},
            "analyzed_entry_date_with_same_symbol_quote": int(entry_coverage),
            "analyzed_exit_date_with_same_symbol_quote": int(exit_coverage),
            "analyzed_rows_with_any_symbol_quote": int(analyzed["symbol"].isin(set(quotes["symbol"])).sum()),
            "analyzed_unique_symbols": int(analyzed["symbol"].nunique()),
            "fields": fields,
        },
        "genuine_data_blocker": "The cache is partial; IV/delta/gamma/theta/vega/OI are all zero, and no inspected public dataset supplied the actual input symbols with complete historical option quotes.",
        "bot_status": "NOT_READY_NOT_APPROVED",
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "p123_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    zero.to_csv(DATA / "p123_zero_quantity_rows.csv", index=False)
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
