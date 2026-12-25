# Basic CI workflow — 2026-12-25

## User decision

User ne recommended basic CI workflow add karne ki approval di. Naya sandbox auto-resume requirement bhi repeat ki: repo-based single entrypoint, automatic scan, rules/memory/tasks aur exact resume-point durable rahe; chat copy-paste dependency na rahe.

## What changed

- Added `.github/workflows/ci.yml` with `pull_request` and `workflow_dispatch` triggers, read-only contents permission, Python 3.12 setup, `python3 resume.py`, and `git diff --check`.
- CI uses report mode, not `resume.py --apply`; it does not rewrite state/memory, download raw market data, trade, deploy, or push.
- `RESUME.md`, `resume/README.md`, `CHECKPOINT.md`, and `verify_resume_bundle.py` now document/verify the workflow and bootstrap relationship.

## Verification

- Local `python3 resume.py` → **PASS, 9/9 offline checks**.
- Workflow static checks → **PASS**.
- `git diff --check` → **PASS**.
- No secrets or prohibited raw artifacts detected by the bootstrap scan.

## Resume limitation

The repository bootstrap is deterministic and durable, but it cannot autonomously wake a new sandbox or push without the agent's normal access and reviewed delivery workflow. #9/#8 validation status and `NOT_READY_NOT_APPROVED` bot status are unchanged.
