#!/usr/bin/env python3
import io
import json
import os
import ssl
import urllib.request
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
DEFAULT_URL = "https://huggingface.co/datasets/manishbaliii/nifty-options-data/resolve/main/upstox_FINAL_COMPLETE.parquet?download=true"
TARGET_DATES = {"2026-07-27", "2026-08-17", "2026-08-24", "2026-08-31", "2026-09-21"}
GROUPS = [15, 16, 17, 18]
COLUMNS = ["timestamp", "expiry", "strike", "option_type", "open", "high", "low", "close", "volume", "oi", "trading_symbol"]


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
    url = os.environ.get("MANISH_PARQUET_URL", DEFAULT_URL)
    audit_path = Path(os.environ.get("BHAIRAVA_AUDIT", REPO / "backtest/deep_otm/source/bhairava_all_sessions_audit.csv"))
    target_map_path = Path(os.environ.get("BHAIRAVA_TARGET_MAP", ROOT / "data/bhairava_target_expiry_map.csv"))
    output = Path(os.environ.get("MANISH_CONTRACT_DIR", "/tmp/bhairava_manish_contracts"))
    manifest_path = Path(os.environ.get("MANISH_MANIFEST", "/tmp/bhairava_manish_manifest.json"))
    output.mkdir(parents=True, exist_ok=True)
    audit = pd.read_csv(audit_path).rename(columns={"opt_type": "option_type"})
    audit["date"] = pd.to_datetime(audit["date"]).dt.strftime("%Y-%m-%d")
    targets = audit[audit["date"].isin(TARGET_DATES)].merge(
        pd.read_csv(target_map_path)[["date", "target_expiry", "strike", "option_type"]],
        on=["date", "strike", "option_type"], how="left", validate="one_to_one"
    )
    if targets["target_expiry"].isna().any():
        raise RuntimeError("Missing target expiry mapping; failing closed")

    head_request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    context = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))
    with urllib.request.urlopen(head_request, timeout=60, context=context) as response:
        size = int(response.headers["Content-Length"])
    reader = HTTPRangeReader(url, size)
    parquet = pq.ParquetFile(reader)
    if parquet.metadata.num_row_groups <= max(GROUPS):
        raise RuntimeError("Unexpected remote row-group layout; refusing to guess")
    offsets = {}
    offset = 0
    for i in range(parquet.metadata.num_row_groups):
        offsets[i] = offset
        offset += parquet.metadata.row_group(i).num_rows

    found = {date: [] for date in TARGET_DATES}
    scan = []
    for group_id in GROUPS:
        before = reader.bytes_downloaded
        frame = parquet.read_row_group(group_id, columns=COLUMNS).to_pandas()
        frame["date"] = pd.to_datetime(frame["timestamp"]).dt.strftime("%Y-%m-%d")
        frame["source_row_group"] = group_id
        frame["source_row_index"] = range(offsets[group_id], offsets[group_id] + len(frame))
        for date in TARGET_DATES:
            for _, target in targets[targets["date"] == date].iterrows():
                mask = (
                    (frame["date"] == date)
                    & (frame["expiry"] == target["target_expiry"])
                    & (frame["strike"].astype(float) == float(target["strike"]))
                    & (frame["option_type"] == target["option_type"])
                )
                part = frame[mask].copy()
                if len(part):
                    filename = f"{date}_{target['target_expiry']}_{int(target['strike'])}_{target['option_type']}.csv"
                    part.to_csv(output / filename, index=False)
                    found[date].append({"date": date, "expiry": target["target_expiry"], "strike": int(target["strike"]), "option_type": target["option_type"], "rows": len(part), "file": filename, "first_bar": str(part["timestamp"].min()), "last_bar": str(part["timestamp"].max())})
        scan.append({"row_group": group_id, "rows_read": len(frame), "bytes_downloaded": reader.bytes_downloaded - before})
        print("group", group_id, "rows", len(frame), "bytes", reader.bytes_downloaded - before, flush=True)

    coverage = []
    for _, target in targets.iterrows():
        matches = found[target["date"]]
        coverage.append({"date": target["date"], "expiry": target["target_expiry"], "strike": int(target["strike"]), "option_type": target["option_type"], "status": "found" if matches else "not_found_in_selected_groups", "matches": matches})
    result = {"url": url, "size": size, "columns": COLUMNS, "row_groups_read": GROUPS, "range_requests": reader.requests, "bytes_downloaded": reader.bytes_downloaded, "scan": scan, "coverage": coverage, "warning": "Third-party public candles; feed/provenance not independently documented; bounded exact-contract diagnostic, not official order-book/fill evidence."}
    manifest_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"range_requests": reader.requests, "bytes_downloaded": reader.bytes_downloaded, "coverage": coverage}, indent=2))


if __name__ == "__main__":
    main()
