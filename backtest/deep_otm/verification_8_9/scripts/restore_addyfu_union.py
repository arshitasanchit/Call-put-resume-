#!/usr/bin/env python3
import argparse
import concurrent.futures
import csv
import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]


def valid(path, entry):
    if not path.is_file() or path.stat().st_size != entry["bytes"]:
        return False
    return hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]


def fetch_release(month, output):
    tag = "minute-" + month
    path = output / f"release_{tag}.json"
    if path.exists():
        return tag, json.loads(path.read_text())
    proc = subprocess.run(["gh", "api", "--method", "GET", f"repos/addyfu/zerodha-data/releases/tags/{tag}"], capture_output=True, text=True, timeout=35)
    if proc.returncode != 0:
        return tag, {"error": (proc.stderr or proc.stdout)[-500:]}
    path.write_text(proc.stdout)
    return tag, json.loads(proc.stdout)


def download(entry, output):
    destination = output / entry["file"]
    if valid(destination, entry):
        return {"date": entry["date"], "status": "cached", "file": entry["file"]}
    proc = subprocess.run(["gh", "release", "download", entry["tag"], "--repo", "addyfu/zerodha-data", "--pattern", entry["file"], "--dir", str(output)], capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        return {"date": entry["date"], "status": "download_failed", "file": entry["file"], "error": (proc.stderr or proc.stdout)[-500:]}
    if not valid(destination, entry):
        return {"date": entry["date"], "status": "hash_mismatch", "file": entry["file"]}
    return {"date": entry["date"], "status": "downloaded", "file": entry["file"], "bytes": entry["bytes"], "sha256": entry["sha256"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--manifest-out", required=True)
    parser.add_argument("--cache-dir")
    parser.add_argument("--min-date", default="")
    parser.add_argument("--max-date", default="9999-12-31")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-bytes", type=int, default=350 * 1024 * 1024)
    args = parser.parse_args()
    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    workers = max(1, min(args.workers, 4))
    dates = set()
    for filename in ["bhairava_all_sessions_audit.csv", "bhairava_non_traded_audit.csv"]:
        with (REPO / "backtest/deep_otm/source" / filename).open() as handle:
            dates.update(row["date"] for row in csv.DictReader(handle))
    dates = sorted(date for date in dates if args.min_date <= date <= args.max_date)
    months = sorted({date[:7] for date in dates})
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        releases = dict(pool.map(lambda month: fetch_release(month, output), months))
    assets = {}
    missing = []
    for date in dates:
        tag = "minute-" + date[:7]
        release = releases.get(tag, {})
        filename = f"minute_{date}.parquet"
        matches = [asset for asset in release.get("assets", []) if asset.get("name") == filename]
        if len(matches) != 1:
            missing.append({"date": date, "tag": tag, "file": filename, "status": "asset_absent_or_metadata_unavailable"})
            continue
        asset = matches[0]
        digest = asset.get("digest", "")
        if not digest.startswith("sha256:"):
            missing.append({"date": date, "tag": tag, "file": filename, "status": "digest_missing"})
            continue
        assets[date] = {"date": date, "tag": tag, "file": filename, "bytes": asset["size"], "sha256": digest.split(":", 1)[1]}
    if args.cache_dir:
        cache = Path(args.cache_dir).resolve()
        for date, entry in assets.items():
            destination = output / entry["file"]
            cached = cache / entry["file"]
            if not valid(destination, entry) and valid(cached, entry):
                destination.write_bytes(cached.read_bytes())
    pending = [entry for date, entry in sorted(assets.items()) if not valid(output / entry["file"], entry)]
    planned = sum(entry["bytes"] for entry in pending)
    if planned > args.max_bytes:
        raise SystemExit(f"Planned bytes exceed cap: {planned} > {args.max_bytes}")
    results = []
    for month in months:
        entries = [entry for date, entry in sorted(assets.items()) if date.startswith(month) and not valid(output / entry["file"], entry)]
        if not entries:
            continue
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            results.extend(pool.map(lambda entry: download(entry, output), entries))
    files = [entry for date, entry in sorted(assets.items()) if valid(output / entry["file"], entry)]
    failures = [result for result in results if result["status"] not in {"cached", "downloaded"}]
    manifest = {
        "raw_market_data_committed": False,
        "source_repository": "addyfu/zerodha-data",
        "date_union": "all_sessions_plus_non_traded_audit",
        "source_url": "https://github.com/addyfu/zerodha-data/releases",
        "selection": f"{args.min_date or 'all'} through {args.max_date}",
        "workers": workers,
        "files": files,
        "missing_assets": missing,
        "failures": failures,
        "download_results": results,
        "total_bytes": sum(entry["bytes"] for entry in files),
    }
    manifest_path = Path(args.manifest_out)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"verified_files": len(files), "total_bytes": manifest["total_bytes"], "missing_assets": len(missing), "failures": len(failures)}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
