#!/usr/bin/env python3
import argparse
import concurrent.futures
import hashlib
import json
import subprocess
from pathlib import Path
from urllib.parse import quote

DATASET = "mvignesh2k19/nifty50-stocks-1min-2021-2026-mirror"
STOCKS = ["HDFCBANK", "RELIANCE", "ICICIBANK", "INFY", "TCS", "ITC", "LT", "BHARTIARTL", "AXISBANK", "SBIN"]


def download(entry, output):
    path = output / entry["file"]
    if not path.exists() or path.stat().st_size != entry["bytes"]:
        url = f"https://www.kaggle.com/api/v1/datasets/download/{DATASET}?file_name={quote(entry['file'])}"
        proc = subprocess.run(["curl", "-L", "--max-time", "180", "-sS", url, "-o", str(path)], capture_output=True, text=True, timeout=200)
        if proc.returncode != 0:
            return {"stock": entry["stock"], "status": "download_failed", "error": proc.stderr[-500:]}
    if not path.is_file() or path.stat().st_size != entry["bytes"]:
        return {"stock": entry["stock"], "status": "byte_mismatch"}
    result = dict(entry)
    result["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    result["status"] = "verified"
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--manifest-out", required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    workers = max(1, min(args.workers, 4))
    url = f"https://www.kaggle.com/api/v1/datasets/list/{DATASET}?page_size=200"
    proc = subprocess.run(["curl", "-L", "--max-time", "30", "-sS", url], capture_output=True, text=True, timeout=40)
    if proc.returncode != 0:
        raise SystemExit(proc.stderr)
    files = json.loads(proc.stdout).get("datasetFiles", [])
    entries = []
    for stock in STOCKS:
        filename = stock + "-EQ.parquet"
        matches = [item for item in files if item.get("name") == filename]
        if len(matches) != 1:
            raise SystemExit(f"Missing file metadata for {filename}")
        entries.append({"stock": stock, "file": filename, "bytes": matches[0]["totalBytes"]})
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda entry: download(entry, output), entries))
    failures = [result for result in results if result["status"] != "verified"]
    manifest = {
        "raw_market_data_committed": False,
        "source": DATASET,
        "source_url": f"https://www.kaggle.com/datasets/{DATASET}",
        "provenance": "README describes a repack of shreyashautomation/nifty50-1min-data (MIT); original source unstated; third-party OHLCV with survivorship bias",
        "coverage_note": "Per-stock files cover 2021-06-21 through 2026-06-19 depending on stock; use only through 2026-06-19 with addyfu fallback",
        "workers": workers,
        "files": results,
        "failures": failures,
    }
    manifest_path = Path(args.manifest_out)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"verified_files": len(results) - len(failures), "failures": len(failures)}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
