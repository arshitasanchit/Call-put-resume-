#!/usr/bin/env python3
"""Scan this repository and produce a durable, fail-closed resume packet.

Run from any directory with ``python3 /path/to/resume.py --apply``.  The script
uses only the Python standard library and never downloads market data, trades,
deploys, or pushes to GitHub.  The agent must still follow AGENTS.md and the
normal reviewed git delivery workflow.
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE_PATH = ROOT / "STATE.json"
REPORT_DIR = ROOT / "resume"
VERIFICATION_ROOT = ROOT / "backtest/deep_otm/verification_8_9"
RULE_FILES = [
    "AGENTS.md",
    "STATE.json",
    "STRATEGY_REGISTER.md",
    "CHECKPOINT.md",
    "RESTORE.md",
    "JOURNEY.md",
    "RESUME.md",
    "memory/README.md",
    "backtest/deep_otm/verification_8_9/README.md",
]
REQUIRED_FILES = RULE_FILES + [
    "harness/data/README.md",
    "resume/README.md",
    "backtest/deep_otm/verification_8_9/scripts/verify_resume_bundle.py",
    "backtest/deep_otm/verification_8_9/scripts/verify_causal_gate.py",
]
VERIFIERS = [
    ("resume_bundle", ["backtest/deep_otm/verification_8_9/scripts/verify_resume_bundle.py", "--stage"]),
    ("causal_gate", ["backtest/deep_otm/verification_8_9/scripts/verify_causal_gate.py"]),
    ("original_results", ["backtest/deep_otm/verification_8_9/scripts/verify_results.py", "--stage"]),
    ("extended_results", ["backtest/deep_otm/verification_8_9/scripts/verify_extended_results.py", "--stage"]),
    ("free_source_search", ["backtest/deep_otm/verification_8_9/scripts/verify_free_source_search.py"]),
    ("addyfu", ["backtest/deep_otm/verification_8_9/scripts/verify_addyfu_results.py", "--stage"]),
    ("ved", ["backtest/deep_otm/verification_8_9/scripts/verify_ved_results.py", "--stage"]),
    ("all_constituents", ["backtest/deep_otm/verification_8_9/scripts/verify_all_constituents.py", "--stage"]),
    ("deep_otm_metrics", ["backtest/deep_otm/recompute_metrics.py"]),
]
SECRET_PATTERNS = [
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
]


def utc_now():
    return datetime.now(timezone.utc)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_command(command, timeout=90):
    try:
        completed = subprocess.run(
            [sys.executable] + command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = (completed.stdout + completed.stderr).strip()
        return {
            "command": " ".join([sys.executable] + command),
            "returncode": completed.returncode,
            "output": output[-4000:],
        }
    except subprocess.TimeoutExpired as exc:
        return {"command": " ".join([sys.executable] + command), "returncode": 124, "output": f"timeout: {exc}"}
    except OSError as exc:
        return {"command": " ".join([sys.executable] + command), "returncode": 127, "output": str(exc)}


def git_command(*args):
    try:
        completed = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=20)
        return completed.stdout.strip() if completed.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def memory_links():
    path = ROOT / "memory/README.md"
    text = path.read_text(encoding="utf-8")
    return sorted(set(re.findall(r"\]\((\d{4}-\d{2}-\d{2}/[^)]+\.md)\)", text)))


def open_restore_items():
    path = ROOT / "RESTORE.md"
    text = path.read_text(encoding="utf-8")
    if "## UNIMPORTABLE LEDGER" not in text:
        return []
    ledger = text.split("## UNIMPORTABLE LEDGER", 1)[1]
    items = []
    for line in ledger.splitlines():
        if not line.startswith("|") or line.startswith("|---"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or cells[0] in {"Kya", "Item"}:
            continue
        status = cells[-1]
        if "OPEN" in status or "PENDING" in status:
            items.append({"item": cells[0], "status": status})
    return items


def secret_and_raw_scan():
    secret_hits = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        try:
            if path.stat().st_size > 2_000_000:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, pattern in SECRET_PATTERNS:
            for match in pattern.finditer(text):
                secret_hits.append({"file": str(path.relative_to(ROOT)), "type": label, "line": text.count("\n", 0, match.start()) + 1})
    raw_artifacts = [
        str(path.relative_to(ROOT))
        for path in VERIFICATION_ROOT.rglob("*")
        if path.is_file() and (path.suffix in {".parquet", ".tar", ".zip", ".gz"} or path.name.endswith(".json.gz"))
    ]
    return secret_hits, raw_artifacts


def human_report(report):
    verification = report["verification"]
    lines = [
        f"AUTO RESUME: {report['status']}",
        f"Branch: {report['branch'] or 'unknown'}  Head: {report['head'] or 'unknown'}",
        f"Next experiment: {report['state'].get('next_exp', 'unknown')}",
        f"Next action: {report['state'].get('next_action', 'inspect open restore items')}",
        f"Verification: {verification['passed']}/{verification['total']} checks passed ({verification['status']})",
        f"Memory logs indexed: {len(report['memory_logs'])}",
        f"Open restore items: {len(report['open_restore_items'])}",
        f"Resume packet: {report['packet']['human']}",
    ]
    if report["pending_user"]:
        lines.append(f"External input required: {report['pending_user']}")
    if report["dirty_files"]:
        lines.append(f"Dirty files after scan: {len(report['dirty_files'])} (review before commit)")
    return "\n".join(lines)


def write_packet(report):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    rulebook = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    memory_index = (ROOT / "memory/README.md").read_text(encoding="utf-8")
    (REPORT_DIR / "latest.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# Auto resume packet",
        "",
        f"Generated (UTC): {report['generated_at']}",
        "",
        "## Start",
        "",
        "From the repository root run `python3 resume.py --apply`, then read this file and `STATE.json`.",
        "Follow `AGENTS.md`; the script does not download data, trade, deploy, or push.",
        "",
        "## Rulebook — apply these rules",
        "",
        "```text",
        rulebook.rstrip(),
        "```",
        "",
        "## Memory index",
        "",
        "```text",
        memory_index.rstrip(),
        "```",
        "",
        "## Current resume-point",
        "",
        f"- Branch/head: `{report['branch']}` / `{report['head']}`",
        f"- Next experiment: `{report['state'].get('next_exp', 'unknown')}`",
        f"- Next action: {report['state'].get('next_action', 'inspect open restore items')}",
        f"- Bot status: `{report['bot_status']}`",
        f"- Multi-instrument gate: `{report['multi_instrument_gate']}`",
        "",
        "## Verification",
        "",
        f"- Status: **{report['verification']['status']}** ({report['verification']['passed']}/{report['verification']['total']})",
    ]
    for check in report["verification"]["checks"]:
        lines.append(f"  - `{check['name']}`: return code {check['returncode']}")
    lines += [
        "",
        "## Memory and rules",
        "",
        f"- Indexed memory logs: {len(report['memory_logs'])}",
        f"- Latest memory log: `{report['latest_memory']}`",
        "- Rules to apply: `AGENTS.md`, `STATE.json`, `STRATEGY_REGISTER.md`, `CHECKPOINT.md`, `RESTORE.md`, `JOURNEY.md`, `memory/README.md`",
        "",
        "## Indexed memory logs",
        "",
    ]
    for link in report["memory_logs"]:
        lines.append(f"- `{link}`")
    lines += [
        "",
        "## External input required",
        "",
        f"- {report['pending_user'] or 'None'}",
        "",
        "## Open recovery items",
        "",
    ]
    for item in report["open_restore_items"]:
        lines.append(f"- {item['item']} — {item['status']}")
    lines += [
        "",
        "## Delivery",
        "",
        "Review `git status`, stage only intended files, and use the existing targeted PR workflow. Do not commit raw market data or secrets.",
        "",
    ]
    (REPORT_DIR / "latest.md").write_text("\n".join(lines), encoding="utf-8")


def update_memory(report):
    date = report["generated_at"][:10]
    memory_dir = ROOT / "memory" / date
    memory_dir.mkdir(parents=True, exist_ok=True)
    relative = f"{date}/auto-resume.md"
    content = "\n".join([
        f"# Auto resume scan — {date}",
        "",
        f"- Generated (UTC): {report['generated_at']}",
        f"- Branch/head: `{report['branch']}` / `{report['head']}`",
        f"- Verification: **{report['verification']['status']}** ({report['verification']['passed']}/{report['verification']['total']})",
        f"- Next experiment: `{report['state'].get('next_exp', 'unknown')}`",
        f"- Next action: {report['state'].get('next_action', 'inspect open restore items')}",
        f"- Resume packet: `resume/latest.md` and `resume/latest.json`",
        f"- Open restore items: {len(report['open_restore_items'])}",
        f"- External input required: {report['pending_user'] or 'None'}",
        "- Raw market data was not downloaded by this scan; bot remains NOT_READY_NOT_APPROVED.",
        "",
    ])
    memory_path = ROOT / "memory" / relative
    if memory_path.exists():
        existing = memory_path.read_text(encoding="utf-8")
        entry = content.replace(f"# Auto resume scan — {date}", f"## Auto resume scan — {report['generated_at']}", 1)
        content = existing.rstrip() + "\n\n" + entry
    memory_path.write_text(content, encoding="utf-8")
    index_path = ROOT / "memory/README.md"
    index = index_path.read_text(encoding="utf-8")
    link = f"[auto-resume.md]({relative})"
    if relative not in index:
        row = f"| {date} | {link} | Automatic repo scan, verification, resume packet and memory update |\n"
        index = index.replace("\n\n## Rule\n", "\n" + row + "\n## Rule\n", 1)
        index_path.write_text(index, encoding="utf-8")
    return relative


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write resume packet, STATE.json auto_resume metadata and memory log")
    parser.add_argument("--skip-verifiers", action="store_true", help="report only; cannot be combined with --apply")
    parser.add_argument("--json", action="store_true", help="print the full JSON report")
    args = parser.parse_args()
    if args.skip_verifiers and args.apply:
        parser.error("--skip-verifiers cannot be used with --apply")

    missing = [name for name in REQUIRED_FILES if not (ROOT / name).is_file()]
    if missing:
        print(f"AUTO RESUME: FAIL — missing required files: {missing}", file=sys.stderr)
        return 1
    try:
        state = load_json(STATE_PATH)
        for key in ["last_exp", "next_exp", "next_action", "bot_status", "multi_instrument_gate"]:
            if key not in state:
                raise ValueError(f"STATE.json missing {key}")
        json_errors = []
        for path in [STATE_PATH, *sorted((ROOT / "harness/data").glob("*.json"))]:
            try:
                load_json(path)
            except (ValueError, json.JSONDecodeError) as exc:
                json_errors.append({"file": str(path.relative_to(ROOT)), "error": str(exc)})
        links = memory_links()
        missing_memory = [link for link in links if not (ROOT / "memory" / link).is_file()]
        secret_hits, raw_artifacts = secret_and_raw_scan()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"AUTO RESUME: FAIL — {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    checks = [] if args.skip_verifiers else [dict(name=name, **run_command(command)) for name, command in VERIFIERS]
    passed = sum(check["returncode"] == 0 for check in checks)
    failed_checks = [check["name"] for check in checks if check["returncode"] != 0]
    status = "PASS" if not failed_checks and not json_errors and not missing_memory and not secret_hits and not raw_artifacts else "FAIL"
    if args.skip_verifiers:
        status = "FAIL" if json_errors or missing_memory or secret_hits or raw_artifacts else "REPORT_ONLY"
    report = {
        "schema_version": 1,
        "status": status,
        "generated_at": utc_now().isoformat(),
        "repo_root": str(ROOT),
        "branch": git_command("branch", "--show-current"),
        "head": git_command("rev-parse", "HEAD"),
        "state": {key: state.get(key) for key in ["last_exp", "next_exp", "last_round_commit", "next_action", "pending_user", "bot_status", "multi_instrument_gate"]},
        "pending_user": state.get("pending_user", ""),
        "bot_status": state.get("bot_status", "UNKNOWN"),
        "multi_instrument_gate": state.get("multi_instrument_gate", "UNKNOWN"),
        "rules_to_apply": RULE_FILES,
        "memory_logs": links,
        "latest_memory": links[-1] if links else "",
        "missing_memory": missing_memory,
        "json_errors": json_errors,
        "secret_hits": secret_hits,
        "raw_artifacts": raw_artifacts,
        "verification": {"status": status, "passed": passed, "total": len(checks), "checks": checks, "failed": failed_checks},
        "open_restore_items": open_restore_items(),
        "dirty_files": git_command("status", "--porcelain").splitlines(),
        "packet": {"json": "resume/latest.json", "human": "resume/latest.md"},
        "automatic_actions": ["scan required files", "parse state", "index memory logs", "run offline verifiers", "write resume packet", "emit complete packet to stdout", "update auto_resume metadata and memory"] ,
        "not_automatic": ["download raw market data", "execute trades", "deploy", "push or open PR without reviewed delivery", "wake a new sandbox", "modify agent/model instructions"],
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(human_report(report))
    if status == "FAIL":
        if json_errors:
            print(f"JSON errors: {json_errors}", file=sys.stderr)
        if missing_memory:
            print(f"Missing memory files: {missing_memory}", file=sys.stderr)
        if failed_checks:
            print(f"Failed verifiers: {failed_checks}", file=sys.stderr)
        if secret_hits:
            print(f"High-confidence secret hits: {secret_hits}", file=sys.stderr)
        if raw_artifacts:
            print(f"Raw artifacts found: {raw_artifacts}", file=sys.stderr)
        return 1
    if not args.apply:
        return 0

    memory_log = update_memory(report)
    report["auto_resume_memory"] = memory_log
    report["latest_memory"] = memory_log
    write_packet(report)
    state["auto_resume"] = {
        "last_scan_at": report["generated_at"],
        "report": report["packet"]["json"],
        "human_report": report["packet"]["human"],
        "verification": report["verification"]["status"],
        "checks_passed": report["verification"]["passed"],
        "checks_total": report["verification"]["total"],
        "next_exp": report["state"]["next_exp"],
        "memory_log": memory_log,
        "repo_state_applied": True,
        "rulebook_in_packet": True,
        "memory_index_in_packet": True,
    }
    STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Applied resume packet: {report['packet']['human']} and {report['packet']['json']}")
    print("--- COMPLETE AUTO-RESUME PACKET: apply the rulebook and continue the next action ---")
    print((REPORT_DIR / "latest.md").read_text(encoding="utf-8"))
    print("Review git status and deliver through the existing targeted PR; no automatic push was performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
