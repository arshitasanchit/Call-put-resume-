#!/usr/bin/env python3
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_hash(path, entry):
    data = path.read_bytes()
    assert len(data) == entry["bytes"], path
    assert hashlib.sha256(data).hexdigest() == entry["sha256"], path


def main():
    required = [
        REPO / "RESUME.md",
        REPO / "AGENTS.md",
        REPO / "resume.py",
        REPO / "resume/README.md",
        REPO / ".github/workflows/ci.yml",
        REPO / "STATE.json",
        REPO / "STRATEGY_REGISTER.md",
        REPO / "CHECKPOINT.md",
        REPO / "RESTORE.md",
        REPO / "memory/README.md",
        REPO / "memory/2026-12-24/new-sandbox-resume.md",
        REPO / "harness/data/deep_otm_causal_gate.json",
        ROOT / "data/causal_gate/derived_manifest.json",
        ROOT / "data/deep_parallel_search_results.json",
        ROOT / "data/deep_parallel_search_manifest.json",
    ]
    for path in required:
        assert path.is_file(), path
    state = load_json(REPO / "STATE.json")
    assert state["resume_guide"] == "RESUME.md"
    resume_guide = (REPO / "RESUME.md").read_text(encoding="utf-8")
    agents = (REPO / "AGENTS.md").read_text(encoding="utf-8")
    assert "python3 resume.py --apply" in resume_guide
    assert "python3 resume.py --apply" in agents
    ci_workflow = (REPO / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert "python3 resume.py" in ci_workflow
    assert "python3 resume.py --apply" in ci_workflow
    assert "git archive HEAD" in ci_workflow
    assert "pull_request:" in ci_workflow
    assert state["bot_status"] == "NOT_READY_NOT_APPROVED"
    assert state["multi_instrument_gate"].startswith("minimum_2_preferably_4")
    search_manifest = load_json(ROOT / "data/deep_parallel_search_manifest.json")
    assert search_manifest["raw_market_data_committed"] is False
    search_path = ROOT / search_manifest["file"]
    verify_hash(search_path, search_manifest)
    search_results = load_json(search_path)
    assert len(search_results) == 50
    assert search_manifest["task_count"] == 50
    for name in ["addyfu_derived_manifest.json", "ved_derived_manifest.json", "all_constituents_derived_manifest.json", "causal_gate/derived_manifest.json"]:
        manifest = load_json(ROOT / "data" / name)
        assert manifest["raw_market_data_committed"] is False
        for entry in manifest["files"]:
            verify_hash(ROOT / entry["file"], entry)
    for name in ["ved_download_manifest.json", "addyfu_minute_all_manifest.json", "mvignesh_top10_manifest.json"]:
        manifest = load_json(ROOT / "data" / name)
        assert manifest["raw_market_data_committed"] is False
    raw_artifacts = [path for path in ROOT.rglob("*") if path.is_file() and (path.suffix in {".parquet", ".tar", ".zip", ".gz"} or path.name.endswith(".json.gz"))]
    assert not raw_artifacts, raw_artifacts
    print("VERIFIED: new-sandbox resume guide, auto-resume bootstrap, STATE, 50-task search evidence, derived hashes and raw-data policy")
    print("STATUS: resume bundle ready; #9 remains unverified/rejected as proof; bot NOT_READY_NOT_APPROVED")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, KeyError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"VERIFICATION FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
