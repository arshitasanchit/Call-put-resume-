#!/usr/bin/env python3
import argparse
import hashlib
import io
import json
import os
import ssl
import urllib.request
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq


class HTTPRangeReader(io.RawIOBase):
    def __init__(self, url, size):
        self.url = url
        self.size = size
        self.pos = 0
        self.context = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))
        self.requests = 0
        self.bytes_downloaded = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=io.SEEK_SET):
        if whence == io.SEEK_SET:
            self.pos = offset
        elif whence == io.SEEK_CUR:
            self.pos += offset
        elif whence == io.SEEK_END:
            self.pos = self.size + offset
        else:
            raise ValueError(whence)
        if self.pos < 0:
            raise ValueError(self.pos)
        return self.pos

    def read(self, n=-1):
        if self.closed:
            raise ValueError("I/O operation on closed file")
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        end = min(self.size - 1, self.pos + n - 1)
        request = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}", "User-Agent": "Mozilla/5.0"})
        self.requests += 1
        with urllib.request.urlopen(request, timeout=120, context=self.context) as response:
            if response.status != 206:
                raise RuntimeError(f"Range request ignored: HTTP {response.status}")
            data = response.read()
        self.bytes_downloaded += len(data)
        self.pos += len(data)
        return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--remote-manifest")
    parser.add_argument("--url")
    parser.add_argument("--columns")
    parser.add_argument("--allow-serialization-difference", action="store_true")
    args = parser.parse_args()
    manifest = json.loads(Path(args.manifest).read_text())
    remote = json.loads(Path(args.remote_manifest).read_text()) if args.remote_manifest else {}
    url = args.url or manifest.get("source_url") or remote.get("url")
    if not url:
        raise SystemExit("Missing source URL")
    columns = args.columns.split(",") if args.columns else remote.get("columns") or ["date", "expiry", "strike", "option_type", "timestamp", "open", "high", "low", "close", "volume"]
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    head = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    context = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))
    with urllib.request.urlopen(head, timeout=60, context=context) as response:
        size = int(response.headers["Content-Length"])
    reader = HTTPRangeReader(url, size)
    parquet = pq.ParquetFile(reader)
    offsets = {}
    offset = 0
    for group_id in range(parquet.metadata.num_row_groups):
        offsets[group_id] = offset
        offset += parquet.metadata.row_group(group_id).num_rows
    contracts = manifest["contracts"]
    groups = sorted({entry.get("remote_row_group") or entry["remote_row_groups"][0] for entry in contracts})
    found = {entry["file"]: [] for entry in contracts}
    scan = []
    for group_id in groups:
        before = reader.bytes_downloaded
        frame = parquet.read_row_group(group_id, columns=columns).to_pandas()
        global_indices = range(offsets[group_id], offsets[group_id] + len(frame))
        frame["_global_idx"] = list(global_indices)
        if "date" not in frame:
            frame["date"] = pd.to_datetime(frame["timestamp"]).dt.strftime("%Y-%m-%d")
        frame["date"] = pd.to_datetime(frame["date"]).dt.strftime("%Y-%m-%d")
        frame["expiry"] = pd.to_datetime(frame["expiry"]).dt.strftime("%Y-%m-%d")
        for entry in contracts:
            entry_groups = [entry.get("remote_row_group")] if entry.get("remote_row_group") is not None else entry["remote_row_groups"]
            if group_id not in entry_groups:
                continue
            mask = (
                (frame["_global_idx"] >= entry["remote_row_idx_min"])
                & (frame["_global_idx"] <= entry["remote_row_idx_max"])
                & (frame["date"] == entry["date"])
                & (frame["expiry"] == entry["expiry"])
                & (frame["strike"].astype(float) == float(entry["strike"]))
                & (frame["option_type"] == entry["option_type"])
            )
            part = frame.loc[mask, columns].copy()
            if len(part):
                found[entry["file"]].append(part)
        scan.append({"row_group": group_id, "rows_read": len(frame), "bytes_downloaded": reader.bytes_downloaded - before})
        print("group", group_id, "rows", len(frame), "bytes", reader.bytes_downloaded - before, flush=True)
    results = []
    for entry in contracts:
        parts = found[entry["file"]]
        if not parts:
            results.append({"file": entry["file"], "status": "not_found"})
            continue
        part = pd.concat(parts, ignore_index=True)
        if len(part) != entry["rows"]:
            results.append({"file": entry["file"], "status": "row_count_mismatch", "expected": entry["rows"], "actual": len(part)})
            continue
        destination = output / entry["file"]
        part.to_csv(destination, index=False)
        data = destination.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        results.append({"file": entry["file"], "status": "verified" if len(data) == entry["compact_csv_bytes"] and digest == entry["compact_csv_sha256"] else "csv_hash_mismatch", "rows": len(part), "bytes": len(data), "sha256": digest, "expected_sha256": entry["compact_csv_sha256"]})
    result = {"url": url, "size": size, "columns": columns, "row_groups_read": groups, "range_requests": reader.requests, "bytes_downloaded": reader.bytes_downloaded, "scan": scan, "results": results, "allow_serialization_difference": args.allow_serialization_difference}
    manifest_out = output / "restore_manifest.json"
    manifest_out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    allowed = {"verified"} if not args.allow_serialization_difference else {"verified", "csv_hash_mismatch"}
    if any(item["status"] not in allowed for item in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
