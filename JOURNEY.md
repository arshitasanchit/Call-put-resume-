# JOURNEY.md — BASELINE NUMBERS + JOURNEY

Central strategy/test register: `STRATEGY_REGISTER.md`.

## Historical Bot-1 reference (purani repo se)

- **22t +5,731.07 / 77.3% / −17.19**
- **10y reference +9,093.68**
- **Bakes: 38**

Ye numbers historical bot-1 reference hain, expiry-put backtest baseline NAHI. Purani detailed history: `arshitasanchit/-tradebot-call-put` ke `JOURNEY.md` / `CHECKPOINT.md`.

## Current expiry-put baseline (2020–2024, zero costs)

- **249 trades, 228 wins / 21 losses, 91.57% WR**
- **Net +₹47,286.25**
- **Max drawdown ₹13,390 (chronological)**
- **Worst trade −₹11,402.50**

Position sizing reference:

- 0.50× → net **+₹23,643.13**, max DD **₹6,695**
- 0.25× → net **+₹11,821.56**, max DD **₹3,347.50**

Full tables: `backtest/RESULTS.md`. Session evidence: `memory/2026-12-24/expiry-put-resume-bundle.md`.

## Options-lab exact backtest (2026-12-24)

- **2020–2026 rupee: 335 trades, 92.54% WR, net +₹83,709.49, max DD ₹17,298.38**.
- **2017–2026 index points: 369 trades, 92.95% WR, net +1,607.87 points**.
- Last-30 rupee holdout: **86.67% WR, net +₹5,366.92**; 2022 net negative aur 2026 holdout degraded = regime-dependent.
- Detailed results: `backtest/options_lab/RESULTS.md`.

## Candidate #2 expiry-morning-range-condor (2026-12-24)

- Original log: **107 trades, 81.31% WR, net +₹30,725.91, max DD ₹7,570.49**.
- Independent HF-OI-forward-filled covered result: **96 trades, 81.25% WR, net +₹28,431.88, max DD ₹7,578.92**.
- Common 95 dates: **82.11% WR** on both sides; independent **+₹29,124.14** versus original **+₹28,911.38**.
- Raw-OI sensitivity: **69 trades, 79.71% WR, +₹16,872.41**. Missing/incomplete sessions and HF OI cleaning prevent a claim of exact full-period reproduction or live edge.
- Detailed results and data gaps: `backtest/expiry_condor/RESULTS.md` and `backtest/expiry_condor/results/data_coverage.json`.

## Candidate #3 weekly-atr-band-strangle (2026-12-24)

- Independent bounded rerun (2021-10-01 through 2024-10-31): **159 trades, 82.39% WR, net +₹42,358.38, max DD ₹4,107.50**.
- Year-wise net: 2021 +₹2,793.00; 2022 +₹18,075.70; 2023 +₹8,251.78; 2024 through October +₹13,237.90.
- Original full log: **241 trades, 80.91% WR, +₹39,348.16, max DD ₹29,102.44**. Common 156 dates: both 82.69% WR; independent +₹41,839.77 versus original +₹36,893.69.
- Full period through 2026-09-30 is not claimed because genuine F1 futures after 2024-10-31 are missing. Independent daily VIX and HF chain differences are disclosed; no live edge is claimed.
- Detailed results: `backtest/weekly_strangle/RESULTS.md`; staged evidence: `harness/data/weekly_strangle_comparison.json`.

## Candidate #4 Nifty-Algo-Engine TPMR (2026-12-24)

- Exact source-code rerun on **888,302 verified public NIFTY bars** through the 2026-11-06 research cutoff: **153 trades, 111/42, 72.5% WR, +6,059.7 points, PF 1.57**.
- Compact rerun trade log and summary JSON are byte-identical to the original; in-sample 2017–2022 70.7% WR / PF 1.51, out-of-sample 2023+ 75.4% / PF 1.62.
- At 65 units: **+₹393,882.32 per lot**, max DD **₹125,560.32**, worst trade **−₹72,803.92**. Source risk guidance: at least ~**₹2.51 lakh per lot** plus actual margin/buffer.
- Year-wise rupee table and cutoff validation: `backtest/tpmr/RESULTS.md`; staged evidence: `harness/data/tpmr_comparison.json`.
- Futures basis/rollover and actual exchange/broker margin are not modelled; exact reproduction is not live-trading proof.

## Candidate #5 PSAR always-in futures (2026-12-24)

- Bounded available-bar source-code rerun (2021-10-01 through 2024-10-31): **835 trades, 328 wins / 507 losses, 39.2814% WR, net +₹246,233.09, max DD ₹304,357.55**.
- Original bounded subset: **835 trades, 39.4012% WR, +₹252,316.05, max DD ₹301,325.44**. Primary difference: **−₹6,082.96**; 720/835 exact trade-key matches and 758/835 timestamp/side matches.
- Year-wise primary net: 2021 +₹128,854.29; 2022 −₹130,013.04; 2023 +₹156,585.61; 2024 through October +₹90,806.23.
- Raw no-shift sensitivity: **833 trades, 39.1357% WR, +₹172,763.89, max DD ₹331,177.20**. Timestamp convention materially affects the result.
- Nine F1 and fourteen spot sessions are partial/non-standard; 15 primary trades touch partial F1 sessions. Full period through 2026-09-30 remains blocked on genuine F1 data after 2024-10-31; no live edge is claimed.
- Instrument/capital: one fixed 65-unit NIFTY near-month futures lot. Observed margin estimates ₹118,942–₹205,209; 2× max DD risk reference **₹608,715.10 per lot** plus actual margin/buffer. ₹5,000–₹15,000 cannot trade one lot.
- Detailed results: `backtest/psar/RESULTS.md`; staged evidence: `harness/data/psar_comparison.json`; memory: `memory/2026-12-24/psar-backtest.md`.

## Deep-OTM leveraged option buying research screen (2026-12-24)

- Searched and inspected GitHub/web sources for deep-OTM and low-premium option buying; recomputed four NIFTY original trade logs and ran p123 unchanged source offline against its cache twice with identical output hashes.
- **No verified high-WR deep-OTM buying candidate was found.** #6 expiry-lottery: 108 trades, 16.6667% WR, −₹30,974.29. #7 writer-flow: 1,320 trades, 38.6364% WR, +₹8,376.53 but max DD ₹218,965.23 and deep-OTM classification unproven. #8 p123: 155 executed / 324 skipped, 37.4194% WR, −$14,435.00. #9 Bhairava's 100% claim is selected-session audit evidence, not independent proof. #10/#11 are not deep OTM and are negative.
- This was source inspection, original-log recomputation, an unchanged-source offline cached rerun, and a claim audit—not an independent full-period NSE option-chain backtest. No live trade was executed.
- Deep-OTM evidence gate added to `AGENTS.md`: raw exit-based logs, all sessions including non-traded days, skip rate, PF/net/max DD/worst trade/loss frequency, costs and OOS where available are required; WR alone and selected-session/peak-price claims are not proof.
- Full evidence: `backtest/deep_otm/`; staged JSON: `harness/data/deep_otm_research.json`; detailed memory log: `memory/2026-12-24/deep-otm-research.md`.

## Candidate #6 bounded genuine NIFTY chunk (2026-12-24)

- Unchanged `expiry-lottery-option-buy` source rerun through a local data adapter on **12 NIFTY expiry sessions, 2021-10-14 through 2021-12-30**, using Kaggle individual CSVs and official NSE bhavcopy verification. Raw CSVs/archives are not committed; targeted restore manifests are included.
- Variants: `fixed_shift0` **7 trades / 0 wins / −₹3,842.80**; `fixed_shift1` **6 / 0 / −₹3,833.24**; `official_shift0` **7 / 0 / −₹3,032.23**; `official_shift1` **6 / 0 / −₹3,014.00**. Original window log: **6 trades / 0 wins / −₹3,833.24**.
- `fixed_shift1` exactly reproduces all **6/6** original trades; `official_shift1` matches time/side/prices/exit reason with official lot 50. Raw variants add a `2021-12-02` trade because F1 +1 moves the breakout to `14:31`, outside the `14:30` entry cutoff.
- Official verification: **13/13** traded-contract HIGH/LOW matches and **12/12** near-month futures HIGH/LOW matches; derived lots consistent with NSE lot **50**.
- This bounded single-underlying chunk is negative and does not change #6's rejected status. Multi-instrument gate remains **NOT MET**; bot **NOT_READY_NOT_APPROVED**.
- Evidence: `backtest/deep_otm/kaggle_nifty_genuine_chunk/`; staged JSON: `harness/data/deep_otm_kaggle_nifty_chunk.json`; memory: `memory/2026-12-24/deep-otm-kaggle-nifty-chunk.md`.

## Candidates #7/#10/#11 bounded genuine NIFTY Q4 chunk (2026-12-24)

- **#7 writer-flow:** fixed F1 `+1` **68 trades, 27 wins / 41 losses, 39.7059% WR, +₹27,542.08 net, max DD ₹35,740.76**; all 68 date/symbol pairs present, **59/68 exact original matches**. Official lot 50 variant: **+₹20,445.46**. Positive only in this bounded, timestamp/coverage-limited chunk.
- **#10 filtered ORB:** fixed F1 `+1` **25 trades, 16 wins / 9 losses, 64.0000% WR, +₹13,706.30 net, max DD ₹7,581.68**; only **12/41 exact original matches** and **26 no-chain sessions**. Raw variant: **25 / 12 / +₹2,577.23**. Not deep OTM and not an exact full-period reproduction.
- **#11 swing break:** fixed F1 `+1` **15 trades, 5 wins / 10 losses, 33.3333% WR, −₹7,588.63 net, max DD ₹9,969.30**; **15/18 exact original matches**. Three expiry-day trades need unavailable next-weekly chains. `avoid_0dte=False` diagnostic: **18 / 6 / −₹10,863.36**, not exact source.
- **#8/#9:** no new genuine result. p123 cache is partial (10,591 quotes, 136/196 symbols, 199 dates); Bhairava lacks raw Top-10 constituent 1-minute data and complete option chains.
- Evidence: `backtest/deep_otm/genuine_nifty_candidates/`; staged JSON: `harness/data/deep_otm_genuine_candidates.json`; memory: `memory/2026-12-24/deep-otm-genuine-candidates.md`. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## HF multi-expiry Q4 chain completion (2026-12-24)

- Fourteen targeted HF option files plus the NIFTY index were hash-verified; overlapping current-expiry HF/Kaggle OHLC rows matched exactly. The merge restores additional expiry labels without committing raw archives.
- **#11 fixed/F1 `+1`: 18 trades, 6 wins / 12 losses, −₹8,333.14 net, with 18/18 exact original Q4 matches.** This closes the three missing next-weekly-chain dates in the bounded chunk; full-period result remains negative and the strategy is not deep OTM.
- **#10 chain-completed fixed/F1 `+1`: 42 trades, 23 / 19, +₹3,788.71 net**, but fixed raw shift0 is negative and only 16/41 original Q4 trades match on price/time. It remains coverage/IV/futures-limited and is not deep OTM.
- Coverage correction: **61 in-window Q4 sessions**; the earlier 62 metadata count included 2021-12-31 outside the stated window. The 75-day lookback file and zero duplicate keys are verified.
- Evidence: `backtest/deep_otm/hf_multi_expiry_q4/`; staged JSON: `harness/data/deep_otm_hf_multi_expiry_q4.json`; memory: `memory/2026-12-24/deep-otm-hf-chain-completion.md`. Substantive PR #1 commit: `236c66b5a85d751ac2f6be2feadfdba28c02aff1`.
- #8/#9 remain fail-closed pending full ThetaData and causal Bhairava constituent/signal inputs. Promotional tech-stack claims are the next verification task; no signup/payment/deployment. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## Promotional tech-stack audit (2026-12-24)

- Official documentation confirms most advertised free tiers, but not a blanket **100% free** promise: OpenCode provider/setup conditions, GitHub add-on limits, Neon MAU/plan limits, Cloudflare Workers/R2 conditions, PostHog overages and Dodo verification all matter.
- Dodo Pay docs describe four sequential verification steps and most reviews at 24–72 business hours; live payments/payouts require approval. Free `workers.dev`/`pages.dev` subdomains do not make custom domains free.
- Full claim-by-claim table and official source links: `TECH_STACK_AUDIT.md`; memory: `memory/2026-12-24/promotional-tech-stack-audit.md`; substantive PR #1 commit `48017207a7bc27379b5cd4d6030f4efb6adbe76f`.
- No signup, payment, DM, comment, app build or deployment. Next: authorized genuine-data gates and a second genuinely different instrument. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## Candidates #8/#9 bounded verification (2026-12-24)

- **#8 p123:** raw **492 rows** reconcile to **479 analyzed** after **13 zero-quantity exclusions**; **155 executed + 324 skipped**. Offline cached result remains **37.4194% WR, −$14,435.00, PF 0.5209**, but it is not independently verified: cache Greeks/OI are zero and complete authorized coverage for the actual input symbols is still missing.
- **#9 Bhairava:** bounded third-party Upstox 1-minute data covers **24 exact contracts × 375 bars** through 2026-07-20; **13 claims uncovered**. Entry close exact **5/24**, causal candle-range entry→peak→exit **17/24**. The fixed-15m replay is only a different-exit diagnostic, not validation.
- Bhairava's **100% WR / 0% DD / +980.3% ROI claim remains unverified and rejected as proof**. `pts_captured` mismatch **15/37**, `max_gain_pct <45` **22/37**, and the source lacks a complete causal raw-data replay.
- Evidence: `backtest/deep_otm/verification_8_9/`; staged JSON: `harness/data/deep_otm_verification_8_9.json`; memory: `memory/2026-12-24/deep-otm-verification-8-9.md`.
- Next: authorized ThetaData/P123 coverage for #8; raw constituents, complete exact-expiry chains and causal rules for #9; then a second genuinely different instrument. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## Extended #8/#9 verification (2026-12-24)

- **#9 coverage extended:** second bounded public-parquet restore (feed provenance not independently documented) added five exact contracts; total **29/37 claims** covered through 2026-09-21, **8 still uncovered**. Extended causal candle-range sequence **22/29**; timestamp counts **22/29, 22/29, 21/29** at −1/raw/+1. Fixed-15m replay is not validation.
- **#9 constituent diagnostic:** unchanged Top-10 engine on raw Close/Volume for four selected Mondays (40 Kaggle files; Yahoo Finance collected third-party data). Source direction/breadth gate passed **2/4 at −1, 1/4 at raw, 1/4 at +1 minute**. `post_surge` and causal exits remain unavailable, so this is not a full backtest or proof.
- **#8:** focused actual-symbol public search found no complete authorized historical quote source; existing offline cache remains negative but not independently verified. No payment or signup.
- Evidence: `backtest/deep_otm/verification_8_9/` extended files and `harness/data/deep_otm_verification_8_9_extended.json`; memory: `memory/2026-12-24/deep-otm-extended-verification.md`. Both verifiers pass. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## Free public-source search for #8/#9 (2026-12-24)

- #8 remains unverified: authorized ThetaData/P123 coverage for the actual input symbols is still required; the offline cache is partial and Greeks/OI are zero.
- #9 public raw-tick lead: `vaibhav9401/nifty-raw-ticks-2026-<date>` covers **7/8** previously uncovered dates; 2026-09-28 returned HTTP 403. Bounded time-sorted Range probes were used; no full multi-GB JSONL or raw tick rows were committed.
- Six exact target metadata records were found. Dataset lot size **65** conflicts with the source engine **75**, so official NSE lot verification is required. Entry probes (2026-10-12 and 2026-11-16) are diagnostics only, not full-trade or 100% WR proof.
- Evidence: `backtest/deep_otm/verification_8_9/data/free_source_search.json`; verifier `python3 backtest/deep_otm/verification_8_9/scripts/verify_free_source_search.py` → PASS. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## YouTube data-source follow-up (2026-12-24)

- YouTube se mile expired-data routes: Upstox expired-instruments APIs **Upstox Plus** ke liye exclusive hain; Dhan expired-options API account/API access aur pricing/coverage verification chahiye. Inhe free source nahi mana.
- Free/useful alternatives: NSE bhavcopy **EOD** data official daily/lot cross-check ke liye; limited **15-minute** Drive samples sirf diagnostics ke liye. Exact #9 1-minute replay ka gap ab bhi open hai.
- Detailed source table: `memory/2026-12-24/youtube-data-source-search.md`. #9 claim unverified/rejected as proof; multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## Addyfu public 1-minute restoration for #9 (2026-12-24)

- Seven public `addyfu/zerodha-data` parquet files restored exact contracts for the previously missing Sep–Nov dates, each with 385 one-minute bars and exact entry-close matches. Combined #9 coverage is **36/37**, with only **2026-11-16** uncovered.
- Official NSE UDiFF bhavcopy verifies **7/7 new daily high/low pairs** and **8/8 target lot sizes = 65**, including 2026-11-16. Source engine lot 75 is not confirmed for these dates.
- New seven causal sequences **6/7**; fixed-15m diagnostic **7/7 positive before costs** (₹24,195 at 75; ₹20,969 at official 65). Combined 36 causal sequences **28/36**; fixed-15m **36/36 positive before costs** (₹106,761 at 75; ₹92,526.20 at 65). Predetermined entries/different exit rule = diagnostic, not validation.
- Evidence: `backtest/deep_otm/verification_8_9/results/bhairava_addyfu_combined_summary.json`; staged `harness/data/deep_otm_addyfu_verification.json`; verifier `verify_addyfu_results.py --stage` → PASS. #9 100% WR remains unverified/rejected as proof; multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## VED Nov-16 restoration and 37-contract diagnostic (2026-12-24)

- A bounded 50-task/20-worker metadata search found hash-verified `Ved-Aghera-15/dhan-nifty-sensex-options-1min` `data-v1` live-expiry data. Exact `NIFTY-Nov2026-25200-PE` for 2026-11-16 has **385 bars** and matches official NSE high/low **124.0/42.0** and lot **65**.
- Combined #9 exact-contract coverage is now **37/37**, with **29/37 causal entry→peak→exit sequences**. Fixed-15m predetermined-entry/different-exit diagnostic is **37/37 positive before costs** (₹108,542.25 at 75; ₹94,069.95 at official 65), but is not causal validation or 100% WR proof.
- Addyfu minute data supplied Nov-16 Top-10 constituents (360 bars/stock). Source pre-entry direction/breadth gate passed **0/1 at −1, 0/1 raw, 1/1 at +1 minute**; causal `post_surge`/exit rules remain missing.
- Evidence: `backtest/deep_otm/verification_8_9/results/bhairava_ved_combined_summary.json`; staged `harness/data/deep_otm_ved_verification.json`; verifier `verify_ved_results.py --stage` → PASS. #9 remains unverified/rejected as proof; multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## Combined all-session constituent diagnostic (2026-12-24)

- Bounded restore produced **31 digest-verified addyfu minute files (295,757,751 bytes)** plus ten mirror Top-10 parquet files. Combined sources cover **37/37 claimed sessions at file level**; **32 sessions** have valid pre-entry evaluations, **2026-09-28** is partial, and five early-entry sessions lack the required 30-minute warmup.
- Evaluated source-invariant diagnostic passed **0 sessions at −1, raw and +1 minute**. Direction gate passed **15/31, 10/31, 13/32** respectively; velocity gate **0/31, 1/31, 1/32**. **17 shift failures** are preserved, not hidden.
- Nine claimed dates overlap the source cash/no-trade list (`is_traded=False`): 2026-03-09, 04-06, 05-11, 05-18, 05-25, 06-01, 06-08, 06-15 and 07-27. This is a ledger-consistency warning, not an exchange-holiday claim.
- Evidence: `backtest/deep_otm/verification_8_9/results/all_constituents/summary.json`; staged `harness/data/deep_otm_all_constituents.json`; verifier `verify_all_constituents.py --stage` → PASS. #9 remains unverified/rejected as proof; causal signal/exit/fill/cost implementation and multi-instrument/OOS gates remain open; bot **NOT_READY_NOT_APPROVED**.

## Continuous Bhairava real-data causal gate (2026-12-24)

- Naye raw restore aur portable scripts se #9 ka continuous diagnostic complete hua: **43/43 traded+cash dates**, **15,024 evaluated minutes**, claimed entries **0/31 source-invariant passes** aur **6/37 unevaluable**. Other-minute invariant diagnostic **21 CE + 2 PE** minutes mile, lekin causal `post_surge`/Omega/ratchet/fills/costs missing hain.
- Main **37/37 exact contracts** ka raw replay committed derived metrics se match hua; causal range sequences **29/37**. Separate backup **28-row variant** mein exact entry-close coverage sirf **13/28**, **15/28 unmatched** rahe. Source ledgers conflict karte hain: main vs backup common dates par **4/27 strike**, **0/27 peak**, **0/27 exit matches**.
- Decision: **#9 100% WR / 0% DD / +980.3% ROI unverified aur rejected as proof**. Bot **NOT_READY_NOT_APPROVED**, multi-instrument gate **NOT_MET**.
- Evidence: `backtest/deep_otm/verification_8_9/data/causal_gate/`; staged `harness/data/deep_otm_causal_gate.json`; verifier `verify_causal_gate.py` PASS; memory `memory/2026-12-24/causal-bhairava-real-data-gate.md`.

## New-sandbox resume bundle (2026-12-24)

- Root `RESUME.md` + `scripts/verify_resume_bundle.py` added for one-command new-sandbox verification. Restore scripts for addyfu, mirror Top-10 and bounded public search are committed; sanitized 50-task search evidence is in `data/deep_parallel_search_results.json`.
- `STATE.json` now points to `RESUME.md` and records the raw-data recovery policy. Raw archives/1-minute files remain external; new sandbox must restore targeted files through manifests with hash verification, never depend on old `/tmp` scratch.
- Current next actions unchanged: #9 causal signal/exit/ratchet + warmup + fills/costs, #8 authorized ThetaData/P123 coverage, and minimum two (preferably four) instruments with OOS evidence. Bot remains **NOT_READY_NOT_APPROVED**.
