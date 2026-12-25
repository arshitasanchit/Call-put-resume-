# Automatic resume packet

`resume.py` is the repository's deterministic bootstrap. A new session starts with `RESUME.md`, runs:

```bash
python3 resume.py --apply
```

It uses only the Python standard library. It scans required rule/state files, parses `STATE.json` and `harness/data/*.json`, checks the memory index, scans for high-confidence secrets and prohibited raw artifacts, and runs the offline verification scripts. With `--apply`, it also prints the complete human packet to stdout, including the full `AGENTS.md` rulebook and memory index, so the command output itself is the A-to-Z resume context. It then writes:

- `resume/latest.json` — machine-readable report;
- `resume/latest.md` — human resume packet and exact next action;
- `STATE.json` → `auto_resume` — last successful scan metadata;
- `memory/YYYY-MM-DD/auto-resume.md` — dated durable memory entry;
- `memory/README.md` — memory index link.

The report is fail-closed: missing required files, invalid JSON, missing memory targets, failed verifiers, secret hits, or prohibited raw artifacts produce a failing status and no apply packet. `--skip-verifiers` is report-only and cannot be used with `--apply`.

This is a bootstrap/report, not an autonomous agent. It does **not** download raw market data, execute trades, deploy, or push/open a PR. The agent must read `AGENTS.md`, follow the repository rules, and use the normal reviewed git delivery workflow. A new sandbox still needs the session's normal repository/tool access; no script can wake a sandbox or bypass authentication.

Generated `resume/latest.*` files are a snapshot, not a replacement for the source state files. Re-run the bootstrap after milestones or resume-point changes and commit only intended files.

`.github/workflows/ci.yml` runs `python3 resume.py` in report mode on pull requests, then tests `python3 resume.py --apply` in a clean `git archive HEAD` copy under `$RUNNER_TEMP`. The main CI checkout is not rewritten; the portable copy is only a test sandbox. The workflow has no market-data downloads, package installs, trading or deployment steps.
