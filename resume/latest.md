# Auto resume packet

Generated (UTC): 2026-12-25T09:56:12.831439+00:00

## Start

From the repository root run `python3 resume.py --apply`, then read this file and `STATE.json`.
Follow `AGENTS.md`; the script does not download data, trade, deploy, or push.

## Current resume-point

- Branch/head: `vibe/rulebook-72a178` / `1e394636f0a4b5145305acf85407bf45e8397f9b`
- Next experiment: `causal-bhairava-signal-spec-and-execution-validation`
- Next action: Naya real-data causal gate complete: main 37/37 exact contracts raw replay match hua, causal range sequences 29/37. Continuous traded+cash scan: 43/43 dates loaded, 15,024 minutes evaluated, claimed entries 0/31 source-invariant passes and 6/37 unevaluable. Backup 28-row variant: exact entry-close coverage 13/28, 15/28 unmatched. Source main/backup common-date strike matches 4/27, peak 0/27, exit 0/27; nine main dates overlap cash/no-trade list. Decision: #9 100% WR / 0% DD / +980.3% ROI remains unverified and rejected as proof; bot NOT_READY_NOT_APPROVED; multi-instrument gate NOT_MET. Next: provide and verify causal post_surge/Omega/signal/exit/ratchet specification, warmup/lookback handling without lookahead, authorized fills/costs and independent replay; restore the 15 unmatched backup contracts if that variant is pursued. #8 still requires authorized ThetaData/P123 actual-symbol coverage. Validate minimum two genuinely different instruments, preferably four, with consistent OOS evidence before bot readiness. Naye sandbox/chat mein pehle RESUME.md padho; /tmp scratch par depend NAHI karna. Raw files external hain; data/causal_gate/ aur verify_causal_gate.py use karo.
- Bot status: `NOT_READY_NOT_APPROVED`
- Multi-instrument gate: `minimum_2_preferably_4_consistent_results_required; candidates_1_to_11_not_met`

## Verification

- Status: **PASS** (9/9)
  - `resume_bundle`: return code 0
  - `causal_gate`: return code 0
  - `original_results`: return code 0
  - `extended_results`: return code 0
  - `free_source_search`: return code 0
  - `addyfu`: return code 0
  - `ved`: return code 0
  - `all_constituents`: return code 0
  - `deep_otm_metrics`: return code 0

## Memory and rules

- Indexed memory logs: 27
- Latest memory log: `2026-12-25/auto-resume.md`
- Rules to apply: `AGENTS.md`, `STATE.json`, `STRATEGY_REGISTER.md`, `CHECKPOINT.md`, `RESTORE.md`, `JOURNEY.md`, `memory/README.md`

## Indexed memory logs

- `2026-12-24/addyfu-genuine-restoration.md`
- `2026-12-24/causal-bhairava-real-data-gate.md`
- `2026-12-24/common-rulebook.md`
- `2026-12-24/deep-otm-extended-verification.md`
- `2026-12-24/deep-otm-genuine-candidates.md`
- `2026-12-24/deep-otm-hf-chain-completion.md`
- `2026-12-24/deep-otm-kaggle-nifty-chunk.md`
- `2026-12-24/deep-otm-research.md`
- `2026-12-24/deep-otm-verification-8-9.md`
- `2026-12-24/deep-parallel-gap-search.md`
- `2026-12-24/expiry-condor-backtest.md`
- `2026-12-24/expiry-put-resume-bundle.md`
- `2026-12-24/free-source-search-8-9.md`
- `2026-12-24/multi-instrument-gate.md`
- `2026-12-24/new-sandbox-resume.md`
- `2026-12-24/options-lab-exact-backtest.md`
- `2026-12-24/pre-continue-rules-memory-audit.md`
- `2026-12-24/promotional-tech-stack-audit.md`
- `2026-12-24/psar-backtest.md`
- `2026-12-24/resume-session-rules-audit.md`
- `2026-12-24/strategy-register.md`
- `2026-12-24/tpmr-backtest.md`
- `2026-12-24/weekly-strangle-backtest.md`
- `2026-12-24/youtube-data-source-search.md`
- `2026-12-25/auto-resume.md`
- `2026-12-25/ci-monitor.md`
- `2026-12-25/ci-workflow.md`

## External input required

- Provide the causal Bhairava post_surge/Omega/signal/exit/ratchet specification, warmup/lookback rules and authorized execution/fill/cost evidence; if pursuing the backup variant, supply authorized coverage for its 15 unmatched contracts. #8 still requires authorized ThetaData/P123 actual-symbol coverage. No payment, signup, deployment or live trading without explicit approval.

## Open recovery items

- Raw NIFTY/EOD multi-GB datasets — OPEN — old repo me durable
- 2025 Dhan rolling data — PENDING-EXTERNAL
- /tmp scratch chunks/logs — OPEN — rebuildable
- Candidate #2 missing/incomplete expiry-day option sessions (12 dates listed in `backtest/expiry_condor/results/data_coverage.json`) — OPEN — external data required
- Candidate #2 HF zero-filled OI samples — OPEN — validation limitation
- Candidate #3 genuine NIFTY F1 futures after 2024-10-31 and original-lake intraday VIX — OPEN — external data required
- Candidate #4 actual futures margin, basis and rollover execution costs — OPEN — external data required
- Candidate #5 genuine F1 futures after 2024-10-31 and original-lake timestamp convention — OPEN — external data required
- Candidate #5 partial F1 sessions (nine listed in `backtest/psar/data/data_coverage.json`) and 15 coverage-qualified trades — OPEN — external data required
- Full-period genuine NSE deep-OTM option chains (strikes, expiry, lot multipliers, unit premiums, liquidity and costs) — OPEN — external data required
- Candidates #7/#10/#11 full-period chains, full IV-rank history and original-lake intraday VIX/futures — OPEN — bounded Q4 recovery imported; full-period external data required
- Bhairava causal signal/exit specification, early-warmup handling, fills and costs — OPEN — 37-session source diagnostics imported; causal/execution validation required
- Bhairava causal full-session replay and execution evidence — OPEN — bounded diagnostics imported; causal/execution validation required
- Bhairava backup 28-row variant and continuous all-session causal replay — OPEN — 13/28 bounded diagnostic imported; full causal validation required
- YouTube/broker expired-data APIs (Upstox Plus/Dhan) — OPEN — paid/account-gated
- p123 full ThetaData coverage beyond the included offline cache — OPEN — external data required

## Delivery

Review `git status`, stage only intended files, and use the existing targeted PR workflow. Do not commit raw market data or secrets.
