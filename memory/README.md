# memory — DURABLE SESSION LOGS

Har cheez jo hum kar rahe hain, yahan log hoti hai taaki naya session chat se nahi repo se resume kar sake.

## Index

| Date | Log | Cover |
|---|---|---|
| 2026-12-24 | [expiry-put-resume-bundle.md](2026-12-24/expiry-put-resume-bundle.md) | Chats, backtest, results, resume bundle, PR #17 |
| 2026-12-24 | [common-rulebook.md](2026-12-24/common-rulebook.md) | AGENTS.md rulebook, STATE.json, storage layers, memory rule |
| 2026-12-24 | [options-lab-exact-backtest.md](2026-12-24/options-lab-exact-backtest.md) | Candidate #1 exact backtest 2017–2026, data coverage, aggregate and holdout |
| 2026-12-24 | [expiry-condor-backtest.md](2026-12-24/expiry-condor-backtest.md) | Candidate #2 independent condor backtest, raw/filled OI variants, common-date comparison and data gaps |
| 2026-12-24 | [weekly-strangle-backtest.md](2026-12-24/weekly-strangle-backtest.md) | Candidate #3 bounded independent strangle backtest, year-wise results, source-data limitations and resume point |
| 2026-12-24 | [tpmr-backtest.md](2026-12-24/tpmr-backtest.md) | Candidate #4 TPMR source-code rerun, exact 153-trade reproduction, data cutoff validation and rupee risk analysis |
| 2026-12-24 | [psar-backtest.md](2026-12-24/psar-backtest.md) | Candidate #5 PSAR bounded available-bar rerun, NSE-verified roll calendar, timestamp sensitivity and partial-session ledger |
| 2026-12-24 | [strategy-register.md](2026-12-24/strategy-register.md) | Central register for all five strategies, tests, coverage, results, capital and ongoing registration rule |
| 2026-12-24 | [multi-instrument-gate.md](2026-12-24/multi-instrument-gate.md) | Minimum two instruments, preferably four, consistent cross-instrument results, stock-options eligibility, small-capital calculations and bot-ready gate |
| 2026-12-24 | [deep-otm-research.md](2026-12-24/deep-otm-research.md) | Deep-OTM research screen, candidates #6–#11, recomputed logs, offline cached rerun, claim audit, rejected sources and next evidence gate |
| 2026-12-24 | [deep-otm-kaggle-nifty-chunk.md](2026-12-24/deep-otm-kaggle-nifty-chunk.md) | Candidate #6 bounded unchanged-source genuine NIFTY chunk, four variants, exact original match, official verification, timestamp sensitivity and resume point |
| 2026-12-24 | [deep-otm-genuine-candidates.md](2026-12-24/deep-otm-genuine-candidates.md) | Candidates #7/#10/#11 bounded Q4 genuine NIFTY diagnostics, raw/F1+1 and fixed/official-lot results, original comparisons, coverage limits and #8/#9 data blockers |
| 2026-12-24 | [deep-otm-hf-chain-completion.md](2026-12-24/deep-otm-hf-chain-completion.md) | HF multi-expiry chain recovery, #11 exact Q4 reproduction, #10 coverage-limited variants, #8/#9 blockers and original-lake data finding |
| 2026-12-24 | [promotional-tech-stack-audit.md](2026-12-24/promotional-tech-stack-audit.md) | Official-doc verification of OpenCode, GitHub, Neon, Cloudflare, PostHog, Dodo Pay and domain claims; limits and marketing overstatements |
| 2026-12-24 | [deep-otm-verification-8-9.md](2026-12-24/deep-otm-verification-8-9.md) | #8 p123 parser/cache reconciliation and #9 Bhairava bounded Upstox 1m diagnostics, exact coverage, inconsistencies, verification and remaining data gates |
| 2026-12-24 | [deep-otm-extended-verification.md](2026-12-24/deep-otm-extended-verification.md) | Extended #9 exact-contract coverage (29/37), second public parquet source (feed provenance not independently documented), four-session constituent pre-entry diagnostics, #8 focused actual-symbol search and remaining proof gates |
| 2026-12-24 | [free-source-search-8-9.md](2026-12-24/free-source-search-8-9.md) | Free public raw-tick/YouTube source search for #8/#9, exact target metadata, bounded entry probes, lot/provenance caveats and remaining validation gates |
| 2026-12-24 | [youtube-data-source-search.md](2026-12-24/youtube-data-source-search.md) | YouTube NIFTY options data sources: free NSE EOD/limited samples versus Upstox Plus and Dhan account/paid-plan routes, official documentation checks and resume gates |
| 2026-12-24 | [addyfu-genuine-restoration.md](2026-12-24/addyfu-genuine-restoration.md) | Public addyfu 1-minute restoration for #9: 7 new exact contracts, 36/37 combined coverage, official NSE high/low/lot verification and remaining Nov 16 gate |
| 2026-12-24 | [deep-parallel-gap-search.md](2026-12-24/deep-parallel-gap-search.md) | Bounded 20-worker/50-chunk public metadata search for remaining #8/#9 data gaps; explicit timeouts and fail-closed validation gates |
| 2026-12-24 | [new-sandbox-resume.md](2026-12-24/new-sandbox-resume.md) | New-sandbox resume guide, restore scripts, sanitized search evidence, raw-data recovery policy and exact next actions |
| 2026-12-24 | [resume-session-rules-audit.md](2026-12-24/resume-session-rules-audit.md) | Naye session ka repo-se resume aur AGENTS.md rules compliance audit (saare checks PASS) |
| 2026-12-24 | [pre-continue-rules-memory-audit.md](2026-12-24/pre-continue-rules-memory-audit.md) | Pre-continue AGENTS.md rules, memory durability aur existing-settings audit |
| 2026-12-24 | [causal-bhairava-real-data-gate.md](2026-12-24/causal-bhairava-real-data-gate.md) | Real-data 37-contract replay, 43-date continuous constituent scan, backup 28-variant coverage and source-ledger reconciliation; #9 remains unverified |
| 2026-12-25 | [closest-to-100-study.md](2026-12-25/closest-to-100-study.md) | TradeEasyWithMe #1 study list, Excel recomputation, failed verification, EOD 2015–2026 coverage and official NSE crosscheck |
| 2026-12-25 | [auto-resume.md](2026-12-25/auto-resume.md) | Automatic repo scan, verification, resume packet and memory update |
| 2026-12-25 | [ci-monitor.md](2026-12-25/ci-monitor.md) | PR #1 CI monitoring result: no Actions workflows, runs or checks configured |
| 2026-12-25 | [ci-workflow.md](2026-12-25/ci-workflow.md) | User-approved basic GitHub Actions CI workflow and offline bootstrap verification |
| 2026-12-25 | [portable-auto-resume.md](2026-12-25/portable-auto-resume.md) | Self-contained one-command apply output, clean no-.git portability test and CI archive test |
| 2026-12-26 | [reference-verification-ranking.md](2026-12-26/reference-verification-ranking.md) | Reference-link verification, independent raw-data replays, original-rule replay expansion and risk-adjusted candidate ranking for resume |
| 2026-12-26 | [auto-resume.md](2026-12-26/auto-resume.md) | Automatic repo scan, verification, resume packet and memory update |

## Rule

- **Har chat message process hote hi current memory log + is index update karo.**
- **Active work ke during bhi approx 1 minute ke short interval par update karo.**
- Resume-point change par `STATE.json`, `CHECKPOINT.md`, `RESTORE.md` bhi saath update karo.
- Har milestone/session-end par turant repo commit/push/PR update; session end chahe adhoora ho to `[mid-round] WIP`.
- Naye session ke liye `memory/YYYY-MM-DD/<slug>.md` banao aur is index me link add karo.
