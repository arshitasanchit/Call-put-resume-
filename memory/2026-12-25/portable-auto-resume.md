# Portable one-command auto resume — 2026-12-25

## User requirement

Har naye sandbox mein sirf ek resume command se A-to-Z state, rules, memory aur tasks auto-apply/load hone chahiye, aur usi repo se agle naye sandbox mein bhi same command portable rahe. Chat copy-paste ya purane sandbox ke manual setup par dependency NAHI.

## Implementation

- Naya sandbox repo absent ho to `RESUME.md` ka single clone + PR checkout + apply one-liner use karega; existing clone par sirf `python3 resume.py --apply` chahiye.
- `python3 resume.py --apply` ab complete human packet stdout mein bhi print karta hai: full `AGENTS.md` rulebook, memory index, exact next action, pending external input, verification aur open recovery items.
- `resume/latest.md` durable copy banti hai; `resume/latest.json`, `STATE.json.auto_resume` aur append-only dated memory update hote hain.
- `STATE.json.auto_resume` mein `repo_state_applied`, `rulebook_in_packet` aur `memory_index_in_packet` flags record hote hain.
- `.github/workflows/ci.yml` main report-mode verification ke alawa clean `git archive HEAD` copy mein `python3 resume.py --apply` test karta hai.
- `RESUME.md`, `AGENTS.md`, `resume/README.md`, `CHECKPOINT.md` aur `verify_resume_bundle.py` updated hain.

## Verification

- Local apply output packet validation: **PASS** (rulebook, memory index, external input sections present).
- Clean no-`.git` portable copy par `python3 resume.py --apply`: **PASS**.
- Offline verifiers: **9/9 PASS**; causal-gate and resume-bundle verifiers **PASS**.
- Secret/raw-artifact scans clean; `git diff --check` **PASS**.

## Boundary

Ye repo-based bootstrap hai. Ye agent/model ki internal instructions ko directly modify nahi kar sakta, naya sandbox khud wake nahi kar sakta, aur normal reviewed delivery ke bina push nahi karta. Agent ko command output ke rulebook apply karke next action continue karna hai. Raw data download, trading, deployment aur live trading abhi bhi forbidden/not approved hain; #9/#8 status unchanged.

## Delivery and CI proof

- Substantive commit: `57a5cbdb16f31b6155ab271349967090ef2f4436`.
- CI run `51767468993` → **success**; `Verify automatic resume bundle`, `Test portable one-command apply`, aur `Check patch whitespace` sab pass (7s).
- Run: https://github.com/arshitasanchit/Call-put-resume-/actions/runs/51767468993
- Metadata commit `6e44134a95c33898480e904d62e76a3716529185` records the exact `last_round_commit`.
- Final CI run `51767548608` → **success**; all steps including `Test portable one-command apply` passed (7s).
- Final run: https://github.com/arshitasanchit/Call-put-resume-/actions/runs/51767548608
