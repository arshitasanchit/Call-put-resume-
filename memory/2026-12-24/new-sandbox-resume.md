# New-sandbox resume bundle (2026-12-24)

## User request

User ne kaha ki usable work, rules aur memory ko naye chat/sandbox ke liye update kiya jaye, taaki resume karte waqt kuch miss ya gayab na ho. Saare durable artifacts repo mein store karne hain; ephemeral scratch par depend NAHI karna.

## What was stored

- Root `RESUME.md`: clone/checkout, read order, current snapshot, offline verifiers, raw restore commands, rules aur delivery steps.
- `backtest/deep_otm/verification_8_9/scripts/restore_addyfu_minute.py`: digest-verified monthly addyfu restore with bounded workers, cache, byte cap aur failure ledger.
- `backtest/deep_otm/verification_8_9/scripts/restore_mvignesh_top10.py`: targeted Top-10 mirror restore with computed hashes.
- `backtest/deep_otm/verification_8_9/scripts/search_deep_gaps.py`: reproducible bounded public metadata search.
- `data/deep_parallel_search_results.json` + `data/deep_parallel_search_manifest.json`: sanitized 50-task metadata results, no market rows or credentials.
- `scripts/verify_resume_bundle.py`: one-command durable bundle verification.
- Updated `STATE.json`, `README.md`, `RESTORE.md`, `CHECKPOINT.md`, `JOURNEY.md`, `STRATEGY_REGISTER.md` and `memory/README.md` to point to the resume guide.

## Current resume-point

- Draft PR #1: https://github.com/arshitasanchit/Call-put-resume-/pull/1 ; branch `vibe/rulebook-72a178`.
- #9 exact option-contract diagnostic coverage **37/37**, causal **29/37**, official NSE high/low/lot checks **8/8** with lot **65**.
- Combined constituent source files cover **37/37 claimed sessions at file level**; **32 sessions evaluated**, **2026-09-28 partial**, five early warmup failures (**2026-02-23, 04-20, 06-29, 10-12, 10-19**), **17 shift failures**.
- Evaluated source-invariant diagnostic passes **0 shifts at −1/raw/+1**. #9 100% WR remains unverified/rejected as proof; #8 remains unverified; bot `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`.

## Raw-data policy

Raw multi-GB archives and raw 1-minute CSV/parquet files remain external. `/tmp` and old sandbox scratch paths are not resume dependencies. New sandbox must use the committed manifests and restore scripts to fetch only targeted files with hash verification. No raw market-data rows or credentials are committed.

## Verification and next action

Run `python3 backtest/deep_otm/verification_8_9/scripts/verify_resume_bundle.py --stage` first, then the individual verifiers listed in `RESUME.md`.

Next: causal `post_surge`/signal/exit/ratchet specification, warmup/lookback rules without lookahead, fills/costs and independent replay; #8 authorized ThetaData/P123 actual-symbol coverage; minimum two (preferably four) instruments with OOS evidence before bot readiness.

Substantive delivery commit: `933572d1a21b8f03f79d052819cf764ff6976db0`; exact resume metadata update follows.
