#!/usr/bin/env python3
import importlib.util
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]


def main():
    raw_dirs = [Path(value) for value in os.environ.get("BHAIRAVA_CONTRACT_DIRS", "").split(os.pathsep) if value]
    if not raw_dirs:
        raise SystemExit("Set BHAIRAVA_CONTRACT_DIRS to restored rissin and Manish contract directories; failing closed")
    for directory in raw_dirs:
        if not directory.is_dir():
            raise SystemExit(f"Contract directory not found: {directory}")
    spec = importlib.util.spec_from_file_location("bhairava_analyzer", ROOT / "scripts/analyze_bhairava.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory(prefix="bhairava_combined_") as temporary:
        combined = Path(temporary)
        for directory in raw_dirs:
            for source in directory.glob("*.csv"):
                destination = combined / source.name
                if destination.exists() or destination.is_symlink():
                    raise RuntimeError(f"Duplicate contract filename: {source.name}")
                destination.symlink_to(source)
        module.CONTRACTS = combined
        module.DATA = ROOT / "data/extended"
        module.RESULTS = ROOT / "results/extended"
        module.DATA.mkdir(parents=True, exist_ok=True)
        module.RESULTS.mkdir(parents=True, exist_ok=True)
        summary = module.analyze()
    summary["test_type"] = "bounded_multi_source_1m_candle_range_diagnostic_not_full_causal_backtest"
    summary["source_dataset"] = "rissin/nse-options-intraday + manishbaliii/nifty-options-data (bounded exact-contract candle diagnostic)"
    manifest = Path(os.environ.get("MANISH_REMOTE_MANIFEST", ROOT / "data/manish_remote_download_manifest.json"))
    if manifest.exists():
        summary["additional_coverage"] = json.loads(manifest.read_text())["coverage"]
    destination = ROOT / "results/bhairava_extended_summary.json"
    destination.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
