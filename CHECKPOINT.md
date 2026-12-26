# CHECKPOINT.md — PROJECT DIARY

Scope: `arshitasanchit/Call-put-resume-`. Bot-1 ki purani detailed history purani repo `arshitasanchit/-tradebot-call-put` ke `CHECKPOINT.md` me rahegi; ye file is resume repo ka current diary hai.

## 2026-12-25 — Automatic repo resume bootstrap

- `RESUME.md` ab single entrypoint hai; naya session `python3 resume.py --apply` se repo scan, offline verification, `resume/latest.md` + `resume/latest.json`, `STATE.json.auto_resume` aur dated memory update kar sakta hai.
- `resume.py` standard-library-only, fail-closed hai: missing files, invalid JSON, failed verifiers, secret hits ya prohibited raw artifacts par apply nahi hota.
- Script raw market-data download, trading, deployment ya automatic push nahi karta; agent `AGENTS.md` follow karke normal reviewed PR delivery use karega. Naya sandbox khud wake/up na hone ka limitation explicitly recorded hai.
- `AGENTS.md` aur static `verify_resume_bundle.py` bootstrap instructions/files verify karte hain. `--apply` poora rulebook + memory index + resume packet stdout mein bhi deta hai; CI clean `git archive HEAD` copy par same one-command apply test karta hai. Basic GitHub Actions CI (`.github/workflows/ci.yml`) pull requests par report-mode chalaata hai; raw download/trading/deployment/push nahi karta. #9 aur #8 strategy status unchanged: #9 100% WR unverified/rejected as proof, #8 not independently verified, bot `NOT_READY_NOT_APPROVED`.
- Memory: `memory/2026-12-25/auto-resume.md`; packet: `resume/latest.md`.

## 2026-12-24 — Resume bundle + common rulebook

- Dono Google Docs chats fully read kiye; transcripts secret-scan ke baad `chats/` me durable kiye.
- Expiry-day NIFTY short-put backtest 2020–2024 reproduce kiya: scripts `backtest/`, per-trade results `backtest/results/`, staged evidence `harness/data/`.
- Aggregate baseline: **249 trades, 228 wins / 21 losses, 91.57% WR, net +₹47,286.25, max DD ₹13,390, worst trade −₹11,402.50**. Zero transaction costs; chronological drawdown.
- Variants: 15:00 exit **89.96% WR / +₹43,538.75**; 5× premium stop **85.94% WR / +₹42,326.25**. Koi universal stop-loss nahi mila.
- Position sizing baseline: 0.50× → net **+₹23,643.13**, max DD **₹6,695**; 0.25× → net **+₹11,821.56**, max DD **₹3,347.50**. Win rate unchanged.
- Resume bundle banaya: README, STRATEGY, backtest guide/results, chat transcripts, compact settlements, manifest.
- Common rulebook banaya: `AGENTS.md`, `STATE.json`, `RESTORE.md`, `JOURNEY.md`, `memory/` folder, `harness/data/` staging.
- Continuous memory-update rule add kiya: har chat message process hote hi + active work ke ~1 minute interval par `memory/` update; resume-point change par `STATE.json`/`CHECKPOINT.md`/`RESTORE.md` saath update; session-end par turant durable commit.
- Delivery: new repo branch `vibe/rulebook-72a178`; purani repo existing draft PR #17 branch `vibe/resume-bundle-72a178` me same bundle add kiya.

## 2026-12-24 — Options-lab exact backtest 2017–2026

- Candidate #1 options-lab expiry-put 0.75% OTM ko exact parity-forward, nearest-strike, 15:00–15:30 parity-settlement, dated lot aur quoted costs ke saath backtest kiya.
- Coverage: 2017–2019 Zenodo monthly index-point; 2020–2024 Kaggle full-chain; 2025–2026 HF + Dhan union (**93 usable sessions, 86 trades, 7 skipped**). 2024 Nov–Dec missing; 2026 ke 10 expiry days ka source nahi mila.
- Aggregate index 2017–2026: **369 trades, 92.95% WR, net +1,607.87 points, max DD 306.18**.
- Aggregate rupee 2020–2026: **335 trades, 92.54% WR, net +₹83,709.49, max DD ₹17,298.38, worst −₹11,800.90**.
- Last-30 holdout (2026-01-27..2026-12-01): rupee **86.67% WR, net +₹5,366.92**; train 93.11% WR. Regime-dependent result; live edge prove nahi.
- Full scripts/results: `backtest/options_lab/`; detailed table: `backtest/options_lab/RESULTS.md`.

## 2026-12-24 — Candidate #2 expiry-morning-range-condor independent backtest

- Source rules aur original 107-trade log inspect kiye; independent runner banaya with exact range/PCR/leg/target/time-exit/cost logic.
- Coverage: **261 candidate sessions; 157 Kaggle / 92 HF / 12 missing source files**. Eight 2024 Nov–Dec HF files extracted from existing part_010; four additional HF files downloaded with SHA256 verification.
- HF OI zero-filled samples ko donon variants mein preserve kiya: raw literal result **69 trades / 79.71% WR / +₹16,872.41**; disclosed forward-filled result **96 trades / 81.25% WR / +₹28,431.88, max DD ₹7,578.92**.
- Common-date comparison (**95 dates**): independent **82.11% WR / +₹29,124.14** versus original **82.11% WR / +₹28,911.38**; difference **+₹212.76**.
- 12 original dates not reproduced: two PCR-borderline dates and ten missing/incomplete options sessions; one extra independent date `2021-11-25` retained and documented.
- Verification: refactor rerun identical; `backtest/expiry_condor/aggregate_results.py` recomputation **PASS**.
- Full scripts/results/coverage: `backtest/expiry_condor/`; memory log: `memory/2026-12-24/expiry-condor-backtest.md`.
- Delivery: PR #1 commit `89b00db3759c765a7851ebf7106e133ae372d334`; PR #17 commit `020f11edfefd2772298295b1a5d6942185814c33` (GitHub API unsigned commits because local signing is broken). Remote key-file hashes matched. PR #17 `test` CI was pending at last check.

## 2026-12-24 — Candidate #3 weekly-atr-band-strangle bounded independent rerun

- Source rules and original 241-trade log inspected; independent engine implemented with 11:15 entry, five-week Wilder futures ATR, parity-forward ATM, Black-76 delta floor, VIX filter, high-based 2.5x/3.0x stops, expiry walk, and source costs.
- Bounded genuine-data coverage: **2021-10-01 through 2024-10-31**. 179 HF weekly option files hash-verified; Kaggle F1 futures restored through 2024-10-31; independent daily HF VIX used and disclosed as not the original intraday series.
- Independent result: **159 trades, 131 wins / 28 losses, 82.39% WR, net +₹42,358.38, max DD ₹4,107.50, worst −₹3,716.25**. One fail-closed skip: `2022-02-25` previous VIX 31.98 > 30.
- Year-wise: 2021 13 trades / +₹2,793.00; 2022 51 / +₹18,075.70; 2023 52 / +₹8,251.78; 2024 through October 43 / +₹13,237.90.
- Original full baseline remains **241 trades / 80.91% WR / +₹39,348.16 / max DD ₹29,102.44**. Original same-period subset: 159 trades / 82.39% / +₹36,570.08.
- Common-date comparison (**156 dates**): both **82.69% WR**; independent **+₹41,839.77** versus original **+₹36,893.69**, difference **+₹4,946.08**. 120/156 common-date net P&Ls match exactly; differences are retained and explained by ATR/VIX/source-chain gaps.
- Full #3 period through 2026-09-30 is **not** claimed: genuine F1 futures after 2024-10-31 remain missing. No missing futures, VIX, strikes, or prices were fabricated; zero estimated expiry exits in this independent run.
- Instrument/capital: NIFTY 50 weekly options, two short legs CE+PE without wings, fixed qty 65. Source approximate margin ₹1,40,000/lot; ₹5,000–₹15,000 cannot trade one lot.
- Scripts/evidence: `backtest/weekly_strangle/`; staged comparison: `harness/data/weekly_strangle_comparison.json`; memory log: `memory/2026-12-24/weekly-strangle-backtest.md`.
- Verification: `python3 backtest/weekly_strangle/aggregate_results.py` → **VERIFIED: stored summaries, skips, and common-date metrics match**.

## 2026-12-24 — Candidate #4 Nifty-Algo-Engine TPMR exact source-code rerun

- Source rules inspected: daily 15:25 IST TPMR, SMA50 regime, RSI(2)<10 or IBS<0.15 entry, previous-high/time exit, 8×ATR disaster stop, source cost and 65-unit lot.
- Public `technovusin/nifty50-historical-data` input validated: **888,302 unique regular-session bars**, 2017-04-03 through the explicit 2026-11-06 cutoff; 20 files / 57,740,838 bytes, raw CSVs not committed.
- Full-November input was correctly excluded because it adds two later trades; the research cutoff produces the original window.
- Independent source-code rerun: **all 153 compact trades byte-identical and summary JSON identical** to the original. SHA256 compact log `18ad904161116fc1503e96d35dbd6ee3751f9deaf3ba0085d00b1e7f89b97bbb`; summary `ae7327b477e581dd77ef2c634f9e486e3d29563f0284b37268de100d4e6620e1`.
- Result: **153 trades, 111 wins / 42 losses, 72.5% WR, +6,059.7 points, +₹393,882.32 per 65-unit lot, PF 1.57, max DD 1,931.7 points / ₹125,560.32, worst −1,120.1 points / −₹72,803.92**.
- In-sample 2017–2022: 92 trades / 70.7% WR / PF 1.51. Out-of-sample 2023+: 61 / 75.4% / PF 1.62.
- Year-wise rupee results, drawdowns and worst trades are in `backtest/tpmr/RESULTS.md`; year-wise DD resets at each entry year.
- Capital: source research recommends at least 2× approximate max DD per lot = **~₹2.51 lakh** plus actual exchange/broker margin and buffer. Source `capital_per_trade=100000` is paper notional only; exact margin was not supplied and was not invented.
- Instrument: NIFTY index signals; source execution via NIFTY futures or deep-ITM options, with futures basis/rollover not modelled.
- Verification: `python3 backtest/tpmr/aggregate_results.py` → **VERIFIED: exact trade log, summary, year-wise metrics, and risk calculations match**.
- Bundle: `backtest/tpmr/`; staged evidence: `harness/data/tpmr_comparison.json`; memory: `memory/2026-12-24/tpmr-backtest.md`.

## 2026-12-24 — Candidate #5 PSAR bounded available-bar rerun

- Source rules and original 1,338-trade log inspected; original bounded subset through 2024-10-31 is 835 trades / 39.4012% WR / +₹252,316.05 / max DD ₹301,325.44.
- Restored genuine Kaggle F1 data through 2024-10-31 and public NIFTY spot for basis/roll validation; no full-period F1 source through 2026-09-30 was found. Spot was not substituted for futures.
- Thirty-seven monthly roll last-trading-day candidates were checked against public NSE bhavcopy files with URL/byte/SHA256 manifest. Holiday label versus last-trading-day differences are preserved.
- Primary unchanged-source adapter uses an inferred +1-minute legacy timestamp alignment through 2022-11-30; raw no-shift sensitivity is also retained. Primary: **835 trades, 328 wins / 507 losses, 39.2814% WR, +₹246,233.09 net, max DD ₹304,357.55**. Raw: 833 trades / 39.1357% WR / +₹172,763.89.
- Validation: **720/835 exact trade-key matches**, **758/835 timestamp/side matches**. This is close but not byte-identical reproduction; timestamp convention materially changes results.
- Coverage ledger: nine F1 and fourteen spot partial/non-standard sessions; two F1 days are truncated at 12:30. Fifteen primary trades touch partial F1 sessions. No missing bars were fabricated; do not call this a complete fail-closed backtest.
- Instrument/capital: one fixed 65-unit NIFTY near-month futures lot, always long/short. Observed margin estimates ₹118,942–₹205,209; source approximate ₹195,000/lot. Risk-based 2× max DD is about ₹6.09 lakh per lot plus actual margin/buffer. ₹5,000–₹15,000 cannot trade one lot.
- Memory: `memory/2026-12-24/psar-backtest.md`. Bundle and verification complete; delivered through PR #1 commit `6fc4df2417ffc5286abc1c3cb592dbbd9d9ee6eb` and PR #17 commit `3f4bcf6258f36dd092fb4be0169d48faec04d182`; all 28 remote files matched byte-for-byte.

## 2026-12-24 — Central strategy register

- Created `STRATEGY_REGISTER.md` as the single durable index for all five candidates: source, test type, data coverage, headline results, capital assumptions, limitations, evidence paths and next actions.
- Registered #1 options-lab, #2 expiry-morning-range-condor, #3 weekly-atr-band-strangle, #4 TPMR and #5 PSAR without removing their original/independent/raw/filled/aligned variants.
- Added the ongoing rule to `AGENTS.md`: every new strategy/test/variant/holdout/data validation must update the central register, memory and resume state; best-result-only overwrites are forbidden.
- Register also records the ₹20,000 capital answer: no standard one-lot live deployment under current assumptions; paper trading or a separately researched smaller instrument would be a different test.
- Memory: `memory/2026-12-24/strategy-register.md`. Delivered through PR #1 commit `4ce2c08169242c699f872fb5ccf920bbde7279c2` and PR #17 commit `4ab0da6b29c38f93ccae0cf30040acd657fc4f89`; all 10 remote files matched byte-for-byte.

## 2026-12-24 — Multi-instrument / small-capital / bot gate

- User ke naye rule ko strategy-finalization gate ke roop me record kiya; abhi bot NAHI banaya, deploy kiya ya live-ready claim kiya.
- Har future strategy ke liye **minimum 2 genuinely different instruments** par same rules test karna mandatory hai; har instrument ka separate result aur combined robustness register me rahega.
- Stock-options ke liye genuine expiry/strike/lot multiplier/unit price/margin/liquidity/cost data zaroori hai; index-only result ko stock options par generalize NAHI karna.
- Small capital (₹2,000/₹5,000/₹20,000) ke liye actual `quantity × price/premium + margin + costs + loss buffer` calculate karna hoga; fractional lots assume NAHI honge.
- Instrument selection sirf high leverage/lot value/low price par NAHI hoga; risk-adjusted capital efficiency, liquidity, max loss, tail reserve aur data quality dekhni hogi.
- Candidates #1–#5 abhi multi-instrument gate **NOT MET** hain; unka status research-only rahega. Bot-ready gate complete hone tak bot NAHI banana.
- Memory: `memory/2026-12-24/multi-instrument-gate.md`. Delivered through PR #1 commit `f8dcc3bcee200e0c311a5353cccd634dc6ae14c6` and PR #17 commit `6831c73c7c7cb755244409151ee5cc8ab5441bba`; all 8 remote files matched byte-for-byte. Bot remains NOT READY.

## 2026-12-24 — Multi-instrument rule refinement

- User ke clarification ke according ab rule hai: **minimum 2 instruments, preferably 4**; zyada instruments better robustness denge.
- Har tested instrument par **same/consistent result** required hai—direction, WR/net/DD ke broad behaviour aur differences explain hona zaroori. Exact identical rupee P&L required NAHI hai.
- Har instrument ka result register me rahega; kisi bhi failing instrument ko chhupa NAHI karna. Bot-ready gate minimum 2 (preferably 4) consistent instrument tests par depend karega.
- Candidates #1–#5 abhi bhi gate **NOT MET** hain; bot status **NOT READY / NOT APPROVED** rahega.
- Delivered through PR #1 commit `85ecd36f2befc920d2749a86a6186ecf5163a34b` and PR #17 commit `4dfd1c0a6ae9433b4a2f5ff6b2768f02fa830d4a`; all 8 remote files matched byte-for-byte.

## 2026-12-24 — Small-capital / integer-lot clarification

- User ke ₹1,000–₹5,000 aur sub-lot example ko clarify kiya: standard exchange contracts par **fractional lots assume NAHI** kiye jayenge.
- Worked example: 1 lot = 100 units aur premium ₹10/unit ho to 1 poora lot ₹1,000 ka hoga; ₹10,000 one-lot contract ke liye ₹1,000–₹5,000 se 1 lot bhi nahi aa sakta.
- ₹1 unit move par P&L = `integer lots × lot multiplier × ₹1` before costs. Higher lot value se profit aur loss dono badh sakte hain; guaranteed higher percentage return NAHI.
- Agar ek poora lot + margin + costs capital se upar ho to scenario **paper-trading-only** rahega. Bot status **NOT_READY_NOT_APPROVED**.
- Delivered through PR #1 commit `4192c26f0626f750d9a5c7d001f81beeb2cb1a46` and PR #17 commit `ed85ea2bab99f790afb20b8fb5f690d358199ec3`; all 5 remote files matched byte-for-byte.

## 2026-12-24 — High-notional / low-premium leverage concept

- User ne is concept ko pehle test karne ka rule fix karne ko kaha.
- Isko **research/backtest hypothesis** ke roop mein record kiya; real-money live trading abhi approved NAHI.
- High lot notional + low unit premium high leverage/kam premium outlay de sakta hai, par guaranteed profit/kam risk NAHI. Opposite move poora premium + costs lost kar sakta hai.
- Har test mein integer lot cost, applicable margin, costs, max loss/tail reserve, liquidity, genuine data aur multi-instrument consistency required; missing data fail closed.
- Bot status **NOT_READY_NOT_APPROVED**.
- Delivered through PR #1 commit `0907cff43512af53887b4a018f6f4b680d077843` and PR #17 commit `0cbd6f3c8f4e20068ebfe5e6ab6bd0a5b94e6dbf`; all 5 remote files matched byte-for-byte.

## 2026-12-24 — Deep-OTM leveraged option buying research screen

- Searched GitHub/web sources for deep-OTM and low-premium option buying; inspected rules, original logs, PR evidence and high-WR claims.
- Recomputed four NIFTY original trade logs and ran p123 unchanged source offline against its cache twice with identical output hashes; inspected Bhairava as a claim/audit only. This was not an independent full-period NSE option-chain backtest, and no live trade was executed.
- **No verified high-WR deep-OTM buying candidate was found.** #6 expiry-lottery: 108 trades / 16.6667% WR / −₹30,974.29. #7 writer-flow: 1,320 trades / 38.6364% WR / +₹8,376.53 but max DD ₹218,965.23 and deep-OTM classification unproven. #8 p123: 155 executed / 324 skipped (67.6409%) / 37.4194% WR / −$14,435.00. #9 Bhairava's 100% claim is selected-session audit evidence, not independent proof. #10/#11 are not deep OTM and are negative.
- p123 drawdown methodologies remain separate: source-reported −$14,550.60 / −14.55%; independent stable exit-date ordering −$14,502.60 / −14.50%; position-order −$15,506.00.
- Bhairava CSV-recomputed audit fields are not independent proof: 1-lot ₹33,643.56, 20k ₹196,058.72, 24-lot ₹823,535.50; actual exit-based diagnostic ₹32,629.07 net / ₹115.00 worst, with 15/37 field mismatches and 15 non-traded rows separately listed.
- Added the deep-OTM evidence gate to `AGENTS.md`: raw exit-based logs, all sessions including non-traded days, skip rate, PF/net/max DD/worst trade/loss frequency, costs and OOS where available; selected-session/peak-price claims and WR alone are not proof; no universal 200-loss tolerance.
- Registered candidates #6–#11 and screened/rejected sources in `STRATEGY_REGISTER.md`; all remain research-only with multi-instrument gate **NOT MET**. Bot remains `NOT_READY_NOT_APPROVED`.
- Evidence: `backtest/deep_otm/`; staged JSON: `harness/data/deep_otm_research.json`; memory: `memory/2026-12-24/deep-otm-research.md`.
- Verification: `python3 backtest/deep_otm/recompute_metrics.py` → **VERIFIED: deep-OTM research metrics, year-wise results, and source hashes match**.
- Substantive delivery: PR #1 commit `d5f379847c784dd44725527b0051cb93364f73d4`; PR #17 commit `391e047506d64092db29b8e84cb7009f8b9beeeb`; all 42 files verified byte-for-byte on both branches. This metadata update records the exact resume-point.

## 2026-12-24 — Candidate #6 bounded genuine NIFTY chunk

- Recreated and verified the previously uncommitted bounded #6 genuine-data chunk after the sandbox reset; no full 13.3 GB old-repo clone was made.
- Unchanged source commit `f604428801c86eeb5807e729c1ed82e035f24f4a`; local adapter changed data loading only. Coverage: **12 NIFTY expiry sessions, 2021-10-14 through 2021-12-30**, using Kaggle individual CSVs plus official NSE F&O bhavcopy verification.
- Variant results: `fixed_shift0` **7 trades / 0 wins / −₹3,842.80**; `fixed_shift1` **6 / 0 / −₹3,833.24**; `official_shift0` **7 / 0 / −₹3,032.23**; `official_shift1` **6 / 0 / −₹3,014.00**. Original window log: **6 trades / 0 wins / −₹3,833.24**.
- `fixed_shift1` exactly reproduces all **6/6** original trades including qty/net. `official_shift1` matches all 6 on time/side/prices/exit reason; qty/net differ because verified official NSE lot 50 replaces source fixed 65.
- Timestamp sensitivity retained: raw variants add a `2021-12-02` trade at `14:30:00`; F1 +1 moves first breakout to `14:31:00`, outside `ENTRY_END=14:30:00`. Earlier transcript claim of 7 trades in both variants was incorrect; raw has 7, F1 +1 has 6.
- Official verification: **13/13** traded-contract HIGH/LOW matches; **12/12** session near-month futures HIGH/LOW matches; derived lots consistent with NSE lot **50**.
- Bundle: `backtest/deep_otm/kaggle_nifty_genuine_chunk/`; staged evidence: `harness/data/deep_otm_kaggle_nifty_chunk.json`; memory: `memory/2026-12-24/deep-otm-kaggle-nifty-chunk.md`.
- Verification: `python3 backtest/deep_otm/kaggle_nifty_genuine_chunk/verify_results.py` → **VERIFIED: variant metrics, original comparisons, official checks, and source hashes match**.
- Status: #6 remains rejected for negative expectancy; multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**; no live trading approved.
- Delivery: PR #1 evidence commit `38d3867a47e62c58249f8c0cf5c19f5248c052da`; this metadata update records the exact resume-point. PR #17 targeted mirror remains a follow-up without a full old-repo clone.

## 2026-12-24 — Candidates #7/#10/#11 bounded genuine NIFTY Q4 chunk

- Restored 210 targeted Kaggle files (189 Q4 NIFTY option/futures/spot files + 21 September futures warmup files; 154,393,766 bytes) in monthly bounded chunks with byte/SHA256 manifests. Raw CSVs are not committed.
- Coverage: **62 regular sessions, 2021-10-01 through 2021-12-30**. `2021-11-04` partial Muhurat session excluded fail-closed. Each daily option file has one expiry prefix; next-weekly chains are unavailable. IndiaVIX is daily HF-decoded, not original intraday lake data.
- #7 writer-flow fixed variants: **68 trades / 27 wins** in raw and F1 `+1`; net **+₹27,519.06** raw and **+₹27,542.08** F1 `+1`; official lot 50 variant **+₹20,445.46**. All 68 date/symbol pairs match original; **59/68 exact original matches**, with nine exit-price/time differences.
- #10 filtered ORB: `fixed_shift0` **25 trades / 12 wins / +₹2,577.23**; `fixed_shift1` **25 / 16 / +₹13,706.30**; `official_shift1` **25 / 16 / +₹10,271.08**. F1 `+1` has **12/41 exact original matches** and **26 no-chain sessions**; not an exact full-period reproduction and not deep OTM.
- #11 swing break: `fixed_shift0` **15 trades / 4 wins / −₹8,886.43**; `fixed_shift1` **15 / 5 / −₹7,588.63**; `official_shift1` **15 / 5 / −₹6,000.67**. F1 `+1` has **15/18 exact original matches**; `2021-11-03`, `2021-12-02`, `2021-12-23` need unavailable next-weekly chains. `avoid_0dte=False` diagnostic: **18 / 6 / −₹10,863.36**, not exact source.
- #8 p123 remains blocked by partial ThetaData cache (10,591 quotes, 136/196 symbols, 199 quote dates). #9 Bhairava remains blocked by missing Top-10 constituent 1-minute data and complete option chains. No new genuine result is claimed for either.
- Bundle: `backtest/deep_otm/genuine_nifty_candidates/`; staged evidence: `harness/data/deep_otm_genuine_candidates.json`; generator updated so `recompute_metrics.py` preserves the new chunks.
- Verification: `python3 backtest/deep_otm/genuine_nifty_candidates/verify_results.py` → **PASS**; with `GENUINE_DATA=/tmp/otm6/q4`, all **210 raw input hashes PASS**. Original comparison reproduces byte-for-byte.
- Status: all candidates remain research-only; multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**; no live trading approved.
- Delivery: PR #1 evidence commit `7a3e43fd8dbd74e99f44b66e934eb055bd698d73`; this metadata update records the exact resume-point. PR #17 targeted mirror remains a follow-up without a full old-repo clone.

## 2026-12-24 — HF multi-expiry Q4 chain completion (#10/#11)

- Recovered 14 targeted HF `thetrademarkk/india-index-options-1m` option files (2021-10-07 through 2022-01-13) with byte/SHA256 verification, plus the hash-verified NIFTY index. HF files contain preceding sessions for each expiry, not just expiry-day rows.
- Cross-checked overlapping current-expiry HF rows against Kaggle: inspected keys and OHLC values match exactly, including 30,973/30,973 rows on 2021-12-02. Kaggle is authoritative for overlapping keys; HF supplies additional expiry labels. Exact duplicate HF rows removed; final combined data has zero duplicate `(timestamp, symbol)` keys.
- Coverage correction: the stated Q4 window contains **61** regular sessions, not 62; the earlier metadata count included 2021-12-31 outside the end date. The bundle retains 75 lookback days for expiry-label resolution and excludes partial 2021-11-04 fail-closed.
- #11 swing-break fixed lot/F1 `+1`: **18 trades, 6 wins / 12 losses, 33.3333% WR, −₹8,333.14 net, PF 0.5887, max DD ₹9,901.30**. All **18/18** original Q4 trades match exactly on every field, including the three previously missing next-weekly-chain dates.
- #10 filtered ORB chain-completed fixed/F1 `+1`: **42 trades, 23 wins / 19 losses, 54.7619% WR, +₹3,788.71 net, PF 1.0753, max DD ₹24,397.39**. Fixed raw shift0 is **−₹11,110.32**; official lot-50 shift1 is **+₹2,457.08**. Only **16/41** original Q4 trades match on price/time, so this remains a coverage/IV/futures-limited diagnostic, not an exact original-lake reproduction or a pass.
- Original companion `nsefo-lake` README/SCHEMA confirms authorized broker data is required and market data is not committed. Public HF/Kaggle data supports bounded diagnostics only; full IV-rank history and original-lake intraday VIX/futures remain external gates.
- #8 p123: public alternatives were inspected, but no authorized complete ThetaData intraday coverage was found; no new full genuine result. #9 Bhairava: HF stock-option rows are sparse and candidate constituent datasets do not supply the exact causal signal inputs; its 100% WR/0 DD claim remains rejected as proof.
- Bundle: `backtest/deep_otm/hf_multi_expiry_q4/`; staged evidence: `harness/data/deep_otm_hf_multi_expiry_q4.json`; memory: `memory/2026-12-24/deep-otm-hf-chain-completion.md`.
- Verification: `python3 backtest/deep_otm/hf_multi_expiry_q4/verify_results.py` passes compact checks; with `HF_DIR` and `GENUINE_DATA`, all 14 HF files, NIFTY index and 210 Kaggle inputs pass hashes. Packaged #11 trade log reproduced byte-identically.
- Substantive delivery: PR #1 commit `236c66b5a85d751ac2f6be2feadfdba28c02aff1`. Raw archives are not committed. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**; no live trading approved. Next: official-doc verification of the promotional tech stack and remaining #8/#9 data gates.

## 2026-12-24 — Promotional tech-stack official-document audit

- Evaluated the advertisement as data only; no signup, payment, DM, comment, app build, deployment or live trading was performed.
- Official docs confirm OpenCode open-source/free models (with provider/setup conditions), GitHub Free public/private repositories, Neon Free 100 projects + managed Better Auth (60k MAU/project), Cloudflare Workers Free 100,000 requests/day, R2 Standard 10 GB-month/month, free Web Analytics and `workers.dev`/`pages.dev` subdomains, and PostHog 1,000,000 events/month with plan limits.
- Dodo Pay has four sequential verification steps; most reviews take 24–72 business hours and live payments/payouts require approval. Approval is eligibility/policy-dependent, not guaranteed or necessarily instant.
- Free subdomains are not free custom domains; custom domains/DNS are separate. Therefore the advertisement's blanket **100% free** wording is too broad.
- Full claim table and official links: `TECH_STACK_AUDIT.md`; memory: `memory/2026-12-24/promotional-tech-stack-audit.md`.
- Substantive delivery: PR #1 commit `48017207a7bc27379b5cd4d6030f4efb6adbe76f`. Next resume step is authorized original-lake/full ThetaData/Bhairava causal data and a second genuinely different instrument. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## 2026-12-24 — Candidates #8/#9 bounded genuine-data verification

- #8 p123 ka 492→479 discrepancy resolve hua: source parser **13 zero-quantity rows** filter karta hai; **479 analyzed = 155 executed + 324 skipped**. Existing offline cached result **37.4194% WR / −$14,435.00 / PF 0.5209** preserve kiya, lekin ise new full genuine-data backtest mat mana. Cache Greeks/OI zero hain; actual input symbols ke liye complete authorized ThetaData coverage abhi missing hai.
- #9 Bhairava ke liye HF range-request route se **24 exact contracts × 375 one-minute bars** ka derived coverage ledger banaya (2026-01-05 through 2026-07-20); **13 claims uncovered**. Raw 1-minute CSVs commit nahi kiye; restore manifest + hashes included hain. Third-party Upstox candles hain, official fill proof nahi.
- Covered diagnostics: entry close exact **5/24**, entry in bar **23/24**, causal entry→peak→exit range sequence **17/24**. Timestamp sensitivity **17/24, 17/24, 16/24** at −1/raw/+1. Fixed-15m replay **24/24 positive / +₹74,004.75 before costs** sirf different-exit diagnostic hai, validation nahi.
- Source engine arithmetic selected ledger se **₹33,643.56 / ₹196,058.72** reproduce hota hai, lekin `pts_captured` mismatch **15/37** aur `max_gain_pct <45` **22/37** rows me hain. **100% WR / 0% DD / +980.3% ROI claim unverified aur proof ke roop mein reject** rahi.
- Bundle: `backtest/deep_otm/verification_8_9/`; staged evidence: `harness/data/deep_otm_verification_8_9.json`; memory: `memory/2026-12-24/deep-otm-verification-8-9.md`.
- Verification: `python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage` → **PASS**; central `recompute_metrics.py` bhi **PASS**.
- Resume point: #8 authorized ThetaData coverage; #9 raw constituents + complete exact-expiry chains + causal signal/exit rules + all sessions. Multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**; no live trading.

## 2026-12-24 — Extended #9 genuine-data diagnostic and #8 focused search

- #9 ke liye `manishbaliii/nifty-options-data/upstox_FINAL_COMPLETE.parquet` se sirf row groups 15–18 aur required columns restore kiye: **5 range requests / 39,239,541 bytes**, remote LFS SHA256 manifest me recorded. Naye exact contracts: **2026-07-27, 2026-08-17, 2026-08-24, 2026-08-31, 2026-09-21**.
- Combined coverage ab **29/37 exact claims** (375/385 bars) tak badh gayi; **8 claims ab bhi uncovered** hain: 2026-09-28, 2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09, 2026-11-16. Raw CSVs commit nahi kiye.
- Extended checks: entry close exact **7/29**, entry in bar **28/29**, peak in post-entry bar **28/29**, exit in post-entry bar **29/29**, causal entry→peak→exit sequence **22/29**. Timestamp causal counts **22/29, 22/29, 21/29** at −1/raw/+1. Fixed-15m replay **28/29, 29/29, 29/29 positive before costs** sirf different-exit diagnostic hai.
- Unchanged Top-10 constituent engine par raw Close/Volume ke saath **4 selected Mondays** test kiye (40 Kaggle CSVs; Yahoo Finance collected third-party data). Source direction/breadth gate: **2/4 at −1 minute, 1/4 at raw time, 1/4 at +1 minute**. Raw time par sirf **2026-06-01** pass hua. `post_surge`/Omega causal definition missing hai, isliye ye full signal backtest ya proof nahi hai.
- #8 ka focused actual-symbol public search kiya: GME/AMC/MRNA/RIVN/SMCI/US historical quote queries me matching public HF dataset nahi mila; authorized ThetaData/P123 coverage ab bhi required hai. Koi payment/signup nahi kiya.
- Verification: `python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage` aur `.../verify_extended_results.py --stage` → **PASS**. Staged extended evidence: `harness/data/deep_otm_verification_8_9_extended.json`; memory: `memory/2026-12-24/deep-otm-extended-verification.md`.
- Substantive delivery commit: `b0d671bef07ce699085a007d0c1d4abc945db2af`; exact resume metadata update follows.
- **Decision:** #8/#9 proof/approval gates ab bhi **NOT PASS**. #9 100% WR claim unverified/rejected as proof; multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## 2026-12-24 — Free public-source search for #8/#9

- Deep free web/YouTube search completed for missing #8/#9 data. No relevant Bhairava strategy video/channel was found; generic call/put videos were educational only. No payment, signup, access-control bypass, full multi-GB download or live action was performed.
- Public Kaggle `vaibhav9401/nifty-raw-ticks-2026-<date>` full-mode NIFTY options tick JSONL was found for **7 of the 8 uncovered #9 dates**: 2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09, 2026-11-16. `2026-09-28` returned HTTP 403 and was not bypassed. Files are about 2.9–3.1 GB each; time-sorted HTTP Range requests support bounded reads, and no full JSONL was downloaded or committed.
- Six exact target instrument metadata records were verified, including tokens/symbols and metadata SHA256 values. Dataset metadata says **lot_size 65**, while the Bhairava engine uses **LOT_SIZE 75**; official NSE lot verification remains mandatory. Feed provenance is not documented, so this is third-party tick data, not official NSE fill evidence.
- Bounded entry probes: 2026-10-12 target token 11421442 — 41 range requests / 23,592,960 bytes / 90 entry-minute rows; ledger start matches 3, peak 1, exit 0. 2026-11-16 target token 11621122 — 41 / 23,592,960 / 87 rows; start 4, peak 0, exit 0. These are entry-minute diagnostics only, not full-trade validation or proof of 100% WR.
- Other leads did not close the gap: Pawan snapshots lack the exact 2026-11-16 target contract; the mvignesh stock mirror ends before the missing Sep–Nov sessions; Stocks Rin has subscription/payment signals; MaticAlgos is private; OpenChart API/expired-contract coverage is unverified.
- Compact evidence: `backtest/deep_otm/verification_8_9/data/free_source_search.json`, summary `results/free_source_search_summary.json`, staged `harness/data/deep_otm_free_source_search.json`, memory `memory/2026-12-24/free-source-search-8-9.md`.
- Verification: `python3 backtest/deep_otm/verification_8_9/scripts/verify_free_source_search.py`, original `verify_results.py --stage`, extended `verify_extended_results.py --stage`, and `backtest/deep_otm/recompute_metrics.py` → **all PASS**.
- Substantive delivery commit: `efe07a3dc0178e4c167b364401c29b18a3d7a756`; exact resume metadata update follows; draft PR #1 branch `vibe/rulebook-72a178`.
- **Decision:** #9 100% WR remains unverified/rejected as proof; #8 remains unverified; multi-instrument gate **NOT MET**; bot **NOT_READY_NOT_APPROVED**.

## 2026-12-24 — YouTube data-source search follow-up

- Naye YouTube results verify kiye: Data For Traders Upstox expired F&O API aur Dhan expired-options videos potential historical routes hain, lekin **free nahi maanenge**. Official Upstox docs expired-instruments APIs ko **Upstox Plus plan** ke liye exclusive batati hain; Dhan ko account/API access aur applicable data charges/pricing verify karni hogi.
- Truly free/useful routes: NSE bhavcopy **EOD** data official daily cross-check/lot verification ke liye, aur limited **15-minute** Google Drive option-chart samples diagnostics ke liye. Dono exact 1-minute full-chain #9 backtest ka replacement nahi hain.
- StocksRin/FNOAnalysis account/subscription signals hain; MaticAlgos direct pages private/unverified hain; webfun tutorial real-time/affiliated-broker account par depend karta hai. Inhe verified free historical source nahi mana.
- Detailed links/table: `memory/2026-12-24/youtube-data-source-search.md`. Koi signup, payment, API key ya full download nahi kiya.
- Current #9 free lead ab bhi public Kaggle raw-tick datasets hain; Dhan/Upstox sirf explicit user approval par authorized account route ho sakte hain. #9 100% WR claim unverified/rejected as proof; bot `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`.
- Substantive delivery commit: `53a7d0a2a45c61a9e35fb11b1f3fe317b4904a5f`; draft PR #1 branch `vibe/rulebook-72a178`.

## 2026-12-24 — Addyfu public 1-minute restoration for #9

- User ke maximum-available-data instruction par targeted public source `addyfu/zerodha-data` se **7 missing dates** ke hash-verified parquet files restore kiye. Raw parquet/ZIP scratch me rahe; repo me sirf manifests/derived ledgers hain.
- Naye exact contracts: 2026-09-28, 10-05, 10-12, 10-19, 10-26, 11-02, 11-09; har ek **385 bars** aur entry-close exact match. Combined coverage **36/37**, sirf **2026-11-16** uncovered.
- Official NSE F&O UDiFF bhavcopy: naye **7/7 daily high/low matches**, saare **8/8 target lots = 65** (including 2026-11-16). Source engine lot 75 in dates par confirm nahi hota.
- Naye 7 diagnostics: causal entry→peak→exit **6/7**; fixed-15m predetermined-entry diagnostic **7/7 positive before costs**, net **₹24,195 at 75 / ₹20,969 at official 65**. Combined 36: causal **28/36**; fixed-15m **36/36 positive before costs**, net **₹106,761 at 75 / ₹92,526.20 at 65**. Ye validation nahi hai.
- 2026-11-16 official EOD: high 124.00, low 42.00, close 60.20, last 44.90, lot 65; full intraday file ab bhi missing.
- Verifier: `python3 backtest/deep_otm/verification_8_9/scripts/verify_addyfu_results.py --stage` → **PASS**; raw hash verifier bhi **PASS**. #9 100% WR claim unverified/rejected as proof; bot `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`.
- Substantive delivery commit: `fb8c0132602e1a6f50810670e8ebeb6d60438900`; draft PR #1 branch `vibe/rulebook-72a178`.

## 2026-12-24 — VED Nov-16 restoration and 37-contract bounded diagnostic

- Bounded parallel metadata search completed **50 tasks / 20-worker pool / explicit timeouts**; no multi-GB raw archive downloaded. New public leads included `Ved-Aghera-15/dhan-nifty-sensex-options-1min` and addyfu minute releases.
- Hash-verified VED `data-v1` tar restored exact `NIFTY-Nov2026-25200-PE` for **2026-11-16**: **385 bars**, official NSE high/low **124.0/42.0** match, official lot **65**. Raw tar/JSON/CSV remain external.
- Combined #9 exact-contract diagnostic coverage is now **37/37**, with **0 uncovered claims**. Entry bar **37/37**, entry close exact **14/37**, entry in range **36/37**, causal entry→peak→exit **29/37**; timestamp causal counts **30/37, 29/37, 28/37** at −1/raw/+1.
- Fixed-15m predetermined-entry/different-exit diagnostic: **37/37 positive before costs**, net **₹108,542.25 at 75** / **₹94,069.95 at official 65**. This is not causal signal/fill/cost validation or proof of 100% WR.
- Addyfu minute file supplied Nov-16 Top-10 constituents (**360 bars/stock**). Unchanged engine pre-entry direction/breadth gate: **0/1 at −1, 0/1 raw, 1/1 at +1 minute**; `post_surge` and causal exits remain undefined.
- Verifier: `python3 backtest/deep_otm/verification_8_9/scripts/verify_ved_results.py --stage` → **PASS**; raw tar/member/options/official/minute hashes also **PASS**. Staged evidence: `harness/data/deep_otm_ved_verification.json`; memory: `memory/2026-12-24/deep-parallel-gap-search.md`.
- **Decision:** data-coverage gap for the 37 exact option claims is closed at diagnostic level, but #9 remains **unverified/rejected as proof**. Causal rules, all-session constituents, fills/costs, #8 authorized coverage and multi-instrument/OOS gates remain open. Bot **NOT_READY_NOT_APPROVED**.

## 2026-12-24 — Combined all-session Top-10 constituent diagnostic

- Bounded monthly restore completed **31 addyfu minute files / 295,757,751 bytes**, all release-digest verified. Ten mirror Top-10 parquet files (~60 MB) filled early missing sessions; raw files remain external.
- Combined mirror + addyfu sources cover **37/37 claimed sessions at file level**. **32 sessions** have at least one valid pre-entry evaluation; **2026-09-28** is partial; five early-entry sessions lack the required 30-minute warmup: **2026-02-23, 04-20, 06-29, 10-12, 10-19**. **17 shift failures** are preserved individually.
- Evaluated shifts: direction gate **15/31 (−1), 10/31 (raw), 13/32 (+1)**; velocity gate **0/31, 1/31, 1/32**; source-invariant diagnostic **0 pass in every shift**. Volume shock pass **4/30, 2/30, 3/31** where evaluable.
- Nine claimed dates overlap the source `is_traded=False` cash/no-trade list: **2026-03-09, 04-06, 05-11, 05-18, 05-25, 06-01, 06-08, 06-15, 07-27**. `is_traded=False` does not mean exchange holiday.
- Verifier: `python3 backtest/deep_otm/verification_8_9/scripts/verify_all_constituents.py --stage` and raw addyfu/mirror hash checks → **PASS**. Staged evidence: `harness/data/deep_otm_all_constituents.json`; memory: `memory/2026-12-24/deep-parallel-gap-search.md`.
- **Decision:** source-data coverage improved substantially, but #9 remains **unverified/rejected as proof**. Causal signal specification, early-warmup handling, ratchet exits, fills/costs, #8 authorized coverage and multi-instrument/OOS gates remain open. Bot **NOT_READY_NOT_APPROVED**.

## 2026-12-24 — New-sandbox resume bundle

- Root `RESUME.md` banaya: clone/checkout, read order, current snapshot, offline verifiers, targeted raw restore commands, rules aur delivery steps. Naya session chats ya purane `/tmp` scratch par depend NAHI karega.
- Naye recovery scripts add kiye: `restore_addyfu_minute.py`, `restore_mvignesh_top10.py`, `search_deep_gaps.py` aur `verify_resume_bundle.py`. Sanitized 50-task metadata results bhi `data/deep_parallel_search_results.json` mein store kiye; koi market-data rows/credentials/raw parquet commit nahi hue.
- `STATE.json`, `README.md`, `RESTORE.md`, `STRATEGY_REGISTER.md` aur `memory/README.md` resume guide se link hue; detailed log `memory/2026-12-24/new-sandbox-resume.md` mein hai.
- Verification: `python3 backtest/deep_otm/verification_8_9/scripts/verify_resume_bundle.py --stage` aur saare purane/naye raw/derived verifiers → **PASS**. Current resume-point aur next gates wahi rahenge: #9 causal signal/warmup/fills/costs, #8 authorized coverage, multi-instrument/OOS gate.

## 2026-12-24 — Continuous Bhairava real-data causal gate

- Naye sandbox mein raw restore aur portable scripts ke saath #9 ka strongest fail-closed diagnostic complete kiya. **43/43 traded+cash dates** load hue; **15,024 minutes** evaluate hue. Claimed entries **0/31 source-invariant pass**, **6/37 unevaluable** rahe. Other-minute invariant diagnostic **21 CE + 2 PE** minutes mile, lekin `post_surge`/Omega/ratchet/fills/costs missing hone ki wajah se ye executable signals nahi hain.
- Main **37/37 exact option contracts** ka naya raw replay committed derived metrics se exact match hua: causal entry→peak→exit **29/37**, entry close exact **14/37**. Fixed-15m sensitivity ko validation na mana; −1/raw/+1 outcomes **34 positive +3 unevaluable / 37 positive / 37 positive** hain.
- Source ke separate **28-row backup variant** ke liye full bounded required-column scan ke baad exact entry-close contracts sirf **13/28** mile; **15/28 unmatched** rahe. Covered 13 par ledger-range diagnostic 13/13 tha, lekin ye independent causal proof nahi hai.
- Source-internal reconciliation: main vs backup **27 common dates**, sirf **4/27 strike matches**, **0/27 peak**, **0/27 exit matches**. Backup/execution ek alag variant family hain. Main trade dates mein **9 dates** source cash/no-trade list se bhi overlap karti hain. Backup `post_surge` **21/28 present, 7/28 missing** hai.
- Eight NSE UDiFF ZIP downloads is round mein HTTP 502 hue; naya official rerun claim NAHI kiya, purana committed official derived evidence preserve hai.
- Decision: **#9 100% WR / 0% DD / +980.3% ROI unverified aur rejected as proof**. Bot **NOT_READY_NOT_APPROVED**, multi-instrument gate **NOT_MET**.
- Evidence: `backtest/deep_otm/verification_8_9/data/causal_gate/`, `data/source_audit/`, `harness/data/deep_otm_causal_gate.json`; verifier `verify_causal_gate.py` PASS. Detailed log: `memory/2026-12-24/causal-bhairava-real-data-gate.md`.

## 2026-12-26 — Reference verification and risk-adjusted ranking

- Reference links se rules/results nikaale gaye aur additional authorized raw data se bounded verification ki gayi.
- Options-lab ke independent rissin replay mein 0.75% OTM **76/79 wins (96.2% WR), +₹36,107.50 quoted** aur 1.00% OTM **79/79 wins (100% WR), +₹25,541.41 quoted / +₹26,457.52 roll** mile. Ye naked short-put selling results hain, option-buying proof ya live approval nahi.
- Last-30-minute OTM selling ka published after-cost result **−₹2,604** hai; wide condor ka latest Quantsapp result **86% WR** hai. Max-pain/Rs1 candidates partial rahe.
- Durable resume table: `memory/2026-12-26/reference-verification-ranking.md`; compact summary: `backtest/deep_otm/closest_to_100/reference_verification_summary.json`; central register entry: `STRATEGY_REGISTER.md` #13.
- Resume point ab is table se shuru hoga. Bot `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`. Agle kaam ke liye authorized complete raw chains aur 2–4 instrument validation chahiye.

## 2026-12-26 — Original-rule raw replay expansion

- Wide weekly condor ke original rules ko restored Kaggle NIFTY CSVs par replay kiya: **2021-10-01–2024-09-30, 153 trades, 140 net wins (91.50%), +₹10,442.03 net**. **150 overlapping trades** ke strikes/exit reasons match hue; **5 original-only + 3 replay-only** trades aur chhote price differences remaining hain, isliye full causal verification nahi maana.
- Rs1 expiry selling ke original rules rissin expiry-day chains par chalaye: reference period mein available **42 dates** mein se **41 trades**, **39 gross/net wins (95.12%)**, **+₹4,647.50 gross / +₹321.32 net**. Previous-close sensitivity **+₹4,628.00 gross / +₹301.88 net**. Last **10 reference-period expiry days** missing hain; source/timestamp sensitivity remaining hai.
- Last-30-minute OTM selling ka original-rule replay: **42 trades, 40 gross wins (95.24%)**, lekin sirf **1 net win**, **+₹1,248 gross → −₹3,119.04 net**. Ye after-cost rejection ko confirm karta hai; full 52-trade reference period abhi independently replay nahi hua.
- Max-pain probe mein pehle weekly/monthly OI mix ho raha tha; entry month ke contract filter ke baad **21 selected / 19 evaluable trades**, **19/19 wins**, **+₹15,565.88 fixed-65 net**, **16/19 causal max-pain/strike matches** mile. Full 60-trade claim abhi unverified hai. TradeMarkk entry-strike quotes/OI chains insufficient rahe.
- Compact derived evidence: `backtest/deep_otm/closest_to_100/reference_replay_expansion/`; ranking: `memory/2026-12-26/reference-verification-ranking.md`; machine summary: `backtest/deep_otm/closest_to_100/reference_verification_summary.json`.
- Bot **NOT_READY_NOT_APPROVED**; multi-instrument gate **NOT_MET**; deep-OTM/HLLP buying ka verified 95–100% candidate abhi nahi mila. Raw market data `/tmp` mein rahega; koi commit/push is round mein nahi kiya gaya.

## Resume point

Authoritative exact next step: `STATE.json` → `next_action`. Detailed session logs: `memory/2026-12-24/` and `memory/2026-12-26/`.
