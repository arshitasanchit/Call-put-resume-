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

## Delivery and CI result

- Substantive commit: `6e3e79bd7153a783c9df7f53755e8912b926e4d7`.
- GitHub Actions run `51766565662` (`pull_request`) → **success**, check `verify/pass` in 5s.
- Run: https://github.com/arshitasanchit/Call-put-resume-/actions/runs/51766565662
- Metadata commit `7e5bb9e63a00d5823c36bf2da1a1ca39979b3931` records the exact `last_round_commit`.
- Follow-up CI run `51766634629` → **success**, check `verify/pass` in 6s.
- Follow-up run: https://github.com/arshitasanchit/Call-put-resume-/actions/runs/51766634629
