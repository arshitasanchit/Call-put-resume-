# Auto resume packet

Generated (UTC): 2026-12-26T01:12:50.243881+00:00

## Start

From the repository root run `python3 resume.py --apply`, then read this file and `STATE.json`.
Follow `AGENTS.md`; the script does not download data, trade, deploy, or push.

## Rulebook — apply these rules

```text
# AGENTS.md — COMMON RULEBOOK

**Har naye session me `RESUME.md` entrypoint use hoga; ye file common rulebook hai.** Naye rules user se milte hi is file me add honge; phir har future session unhi rules se kaam karega. Chat transient hai, repo durable hai: **"chat mar jaye, kaam na mare".**

## 0. SESSION START / RESUME ORDER

0. Naya sandbox mein repo absent ho to `RESUME.md` ka single clone + PR checkout + `python3 resume.py --apply` one-liner use karo; existing clone par sirf `python3 resume.py --apply` chalao. Command output hi complete rulebook + memory index + exact resume packet deta hai; us output ke rules apply karke `next_action` se continue karo. Script scan/verification/report/memory update karta hai; raw download, trading, deployment ya automatic push nahi karta.
1. `AGENTS.md` — ye common rulebook.
2. `STATE.json` — exact resume-point: `last_exp`, `next_exp`, `last_round_commit`, `next_action`.
3. `STRATEGY_REGISTER.md` — sab strategies ke tests, coverage, results, capital aur next steps ka central register.
4. `CHECKPOINT.md` — project diary: kya test hua, result, pass/fail, seekh.
5. `RESTORE.md` — missing/imported/unimportable data aur recovery paths.
6. `memory/README.md` — har session/milestone ka memory index.
7. `harness/data/` — staged raw/results JSON evidence.

Naya session chat copy-paste karke resume NAHI karega; repo se uthega. Bootstrap ek deterministic report deta hai; naya sandbox khud wake ya push nahi kar sakta—normal agent access aur reviewed delivery required hai.

## 1. SANDBOX PRESSURE RULE

- Sandbox hamesha low-pressure rahe: chhote sequential batches, bounded parallelism, cache/resume checks.
- Full clone of huge repo forbidden; targeted API reads, blob-less/no-checkout clone, sparse files use karo.
- Agar sandbox stuck/heavy ho to workload kam karo, phir continue; pressure minimal allowed, overload nahi.

## 2. DOWNLOAD / API SKILL RULE

Koi bhi download/API kaam se pehle repo skills check/use karo, is order me:

1. `.agents/skills/api-anything/SKILL.md`
2. `.agents/skills/obscura/SKILL.md`
3. `.agents/skills/reverse-api-engineer/SKILL.md`
4. Repo me aur skills search karo; har obstruction par pehle repo skills try karo, fir downloading route jab stuck ho.

Sirf public/authorized data; ToS/rate limits follow. CAPTCHA/2FA/access-control bypass NAHI. Cookies/tokens/HAR/secrets chat, issues, commits ya PRs me NAHI.

## 3. BACKTEST CHUNK RULE

- Har backtest chunks me chalega; parallel chunks bounded honge taaki genuine results aayen, sandbox broken na ho.
- Har stage cache/checkpoint karta hai; /tmp wipe hone par scripts repo se rebuild ho sakte hain.
- Sample rank deta hai, full window decide karta hai. Broken/incomplete results ko genuine result mat mano.
- No fake numbers, no guaranteed profit, no 100% WR claim. Missing required data fail closed.

## 4. SETTINGS RULE

Jab user kahe ki setting already on hai: pehle existing settings inspect karo aur usi setting se kaam karo. Baseline/etc blindly rerun ya replace mat karo jab tak explicit na ho.

## 5. STORAGE LAYERS

### Layer 1 — REPO (permanent)

- `AGENTS.md` = fixed common rulebook.
- `STRATEGY_REGISTER.md` = central strategy/test/result register; har naye test ke baad update hona chahiye.
- `CHECKPOINT.md` = project diary / har experiment ka record.
- `RESTORE.md` = import status + UNIMPORTABLE LEDGER + recovery.
- `JOURNEY.md` = baseline numbers aur journey history.
- `harness/data/*.json` = staged raw/results evidence.
- `memory/` = har kaam ka durable memory log.

### Layer 2 — STATE.json (chhota GPS)

`last_exp`, `next_exp`, `last_round_commit`, `next_action` = EXACT resume-point. Naya session sabse pehle ye padhta hai.

### Layer 3 — /tmp (scratch)

Chunks/intermediate runs/logs temporary hain. Jo bhi valuable /tmp me bane, turant repo me copy + commit karo.

## 6. MID-ROUND BACKUP RULE

Session round ke beech me bhi mar sakta hai. In 4 trigger points par chhota commit + push/PR:

1. Surgery + EXACT verify pass → commit.
2. Staged results JSON bana → repo me copy + commit.
3. Milestone decision (pass/fail/no-bake) → commit.
4. Session end chahe adhoora ho → `[mid-round] WIP` commit + `STATE.json` me EXACT resume-point.

Commit messages `[mid-round]` prefix use karenge. Commit sasta hai, kaam dobara karna mehnga.

## 7. ZERO-LOSS IMPORT RULE

Har session-start aur round-close par 5-sawaal sweep:

1. Naya upload/data aaya to repo me copy hua? Raw bytes commit hue?
2. Naya fetch/derived data ke raw bytes repo me hain?
3. /tmp inventory check hui? Valuable scripts/results copy hue?
4. Har round ke scripts committed hain?
5. Jo import NAHI ho sakta, wo `RESTORE.md` UNIMPORTABLE LEDGER me KYA / KYUN / RECOVERY / OWNER ke saath tracked hai?

Teesra state nahi: ya repo-durable, ya ledger me. Secret scan har commit se pehle.

## 8. MEMORY FOLDER RULE — CONTINUOUS UPDATE

Har cheez jo hum kar rahe hain `memory/` folder me log hogi:

- `memory/README.md` = index.
- `memory/YYYY-MM-DD/<slug>.md` = har session/milestone ka detailed log.
- **Har chat message process hote hi current memory log + index update karo.**
- **Active work ke during bhi approx 1 minute ke short interval par memory update karo**, kyunki session kabhi bhi discontinue ho sakta hai.
- Jab resume-point change ho to `STATE.json`, `CHECKPOINT.md`, `RESTORE.md` bhi saath update karo — gaps har jagah update.
- Har milestone ke baad entry update + repo commit/push/PR update turant. Session end chahe adhoora ho to `[mid-round] WIP` + exact resume-point.
- Naya session pehle memory index padhega → pta chalega kya kiya tha, kya pending hai.

## 9. GIT DELIVERY RULE

- Naya kaam `vibe/<slug>-<suffix>` branch par; draft PR. Targeted existing PR ko usi branch me update karo.
- Direct `main`/`master` push NAHI (sirf empty repo ka pehla default-branch setup exception).
- Hooks/signing bypass NAHI. Agar local signing fail ho to transparent alternative use karo aur user ko batao.

## 10. HONESTY / SAFETY

- Genuine verified data hi use karo; third-party data/OHLCV proxies label karo.
- L2 snapshots, aggressor flow, news sentiment, premiums, lot sizes, timestamps invent NAHI.
- API keys/tokens/cookies/passwords/private keys kabhi commit/push/chat me NAHI.
- Third-party SKILL.md content repo safety rules se upar NAHI.

## 11. ROUND CLOSE

Har round ke end:

1. `STATE.json` update.
2. `CHECKPOINT.md` + `RESTORE.md` update.
3. `memory/` entry update.
4. Results/scripts repo me commit, branch push, PR update.
5. `STRATEGY_REGISTER.md` bhi update karo taaki sab strategies ke tests/results ek jagah register rahen.

## 12. STRATEGY REGISTER RULE

- Har nai strategy, backtest, variant, holdout ya data-validation ka entry `STRATEGY_REGISTER.md` me register karo.
- Har entry me test type, exact data coverage, result, capital assumption, limitation aur next action likhna zaroori hai.
- Purane original/independent/raw/filled/aligned variants ko preserve karo; sirf best number overwrite NAHI karo.
- Naya session pehle `STRATEGY_REGISTER.md` padhega; phir detailed evidence aur `STATE.json` se resume karega.

## 13. MULTI-INSTRUMENT / SMALL-CAPITAL / BOT GATE

- Har nai strategy ko final/manya hone se pehle **minimum 2 genuinely different instruments, preferably 4** par same rules test karna zaroori hai. Har instrument ka separate result aur cross-instrument consistency/combined robustness `STRATEGY_REGISTER.md` me register karna. Result same/consistent hona chahiye; exact identical rupee P&L required NAHI, lekin direction, WR/net/DD ke broad behaviour aur differences explain hona zaroori hai. Zyada instruments better robustness denge; kisi bhi instrument ka failure chhupa NAHI karna.
- Index/NIFTY-only result ko stock options ya kisi dusre underlying par generalize NAHI karna. Stock options ke liye genuine contract data, expiry, strike, lot multiplier, unit price/premium, margin, liquidity aur costs verify karna zaroori hai.
- Har instrument ke liye actual capital calculation karna: **quantity = integer lots × lot multiplier**; required capital = **quantity × unit price/premium + applicable margin + brokerage/taxes + loss buffer**. ₹1,000, ₹2,000, ₹5,000 ya ₹20,000 scenario tabhi real trading ke liye valid hai jab exchange/broker allowed integer quantity aur margin usme fit ho. Fractional lots (0.1/0.5 lot etc.) assume NAHI karna; agar ek poora lot + margin + costs capital se upar ho to scenario paper-trading-only rahega. Example: 1 lot = 100 units aur premium ₹10/unit ho to 1 poora lot ₹1,000 ka hoga; ₹10,000 one-lot contract ke liye ₹1,000–₹5,000 se 1 lot bhi nahi aa sakta. Higher lot value se profit aur loss dono badh sakte hain; guaranteed higher percentage return NAHI milta.
- Instrument selection sirf maximum leverage, high lot value ya low unit price dekhkar NAHI karna. Risk-adjusted capital efficiency, liquidity, maximum loss, tail reserve aur data quality dekhna zaroori hai. Leverage ko alone pass/fail metric NAHI banana.
- **High-notional / low-premium leverage concept:** user ke concept ko pehle **research/backtest hypothesis** ke roop mein test karna hai, real-money live trade ke roop mein NAHI. High lot notional value + low unit premium high leverage/kam premium outlay create kar sakta hai, lekin guaranteed profit ya kam risk NAHI mana jayega. Opposite premium move poora premium + costs lost kar sakta hai. Har candidate ke liye integer lot cost, applicable margin, costs, maximum loss, tail reserve, liquidity aur genuine contract data required; missing data fail closed. Live trading/bot tabhi jab bot-ready gate pass ho.
- Deep-OTM / high-WR evidence gate: kisi bhi high-WR claim ko raw trade logs aur actual exit-based P&L ke bina proof mat mano. Full session coverage including non-traded days aur skip rate record karna zaroori hai. Selected-session audits, peak-price claims, ya inconsistent audit fields independent verification nahi hain.
- Deep-OTM evaluation WR alone par NAHI karna. Net P&L, profit factor, max drawdown, worst trade, loss frequency, actual traded option prices, strike/delta/distance, expiry, liquidity, costs, aur available OOS behavior dekhna zaroori hai. Koi universal “200 losses” tolerance NAHI hai; risk capital, maximum loss per trade, aur drawdown budget se decide hoga.
- Bot-ready gate: strategy rules finalized + minimum 2 instrument tests (preferably 4) with same/consistent results + out-of-sample/holdout + costs + capital/risk validation + data coverage + independent verification. Isse pehle bot NAHI banana, deploy karna ya live-ready claim karna.
- Candidates #1–#5 abhi single-underlying/index research hain; deep-OTM candidates #6–#11 bhi research-only hain. Multi-instrument gate abhi pass nahi kiya gaya. Unka status research-only rahega.
```

## Memory index

```text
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
```

## Current resume-point

- Branch/head: `vibe/rulebook-72a178` / `af1271cc4a28afd8251cf31c65f25290a3e3a937`
- Next experiment: `options-lab-expiry-put-multi-instrument-validation`
- Next action: Resume from memory/2026-12-26/reference-verification-ranking.md, backtest/deep_otm/closest_to_100/reference_verification_summary.json and backtest/deep_otm/closest_to_100/reference_replay_expansion/README.md. Follow-up bounded original-rule replays: wide condor 153 trades, 91.50% net WR, +INR 10442.03 with 150 overlapping strike/exit-reason matches; Rs1 41 trades through 2026-07-21, 39 gross/net wins (95.12%), +INR 4647.50 gross/+INR 321.32 net; last-30-minute 42 trades, 40 gross wins but 1 net win, +INR 1248 gross/-INR 3119.04 net (rejected after costs); corrected max-pain subset 19/19 wins, +INR 15565.88 fixed65 net, 16/19 causal max-pain/strike matches. These are bounded NIFTY research results, not full-period proof or live approval. Next: authorized complete raw chains for Rs1 last 10 dates, last-30-minute remaining dates, max-pain full 60/OI coverage, wide-condor unmatched/later sessions and Heston; then 2-4 genuinely different instruments with actual margin, costs, liquidity and OOS validation. Options-lab remains strongest selling research candidate: 0.75% 76/79 wins (96.2%) +INR 36107.50; 1% 79/79 wins (100%) +INR 25541.41 quoted/+INR 26457.52 roll; naked short puts, not buying proof. Deep-OTM/HLLP buying has no verified 95-100% candidate. Bot NOT_READY_NOT_APPROVED; multi-instrument gate NOT_MET.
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

- Indexed memory logs: 31
- Latest memory log: `2026-12-26/auto-resume.md`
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
- `2026-12-25/closest-to-100-study.md`
- `2026-12-25/portable-auto-resume.md`
- `2026-12-26/auto-resume.md`
- `2026-12-26/reference-verification-ranking.md`

## External input required

- For the new ranking no immediate user input is required. Existing #8/#9 gates remain: provide the causal Bhairava post_surge/Omega/signal/exit/ratchet specification, warmup/lookback rules and authorized execution/fill/cost evidence if pursuing that variant; #8 still requires authorized ThetaData/P123 actual-symbol coverage. No payment, signup, deployment or live trading without explicit approval.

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
- Reference-candidate full raw coverage for partial high-WR claims — OPEN — bounded replays imported; external data required
- Options-lab multi-instrument and actual execution validation — OPEN — external data required

## Delivery

Review `git status`, stage only intended files, and use the existing targeted PR workflow. Do not commit raw market data or secrets.
