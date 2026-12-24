#!/usr/bin/env python3
import gzip
import hashlib
import importlib.util
import json
import os
import tarfile
import tempfile
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
AUDIT_PATH = REPO / "backtest/deep_otm/source/bhairava_all_sessions_audit.csv"
IST = timezone(timedelta(hours=5, minutes=30))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_file(path, entry):
    if not path.is_file():
        raise FileNotFoundError(path)
    data = path.read_bytes()
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise RuntimeError(f"Hash/byte mismatch: {path}")


def load_audit():
    audit = pd.read_csv(AUDIT_PATH)
    audit["date"] = pd.to_datetime(audit["date"]).dt.strftime("%Y-%m-%d")
    audit["start_time"] = audit["start_time"].astype(str).str[:5]
    return audit


def extract_nov16(tar_path, contracts, manifest):
    verify_file(tar_path, manifest["tar"])
    with tarfile.open(tar_path, "r") as archive:
        member = archive.getmember(manifest["member"]["name"])
        handle = archive.extractfile(member)
        if handle is None:
            raise RuntimeError("VED member is not a file")
        raw = handle.read()
    if len(raw) != manifest["member"]["bytes"] or hashlib.sha256(raw).hexdigest() != manifest["member"]["sha256"]:
        raise RuntimeError("VED member hash/byte mismatch")
    payload = json.loads(gzip.decompress(raw))
    if payload.get("expiry") != manifest["expiry"]:
        raise RuntimeError("VED expiry mismatch")
    contract = payload["contracts"][manifest["contract"]]
    if float(contract["strike"]) != float(manifest["strike"]) or contract["type"] != manifest["option_type"]:
        raise RuntimeError("VED contract mismatch")
    data = contract["data"]
    rows = []
    for index, timestamp in enumerate(data["timestamp"]):
        moment = datetime.fromtimestamp(timestamp, IST)
        if moment.date().isoformat() != manifest["date"]:
            continue
        rows.append({
            "timestamp": moment.isoformat(),
            "open": data["open"][index],
            "high": data["high"][index],
            "low": data["low"][index],
            "close": data["close"][index],
            "volume": data["volume"][index],
            "oi": data["open_interest"][index],
        })
    frame = pd.DataFrame(rows).sort_values("timestamp").reset_index(drop=True)
    if len(frame) != manifest["nov16_rows"] or frame["timestamp"].duplicated().any():
        raise RuntimeError("VED Nov16 coverage is incomplete or duplicated")
    if float(frame["high"].max()) != manifest["expected_official_high"] or float(frame["low"].min()) != manifest["expected_official_low"]:
        raise RuntimeError("VED Nov16 high/low does not match the expected official values")
    frame["expiry"] = manifest["expiry"]
    path = contracts / f"{manifest['date']}_{manifest['expiry']}_{manifest['strike']}_{manifest['option_type']}.csv"
    frame.to_csv(path, index=False)
    return frame


def official_verification(official_dir, raw_dir, selected, nov16):
    audit = load_audit()
    symbols = {row["date"]: symbol for row, symbol, expiry, group in selected}
    symbols["2026-11-16"] = "NIFTY26N1725200PE"
    rows = []
    for _, audit_row in audit.iterrows():
        date = audit_row["date"]
        if date not in symbols:
            continue
        symbol = symbols[date]
        compact = date.replace("-", "")
        path = official_dir / f"BhavCopy_NSE_FO_0_0_0_{compact}_F_0000.csv.zip"
        with zipfile.ZipFile(path) as archive:
            with archive.open(archive.namelist()[0]) as handle:
                official = pd.read_csv(handle)
        matches = official[official["FinInstrmNm"] == symbol]
        if len(matches) != 1:
            raise RuntimeError(f"Official contract not unique: {date} {symbol}")
        official_row = matches.iloc[0]
        if date == "2026-11-16":
            raw = nov16
        else:
            raw = pd.read_parquet(raw_dir / f"options_{date}.parquet")
            raw = raw[raw["tradingsymbol"] == symbol]
        result = {
            "date": date,
            "symbol": symbol,
            "expiry": official_row["XpryDt"],
            "official_high": float(official_row["HghPric"]),
            "official_low": float(official_row["LwPric"]),
            "official_lot": int(official_row["NewBrdLotQty"]),
            "official_close": float(official_row["ClsPric"]),
            "official_last": float(official_row["LastPric"]),
            "raw_bars": len(raw),
            "raw_high": float(raw["high"].max()),
            "raw_low": float(raw["low"].min()),
            "high_low_match": bool(float(raw["high"].max()) == float(official_row["HghPric"]) and float(raw["low"].min()) == float(official_row["LwPric"])),
            "intraday_status": "official_high_low_verified_third_party_candles",
        }
        if date == "2026-11-16":
            result["raw_source"] = "Ved-Aghera-15/dhan-nifty-sensex-options-1min data-v1"
        rows.append(result)
    output = {
        "status": "official_eod_and_bounded_intraday_crosscheck_complete_not_fill_proof",
        "official_files": len(rows),
        "target_contracts_verified": len(rows),
        "high_low_matches": sum(row["high_low_match"] for row in rows),
        "official_lot_65_matches": sum(row["official_lot"] == 65 for row in rows),
        "official_lot_size_values": sorted({row["official_lot"] for row in rows}),
        "source_engine_lot_75_confirmed": False,
        "intraday_missing_dates": [row["date"] for row in rows if not row["high_low_match"]],
        "rows": rows,
        "warning": "Official EOD high/low and lot verification does not prove intraday fills, causal signals, exits or costs.",
    }
    (ROOT / "data/ved_official_verification.json").write_text(json.dumps(output, indent=2) + "\n")
    return output


def write_derived_manifest():
    files = [
        "data/ved/bhairava_comparison.csv",
        "data/ved/bhairava_causal_range_sequence.csv",
        "data/ved/bhairava_timestamp_sensitivity.csv",
        "data/ved_official_verification.json",
        "results/ved/bhairava_summary.json",
        "results/bhairava_ved_combined_summary.json",
    ]
    for optional in ["data/ved/nov16_constituent_diagnostic.csv", "results/ved/nov16_constituent_summary.json"]:
        if (ROOT / optional).exists():
            files.append(optional)
    entries = []
    for name in files:
        path = ROOT / name
        data = path.read_bytes()
        entries.append({"file": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    manifest = {"raw_market_data_committed": False, "files": entries}
    (ROOT / "data/ved_derived_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def main():
    raw_dirs = [Path(value) for value in os.environ.get("BHAIRAVA_CONTRACT_DIRS", "").split(os.pathsep) if value]
    raw_dir = Path(os.environ.get("ADDYFU_PARQUET_DIR", ""))
    official_dir = Path(os.environ.get("ADDYFU_OFFICIAL_DIR", ""))
    tar_path = Path(os.environ.get("VED_TAR", ""))
    if not raw_dirs or not raw_dir.is_dir() or not official_dir.is_dir() or not tar_path.is_file():
        raise SystemExit("Set BHAIRAVA_CONTRACT_DIRS, ADDYFU_PARQUET_DIR, ADDYFU_OFFICIAL_DIR and VED_TAR; failing closed")
    for directory in raw_dirs:
        if not directory.is_dir():
            raise SystemExit(f"Contract directory not found: {directory}")
    for entry in json.loads((ROOT / "data/addyfu_download_manifest.json").read_text())["files"]:
        verify_file(raw_dir / entry["file"], entry)
    for entry in json.loads((ROOT / "data/addyfu_official_manifest.json").read_text())["files"]:
        verify_file(official_dir / entry["file"], entry)
    manifest = json.loads((ROOT / "data/ved_download_manifest.json").read_text())
    audit = load_audit()
    addyfu = load_module("addyfu_analyzer", ROOT / "scripts/analyze_addyfu_bhairava.py")
    base = load_module("base_analyzer", ROOT / "scripts/analyze_bhairava.py")
    with tempfile.TemporaryDirectory(prefix="ved_combined_") as temporary:
        contracts = Path(temporary)
        for directory in raw_dirs:
            for source in directory.glob("*.csv"):
                destination = contracts / source.name
                if destination.exists() or destination.is_symlink():
                    raise RuntimeError(f"Duplicate contract filename: {source.name}")
                destination.symlink_to(source)
        selected, selection = addyfu.select_contracts(raw_dir, audit)
        if len(selected) != 7:
            raise RuntimeError(f"Expected seven addyfu contracts, got {len(selected)}")
        addyfu.write_contracts(selected, contracts)
        nov16 = extract_nov16(tar_path, contracts, manifest)
        if len(list(contracts.glob("*.csv"))) != 37:
            raise RuntimeError("Combined contract coverage is not 37")
        base.CONTRACTS = contracts
        base.DATA = ROOT / "data/ved"
        base.RESULTS = ROOT / "results/ved"
        base.DATA.mkdir(parents=True, exist_ok=True)
        base.RESULTS.mkdir(parents=True, exist_ok=True)
        summary = base.analyze()
    summary["test_type"] = "bounded_multi_source_1m_candle_range_diagnostic_not_full_causal_backtest"
    summary["status"] = "unverified_rejected_as_proof"
    summary["source_dataset"] = "rissin + manishbaliii + addyfu + Ved-Aghera public third-party 1-minute candles"
    summary["selection_method"] = "existing exact-contract restores; addyfu unique entry-close match; VED exact symbol/expiry match; diagnostic only"
    summary["raw_market_data_committed"] = False
    comparison = pd.read_csv(ROOT / "data/ved/bhairava_comparison.csv")
    nov16_row = comparison.loc[comparison["date"] == manifest["date"]].iloc[0]
    summary["nov16_restoration"] = {
        "source": "Ved-Aghera-15/dhan-nifty-sensex-options-1min data-v1",
        "contract": manifest["contract"],
        "bars": int(len(nov16)),
        "entry_close_exact": bool(nov16_row["entry_close_exact"]),
        "entry_in_range": bool(nov16_row["entry_in_range"]),
        "causal_peak_then_exit": bool(nov16_row["causal_peak_then_exit"]),
        "fixed_15m_points": float(nov16_row["replay_15m_points"]),
    }
    summary["official_lot_65_fixed_15m_replay_diagnostic"] = {
        "formula": "enter at stated entry bar close; exit at stated entry +15 minute bar close; official NSE lot 65; before costs",
        "wins": int((comparison["replay_15m_points"] > 0).sum()),
        "losses": int((comparison["replay_15m_points"] < 0).sum()),
        "net_1lot_before_costs": round(float((comparison["replay_15m_points"] * 65).sum()), 2),
        "warning": "Official-lot sensitivity only; predetermined ledger entries and a different exit rule, not validation.",
    }
    summary["official_verification"] = official_verification(official_dir, raw_dir, selected, nov16)
    constituent_summary = ROOT / "results/ved/nov16_constituent_summary.json"
    if constituent_summary.exists():
        summary["constituent_diagnostic"] = json.loads(constituent_summary.read_text())
    (ROOT / "results/ved/bhairava_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (ROOT / "results/bhairava_ved_combined_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    write_derived_manifest()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
