# STRATEGY REGISTER — TESTS, COVERAGE AUR RESULTS

**Last updated:** 2026-12-25
**Purpose:** ek durable, ek jagah register jahan har strategy ke liye kya test hua, kaun sa data use hua, kya result aaya, kya limitation hai aur agla step kya hai — sab record rahe.

## Ongoing update rule

- Naya strategy, backtest, variant, holdout ya data-validation hone par is file ko update karo.
- Sirf best result overwrite NAHI karna; original, independent, raw/filled, aligned/raw aur holdout variants ko alag-alag retain karo.
- Har update ke saath relevant `memory/`, `STATE.json`, `CHECKPOINT.md` aur evidence folder bhi update karo.
- Har result ke saath period, data coverage, test type aur limitation likhna mandatory hai. Missing data ko invent NAHI karna.

## Quick register

| ID | Strategy | Test type | Coverage / status | Headline result | Capital note |
|---|---|---|---|---|---|
| 1 | options-lab expiry-put | Independent reimplementation + holdout | Index 2017–2026; rupee 2020–2026; some sessions missing | 92.54% rupee WR; +₹83,709.49; max DD ₹17,298.38 | Source approx. margin ₹1,07,264/lot plus tail buffer; ₹20,000 insufficient |
| 2 | expiry-morning-range-condor | Independent rerun + raw/filled OI sensitivity | Original full log; independent coverage has missing sessions | Filled: 81.25% WR; +₹28,431.88; max DD ₹7,578.92 | Approx. hedged margin ₹65,000/lot, not an actual margin calculation |
| 3 | weekly-atr-band-strangle | Bounded independent rerun + original-log comparison | 2021-10-01 through 2024-10-31 only | 82.39% WR; +₹42,358.38; max DD ₹4,107.50 | Approx. full option-selling margin ₹1,40,000/lot |
| 4 | Nifty-Algo-Engine TPMR | Unchanged source-code exact rerun | 888,302 public bars through explicit 2026-11-06 cutoff | 72.55% WR; +₹393,882.32/lot; max DD ₹125,560.32 | Risk reference 2× max DD = ₹251,120.65/lot plus actual margin/buffer |
| 5 | PSAR always-in-futures | Unchanged source with local adapter; aligned + raw variants | Bounded 2021-10-01 through 2024-10-31; partial sessions | Primary: 39.28% WR; +₹246,233.09; max DD ₹304,357.55 | Estimated margin ₹1.19–2.05 lakh/lot; ₹20,000 insufficient |
| 6 | expiry-lottery-option-buy | Original trade-log recomputation + bounded unchanged-source genuine-data chunk | Original NIFTY log 2021-10-14 through 2026-09-22; genuine chunk 2021-10-14 through 2021-12-30 (12 sessions) | Original: 16.6667% WR; −₹30,974.29. Chunk fixed_shift1: 6 trades, 0% WR, −₹3,833.24 (exact original match) | Chunk variants retain source fixed 65 × 2 = 130 and official NSE lot 50 × 2 = 100 |
| 7 | writer-flow-otm-buy | Original trade-log recomputation + bounded unchanged-source genuine-data chunk | Original NIFTY log 2021-10-01 through 2026-09-30; Q4 2021 chunk 2021-10-01 through 2021-12-30 (62 regular sessions) | Original: 38.6364% WR; +₹8,376.53. Chunk fixed_shift1: 68 trades, 39.7059% WR, +₹27,542.08 (59/68 exact matches) | Chunk fixed lot 65; official lot 50 variant +₹20,445.46 |
| 8 | p123 OTM puts | Unchanged-source offline cached rerun + parser/cache audit | US stocks 2020-11-23 through 2025-11-17; 492 raw rows, 13 zero-quantity exclusions, 155 executed / 324 skipped | 37.4194% WR; −$14,435.00; PF 0.5209; not independently verified | Source $100,000 paper capital; not NSE margin or live proof |
| 9 | bhairava-1dte-monday-555 | Claim/audit + raw 37-contract replay + 43-date continuous constituent scan + backup 28-variant reconciliation | Main 37/37 contracts; 43/43 traded+cash dates loaded, 15,024 minutes evaluated; claimed entries 0/31 invariant passes and 6/37 unevaluable; backup only 13/28 covered | 100% WR claim rejected as proof; main causal range sequences 29/37; backup 15/28 unmatched; source ledgers conflict | ₹20,000 ROI claim unverified; official NSE lot 65 and high/low verified for all 8 target dates; multi-instrument gate NOT MET |
| 10 | filtered-opening-range-option-buy | Original trade-log recomputation + two bounded unchanged-source genuine-data chunks | Original NIFTY log 2021-10-01 through 2026-09-30; initial Q4 chunk and HF multi-expiry Q4 diagnostic (61 in-window sessions) | Original: 41.5829% WR; −₹205,661.73. Initial fixed_shift1: 25 trades, +₹13,706.30 (12/41 exact). HF chain-completed fixed_shift1: 42 trades, +₹3,788.71 (16/41 price/time; coverage/IV/futures-limited) | Not deep OTM; neither chunk is full-period validation |
| 11 | swing-high-break-call | Original trade-log recomputation + two bounded unchanged-source genuine-data chunks | Original NIFTY log 2021-10-05 through 2026-09-29; initial Q4 chunk and HF multi-expiry Q4 diagnostic (61 in-window sessions) | Original: 40.6417% WR; −₹6,003.07. Initial fixed_shift1: 15 trades, −₹7,588.63 (15/18 exact). HF fixed_shift1: 18 trades, −₹8,333.14 (**18/18 exact**) | Not deep OTM; bounded negative result, no multi-instrument pass |
| 12 | tradeeasy-banknifty-100-claim | Public claim/issue audit + independent XLSX monthly-aggregate recomputation | BankNifty monthly aggregates 2017–2020 (48 months); no raw trade-level data | 47/48 profitable months = 97.92% monthly aggregate; Oct 2017 −₹2,055.75; 100% claim failed verification | No public rules, raw trades, costs, margin or multi-instrument evidence; research-only, not approved |

Detailed evidence links are below. These are historical research results, not live-trading proof or guaranteed returns.

---

## 1. options-lab — expiry-put

- **Source:** [options-lab repository](https://github.com/mevishalsonawane-ai/options-lab), especially [README](https://github.com/mevishalsonawane-ai/options-lab/blob/main/README.md) and [risk sizing](https://github.com/mevishalsonawane-ai/options-lab/blob/main/options_lab/strategy/sizing.py).
- **Test performed:** independent standard-library reimplementation of the 0.75% OTM expiry-day short-put rules, with parity-forward, nearest-strike selection, settlement window, dated lot handling and quoted costs. Last-30 rupee holdout also evaluated.
- **Coverage:** index 2017–2026; rupee 2020–2026. Zenodo is monthly/no-OI for early years; 2024 Nov–Dec is missing; 2026 has unavailable expiry days and skipped rows.
- **Index result:** **369 trades, 343 wins / 26 losses, 92.95% WR, +1,607.87 points, max DD 306.18 points**.
- **Rupee result:** **335 trades, 310 wins / 25 losses, 92.54% WR, +₹83,709.49, max DD ₹17,298.38, worst −₹11,800.90**.
- **Last-30 rupee holdout:** **86.67% WR, +₹5,366.92**; train WR was 93.11%. Result is regime-dependent; 2022 was net negative.
- **Capital:** source sizing cites approximately **₹1,07,264 exchange margin/lot**, plus enough free cash for tail loss. ₹20,000 cannot fund the standard one-lot position.
- **Register status:** shortlisted for further OOS/paper validation; not live-trading proof.
- **Evidence:** `backtest/options_lab/` and `backtest/options_lab/RESULTS.md`.

## 2. expiry-morning-range-condor

- **Source:** [all-common-nifty-strategy-backtests](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/expiry-morning-range-condor).
- **Test performed:** independent rerun with HF OI forward-filled variant, raw-OI sensitivity, and comparison against the original trade log.
- **Coverage:** original log covers 2021-10-01 through 2026-09-30. Independent review examined 261 candidate sessions: 157 Kaggle, 92 HF, 12 missing/incomplete. Common-date comparison uses 95 dates.
- **Original result:** **107 trades, 81.31% WR, +₹30,725.91, max DD ₹7,570.49**.
- **Independent filled result:** **96 trades, 78 wins / 18 losses, 81.25% WR, +₹28,431.88, max DD ₹7,578.92**.
- **Raw-OI sensitivity:** **69 trades, 79.71% WR, +₹16,872.41**.
- **Common 95 dates:** both **82.11% WR**; independent **+₹29,124.14** versus original **+₹28,911.38**, difference **+₹212.76**.
- **Capital:** source lists approximate hedged margin **₹65,000/lot**, but explicitly not a margin calculation. Actual broker margin and loss buffer remain required.
- **Register status:** promising but validation is limited by missing sessions and OI cleaning assumptions.
- **Evidence:** `backtest/expiry_condor/` and `backtest/expiry_condor/RESULTS.md`.

## 3. weekly-atr-band-strangle

- **Source:** [weekly-atr-band-strangle](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/weekly-atr-band-strangle).
- **Test performed:** bounded independent rerun with futures ATR, parity-forward ATM selection, delta floor, VIX filter, stops, expiry walk and source costs; original log recomputed for comparison.
- **Coverage:** **2021-10-01 through 2024-10-31**. Full period through 2026-09-30 was not rerun because genuine F1 futures after 2024-10-31 are missing. One fail-closed skip: `2022-02-25`, previous VIX 31.98 > 30.
- **Independent result:** **159 trades, 131 wins / 28 losses, 82.39% WR, +₹42,358.38, max DD ₹4,107.50, worst −₹3,716.25**.
- **Original full log:** **241 trades, 80.91% WR, +₹39,348.16, max DD ₹29,102.44**.
- **Common 156 dates:** both **82.69% WR**; independent **+₹41,839.77** versus original **+₹36,893.69**; **120/156** common-date net P&Ls match exactly.
- **Capital:** source approximate full option-selling margin **₹1,40,000/lot** at NIFTY around 25,000; actual margin plus buffer required.
- **Register status:** bounded result only; full-period rerun remains data-blocked.
- **Evidence:** `backtest/weekly_strangle/` and `backtest/weekly_strangle/RESULTS.md`.

## 4. Nifty-Algo-Engine — TPMR

- **Source:** [Nifty-Algo-Engine](https://github.com/vnkthere2u/Nifty-Algo-Engine).
- **Test performed:** unchanged source-code rerun on public NIFTY 1-minute data; compact trade log and summary were compared byte-for-byte with the original.
- **Coverage:** **888,302 unique regular-session bars**, 2017-04-03 through the explicit **2026-11-06** research cutoff; 20 CSVs totaling 57,740,838 bytes.
- **Result:** **153 trades, 111 wins / 42 losses, 72.549% WR, +6,059.72802 points, +₹393,882.32 per 65-unit lot, PF 1.5692, max DD ₹125,560.32, worst −₹72,803.92**.
- **Out-of-sample 2023+:** **61 trades, 75.41% WR, PF 1.6241, +₹219,271.96**. In-sample 2017–2022: 92 trades, 70.65% WR, PF 1.5127.
- **Validation:** compact 153-trade log and `backtest_summary.json` reproduced exactly; hashes and year-wise analysis are in the TPMR bundle.
- **Capital:** source risk guidance is at least **2× max DD = ₹251,120.65/lot**, plus actual exchange/broker margin and buffer. `capital_per_trade=100000` is paper notional only.
- **Register status:** exact reproduction complete; futures basis, rollover and actual margin are not modelled, so not live proof.
- **Evidence:** `backtest/tpmr/` and `backtest/tpmr/RESULTS.md`.

## 5. PSAR always-in-futures

- **Source:** [psar-always-in-futures](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/psar-always-in-futures).
- **Test performed:** unchanged PSAR source called through a local F1/spot data adapter, with an inferred legacy timestamp alignment and a raw no-shift sensitivity. Original full and bounded logs recomputed.
- **Coverage:** bounded **2021-10-01 through 2024-10-31**. Genuine F1 after 2024-10-31 is missing. Nine F1 and fourteen spot sessions are partial/non-standard; 15 primary trades touch partial F1 sessions. Thirty-seven roll dates were checked against public NSE bhavcopy manifests.
- **Original full log:** **1,338 trades, 39.0882% WR, +₹696,044.96, max DD ₹301,325.44**.
- **Original bounded subset:** **835 trades, 39.4012% WR, +₹252,316.05, max DD ₹301,325.44**.
- **Primary aligned available-bar result:** **835 trades, 328 wins / 507 losses, 39.2814% WR, +₹246,233.09, max DD ₹304,357.55**.
- **Raw no-shift sensitivity:** **833 trades, 39.1357% WR, +₹172,763.89, max DD ₹331,177.20**.
- **Validation:** **720/835 exact trade-key matches** and **758/835 timestamp/side matches**; not byte-identical reproduction. Timestamp convention materially changes results.
- **Capital:** observed margin estimates **₹118,942–₹205,209/lot**; source approximate ₹195,000/lot. Risk reference 2× primary max DD = **₹608,715.10/lot**, plus actual margin/buffer.
- **Register status:** bounded available-bar/coverage-qualified result only; full-period and strict fail-closed rerun remain blocked.
- **Evidence:** `backtest/psar/` and `backtest/psar/RESULTS.md`.

## 6–11. Deep OTM leveraged option buying — research screen (2026-12-24)

**Screen result:** no verified high-WR deep-OTM buying candidate was found. This was source inspection, original trade-log recomputation, one unchanged-source offline cached rerun, and a claim audit—not an independent full-period NSE option-chain backtest. No live trade was executed.

### #6 expiry-lottery-option-buy

- **Source:** [sachin80d/all-common-nifty-strategy-backtests @ f604428](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/expiry-lottery-option-buy).
- **Rules/classification:** direct cheap OTM / expiry-day lottery buying; NIFTY weekly expiry afternoon entries with premium ≤ ₹10, 5× target or expiry.
- **Test/coverage:** original trade-log recomputation, 2021-10-14 through 2026-09-22.
- **Bounded genuine-data rerun:** unchanged source at commit `f604428` through a local data adapter; **12 NIFTY expiry sessions, 2021-10-14 through 2021-12-30**. Kaggle individual option/futures/spot CSVs plus official NSE F&O bhavcopy verification; raw CSVs/archives are not committed.
- **Chunk variants:** `fixed_shift0` 7 trades / 0 wins / −₹3,842.80; `fixed_shift1` 6 / 0 / −₹3,833.24; `official_shift0` 7 / 0 / −₹3,032.23; `official_shift1` 6 / 0 / −₹3,014.00. `fixed_shift1` exactly reproduces all **6/6** original window trades; `official_shift1` matches all 6 on time/side/prices/exit reason, with qty/net differing because official lot 50 replaces source fixed 65.
- **Timestamp sensitivity:** raw variants include an additional `2021-12-02` trade at `14:30:00`; F1 +1 moves first breakout to `14:31:00`, outside `ENTRY_END=14:30:00`, so it is excluded.
- **Official verification:** **13/13** traded-contract HIGH/LOW matches and **12/12** session near-month futures HIGH/LOW matches; derived lots are consistent with NSE lot **50**.
- **Result:** **108 trades, 18 wins / 90 losses, 16.6667% WR, −₹30,974.29 net, PF 0.5798, max DD ₹30,974.29, worst −₹1,342.12**.
- **Capital:** observed log margin ₹136–₹1,300; not a current exchange/broker margin quote. Integer-lot capital + costs + loss buffer is still required.
- **Status:** rejected for negative expectancy; not shortlisted. The bounded genuine chunk is also negative and does not change this decision; it is not full-period or multi-instrument validation.
- **Evidence:** `backtest/deep_otm/source/expiry_lottery.csv`, exact rules/backtest, `backtest/deep_otm/RESULTS.md`, bounded bundle `backtest/deep_otm/kaggle_nifty_genuine_chunk/`, and staged `harness/data/deep_otm_kaggle_nifty_chunk.json`.

### #7 writer-flow-otm-buy

- **Source:** [writer-flow-otm-buy @ f604428](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/writer-flow-otm-buy).
- **Rules/classification:** OTM buying based on writer flow; inspected evidence is near-the-money flow, so deep OTM is not proven.
- **Test/coverage:** original trade-log recomputation, 2021-10-01 through 2026-09-30.
- **Bounded genuine-data rerun:** unchanged source on 62 regular Q4 2021 sessions (2021-10-01 through 2021-12-30), with September futures warmup. `fixed_shift0`: 68 trades / 27 wins / +₹27,519.06; `fixed_shift1`: 68 / 27 / +₹27,542.08; `official_shift1`: 68 / 27 / +₹20,445.46.
- **Original comparison:** all 68 date/symbol pairs are present; **59/68 exact original matches** in fixed variants. Nine exit-price/time rows differ, including two leg-target exits one minute earlier in the Kaggle adapter.
- **Result:** **1,320 trades, 510 wins / 810 losses, 38.6364% WR, +₹8,376.53 net, PF 1.0031, max DD ₹218,965.23, worst −₹17,381.04**.
- **Capital:** observed log margin ₹299–₹47,678; actual margin and loss buffer must be calculated per contract.
- **Status:** research-only/high drawdown; not a deep-OTM pass. The bounded Q4 chunk is positive but does not establish full-period, OOS or multi-instrument validation.
- **Evidence:** `backtest/deep_otm/source/writer_flow_otm.csv`, exact source files, `backtest/deep_otm/genuine_nifty_candidates/`, and `harness/data/deep_otm_genuine_candidates.json`.

### #8 p123_options_backtesting

- **Source:** [craigmediaservices/p123_options_backtesting @ 79a687c](https://github.com/craigmediaservices/p123_options_backtesting/tree/79a687c885aca61b7311fb84cd46f661c22db096).
- **Rules/classification:** speculative OTM put buying on US stocks, 90–150 DTE and strikes 15–25% below price; asymmetric payoff with many small losses and few large wins.
- **Test/coverage:** unchanged source offline cached rerun; two runs had identical output hashes. Executed range 2020-11-23 through 2025-11-17.
- **Parser reconciliation:** raw input has **492 rows**; the source parser excludes **13 zero-quantity rows**, leaving **479 analyzed positions**. The 479 summary rows are exactly 155 executed + 324 skipped; the omissions are exactly the zero-quantity rows.
- **Genuine-data blocker:** the included ThetaData cache has 10,591 quotes, 136 of 196 input symbols and 199 quote dates; full coverage is absent. IV/delta/gamma/theta/vega/OI are all zero. Deep-dive public alternatives were paid/limited and did not provide authorized complete historical quotes/expirations/strikes for the actual input symbols. No new full genuine-data backtest is claimed.
- **Result:** **479 input positions, 155 executed, 324 skipped (67.6409%); 58 wins / 97 losses, 37.4194% WR, −$14,435.00 net, PF 0.5209**.
- **Drawdown methods:** source-reported **−$14,550.60 / −14.55%**; independent stable exit-date ordering **−$14,502.60 / −14.50%**; position-order **−$15,506.00**. These are kept separate because same-date ordering differs.
- **Capital:** source $100,000 is paper capital, not NSE margin or live-trading approval.
- **Status:** rejected for negative result and high skip rate; US-stock evidence is not an NSE/multi-instrument pass.
- **Evidence:** `backtest/deep_otm/source/p123_*`, cache hashes, `backtest/deep_otm/verification_8_9/`, `harness/data/deep_otm_verification_8_9.json`, and `backtest/deep_otm/RESULTS.md`.

### #9 bhairava-1dte-monday-555

- **Source:** [ca-manmohan/bhairava-1dte-monday-555 @ 4cb1612](https://github.com/ca-manmohan/bhairava-1dte-monday-555/tree/4cb16121fcf9bd97007f493777b5392062a8d2fb).
- **Claim:** README claims **100% WR (37/37), 0.00% max drawdown, +980.3% ROI on INR 20,000**.
- **Audit:** 37 selected Monday rows plus 15 separately listed non-traded rows; `pts_captured` differs from `exit_px - start_px` by more than 0.02 in **15/37 rows**.
- **Bounded real-data diagnostic (original):** third-party Upstox 1-minute candles from `rissin/nse-options-intraday` covered **24 exact contracts × 375 bars** through 2026-07-20; 13 claims remained uncovered in that bundle. Entry close exactly matched the ledger in **5/24**, entry price was inside the entry bar in **23/24**, and a candle-range entry → peak → exit sequence existed in **17/24**.
- **Extended bounded diagnostic:** a second public parquet added five exact contracts; its feed/provenance is not independently documented, giving **29/37 covered claims through 2026-09-21** (375/385 bars each), with **8 uncovered**: 2026-09-28, 2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09 and 2026-11-16. Extended entry close exact **7/29**, entry in bar **28/29**, peak in post-entry bar **28/29**, exit in post-entry bar **29/29**, and causal range sequence **22/29**. Timestamp causal counts are **22/29, 22/29 and 21/29** at −1/raw/+1. This remains a consistency diagnostic, not official fill proof.
- **Free public-source search (2026-12-24):** public `vaibhav9401/nifty-raw-ticks-2026-<date>` tick JSONL was found for **7 of the 8 uncovered dates**; 2026-09-28 returned HTTP 403. Time-sorted HTTP Range probes were bounded (41 requests / 23,592,960 bytes per probed entry minute); no full multi-GB file was downloaded or committed. Six exact target metadata records were recorded, but dataset lot 65 conflicts with source engine lot 75 and needs official NSE verification. Entry probes found some ledger-price matches but are not full-trade, causal-signal, fill/cost or 100% WR proof.
- **YouTube data-source follow-up (2026-12-24):** Upstox expired-instruments APIs require Upstox Plus; Dhan expired-options routes require account/API access and pricing/coverage verification. Free NSE bhavcopy is EOD-only and 15-minute Drive samples are insufficient for exact #9 1-minute replay. See `memory/2026-12-24/youtube-data-source-search.md`; no payment or signup performed.
- **Addyfu public 1-minute restoration (2026-12-24):** seven hash-verified public parquet files restored exact contracts for 2026-09-28, 10-05, 10-12, 10-19, 10-26, 11-02 and 11-09, each with 385 bars and exact entry-close matches. Combined coverage is **36/37**, with only 2026-11-16 uncovered. Official NSE UDiFF verifies **7/7 new high/low pairs** and **8/8 target lots = 65**. New seven causal sequences **6/7**; fixed-15m diagnostic **7/7 positive before costs** (₹24,195 at 75; ₹20,969 at 65). Combined causal sequences **28/36**; fixed-15m **36/36 positive before costs** (₹106,761 at 75; ₹92,526.20 at 65). This is not causal signal/fill/cost validation.
- **VED Nov-16 restoration (2026-12-24):** hash-verified `Ved-Aghera-15/dhan-nifty-sensex-options-1min` `data-v1` live-expiry tar restored exact `NIFTY-Nov2026-25200-PE` with **385 bars**; official NSE high/low **124.0/42.0** and lot **65** match. Combined exact-contract diagnostic coverage is now **37/37**, with **29/37 causal entry→peak→exit sequences** and timestamp counts **30/37, 29/37, 28/37** at −1/raw/+1. Fixed-15m predetermined-entry/different-exit diagnostic is **37/37 positive before costs** (₹108,542.25 at 75; ₹94,069.95 at official 65), not causal validation.
- **Nov-16 constituent diagnostic:** addyfu minute data supplied all ten Top-10 stocks with **360 bars each**. Unchanged engine pre-entry direction/breadth gate passed **0/1 at −1 minute, 0/1 raw and 1/1 at +1 minute**. `post_surge` remains undefined, so this is not a full signal replay.
- **Combined all-session constituent diagnostic (2026-12-24):** 31 digest-verified addyfu minute files (295,757,751 bytes) plus ten mirror Top-10 parquet files restore file-level data for **37/37 claimed sessions**. **32 sessions** have valid pre-entry evaluations; **2026-09-28** is partial; five early entries lack the required 30-minute warmup: **2026-02-23, 04-20, 06-29, 10-12, 10-19**. **17 shift failures** are preserved. Evaluated source-invariant diagnostic passed **0 shifts at −1/raw/+1**; direction gate **15/31, 10/31, 13/32**, velocity gate **0/31, 1/31, 1/32**. Nine claimed dates overlap the source cash/no-trade list; `is_traded=False` is not an exchange holiday.
- **Constituent pre-entry diagnostic:** unchanged Top-10 engine on raw Close/Volume for **2026-05-25, 2026-06-01, 2026-06-08 and 2026-06-15** (40 Kaggle CSVs, ten stocks/session; Yahoo Finance collected third-party data). Source direction/breadth gate passed **2/4 at −1 minute, 1/4 at raw time and 1/4 at +1 minute**. `post_surge` is not causally defined, so Omega and a genuine signal replay remain unavailable.
- **Continuous real-data gate (2026-12-24):** a fresh raw replay again covered **37/37** main contracts with **29/37** causal range sequences and exact agreement with committed derived metrics. A continuous **43-date traded+cash scan** evaluated **15,024 minutes**; claimed entries had **0/31** source-invariant passes and **6/37** were unevaluable. Other-minute invariant diagnostic passes (**21 CE + 2 PE**) are not signals because `post_surge`/Omega/ratchet/fills/costs are undefined.
- **Backup 28-row variant:** full bounded required-column scanning found exact entry-close contracts for only **13/28** rows; **15/28 remain unmatched**. The covered subset's **13/13** ledger-range sequences and positive fixed-15m diagnostics are not independent validation. Source reconciliation found only **4/27** main/backup strike matches on common dates, **0/27** peak and **0/27** exit matches; nine main dates also overlap the source cash list.
- **Remaining validation blocker:** exact option-contract and constituent source coverage is now **37/37 at file level**, but only **32 sessions** have valid pre-entry evaluations; five early entries lack warmup, one is partial, and causal `post_surge`/signal/exit/ratchet rules, fills and costs remain unavailable. The source has no complete causal raw-data → signal → entry → exit implementation; selected audit rows, predetermined entry times and a different fixed-15m replay are not causal proof.
- **CSV-recomputed audit fields (not independent proof):** 1-lot net ₹33,643.56; 20k net ₹196,058.72; CSV 24-lot field ₹823,535.50 and engine formula ₹790,055.50; all 37 wins / 0 losses. `pts_captured` differs from exit-minus-entry in 15/37 rows and `max_gain_pct < 45` in 22/37 rows.
- **Actual exit-based diagnostic:** using `(exit_px - start_px) * 75 - 65`, **37 wins / 0 losses, net ₹32,629.07, worst ₹115.00**. This is diagnostic only.
- **Status:** unverified and rejected as proof; bounded diagnostics cover **37/37 exact contracts and 37 constituent source sessions**, but only **32 sessions** have valid pre-entry evaluations and the evaluated source-invariant diagnostic passes **0 shifts**. Causal signals, ratchet exits, fills, costs, warmup handling and ROI remain unvalidated.
- **Evidence:** `backtest/deep_otm/source/bhairava_*`, `backtest/deep_otm/verification_8_9/`, `harness/data/deep_otm_verification_8_9.json`, `harness/data/deep_otm_verification_8_9_extended.json`, `harness/data/deep_otm_free_source_search.json`, `harness/data/deep_otm_addyfu_verification.json`, `harness/data/deep_otm_ved_verification.json`, `harness/data/deep_otm_all_constituents.json`, `harness/data/deep_otm_causal_gate.json`, `RESUME.md`, `backtest/deep_otm/verification_8_9/data/deep_parallel_search_results.json`, and `backtest/deep_otm/RESULTS.md`.

### #10 filtered-opening-range-option-buy

- **Source:** [filtered-opening-range-option-buy @ f604428](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/filtered-opening-range-option-buy).
- **Classification:** not deep OTM; source delta range 0.45–0.72.
- **Test/coverage:** original trade-log recomputation, 2021-10-01 through 2026-09-30.
- **Bounded genuine-data rerun:** unchanged source on 62 regular Q4 2021 sessions. `fixed_shift0`: 25 trades / 12 wins / +₹2,577.23; `fixed_shift1`: 25 / 16 / +₹13,706.30; `official_shift1`: 25 / 16 / +₹10,271.08.
- **Initial coverage/comparison:** F1 `+1` has **12/41 exact original matches** and 26 `no chain` sessions. Each daily Kaggle file has one expiry prefix.
- **HF chain-completed diagnostic:** 14 targeted HF files restore additional expiry labels for the bounded Q4 window. Fixed `shift1`: **42 trades, 23 wins / 19 losses, 54.7619% WR, +₹3,788.71 net, PF 1.0753, max DD ₹24,397.39**; fixed `shift0`: **42 trades, 18 / 24, −₹11,110.32**; official lot-50 `shift1`: **42 / 23 / 19, +₹2,457.08**. Only **16/41** original Q4 trades match on price/time in fixed `shift1`; full IV-rank history and original-lake VIX/futures remain unavailable. The stated window has **61** in-window sessions; the earlier 62 metadata count included 2021-12-31 outside the window.
- **Result:** **796 trades, 331 wins / 465 losses, 41.5829% WR, −₹205,661.73 net, PF 0.7919, max DD ₹241,349.36, worst −₹5,639.32**.
- **Status:** rejected for not being deep OTM and negative expectancy. The bounded chunk is a coverage-qualified diagnostic, not an exact full-period reproduction.
- **Evidence:** `backtest/deep_otm/source/filtered_orb.csv`, exact source files, `backtest/deep_otm/genuine_nifty_candidates/`, `backtest/deep_otm/hf_multi_expiry_q4/`, and `harness/data/deep_otm_hf_multi_expiry_q4.json`.

### #11 swing-high-break-call

- **Source:** [swing-high-break-call @ f604428](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/swing-high-break-call).
- **Classification:** not deep OTM; source delta 0.5.
- **Test/coverage:** original trade-log recomputation, 2021-10-05 through 2026-09-29.
- **Bounded genuine-data rerun:** unchanged source on 62 regular Q4 2021 sessions. `fixed_shift0`: 15 trades / 4 wins / −₹8,886.43; `fixed_shift1`: 15 / 5 / −₹7,588.63; `official_shift1`: 15 / 5 / −₹6,000.67.
- **Initial original comparison:** F1 `+1` has **15/18 exact original matches**. `2021-11-03`, `2021-12-02` and `2021-12-23` needed next-weekly chains absent from the one-expiry adapter. `avoid_0dte=False` gives 18 trades / 6 wins / −₹10,863.36 but is diagnostic only.
- **HF chain-completed result:** fixed `shift1` now gives **18 trades, 6 wins / 12 losses, 33.3333% WR, −₹8,333.14 net, PF 0.5887, max DD ₹9,901.30**, with **18/18 exact original Q4 matches on every field**. Fixed `shift0`: 17 trades / 5 wins / −₹8,876.53; official lot-50 `shift1`: 18 / 6 / 12, −₹6,606.03 with 18/18 price/time matches. This is a bounded exact Q4 reproduction, not full-period or multi-instrument validation.
- **Result:** **374 trades, 152 wins / 222 losses, 40.6417% WR, −₹6,003.07 net, PF 0.9819, max DD ₹42,751.75, worst −₹5,060.41**.
- **Status:** rejected for not being deep OTM and negative expectancy. The bounded chunk confirms negative results but is not full-period or multi-instrument validation.
- **Evidence:** `backtest/deep_otm/source/swing_break_call.csv`, exact source files, `backtest/deep_otm/genuine_nifty_candidates/`, `backtest/deep_otm/hf_multi_expiry_q4/`, and `harness/data/deep_otm_hf_multi_expiry_q4.json`.

### #12 tradeeasy-banknifty-100-claim

- **Source:** [TradeEasyWithMe repository](https://github.com/TradeEasyWithMe/Best-Banknifty-Option-Strategy-100-Successful-Strategy-With-backtested-results) and [open issue #1](https://github.com/TradeEasyWithMe/Best-Banknifty-Option-Strategy-100-Successful-Strategy-With-backtested-results/issues/1).
- **Test performed:** public repository/issue inspection and independent recomputation of the XLSX monthly aggregates. No independent option-chain backtest was possible because public causal rules and raw trade-level data are absent.
- **Coverage:** BankNifty monthly aggregates for 2017–2020, 48 monthly observations. The repository contains only README and XLSX; its forks contain the same two files.
- **Result:** 47 positive months and 1 negative month; **47/48 = 97.9167% ≈ 97.92% monthly aggregate**. October 2017 is **−₹2,055.75**. The “100% Successful” and “Every Month is a Profitable Month” claims are contradicted by the supplied sheet.
- **Issue evidence:** issue #1 is titled **“strategy not found”** and asks **“What is the strategy used to buy or sell”**; no public strategy rules or trade log were provided.
- **Capital:** not evaluated. Exact rules, lot/margin/cost inputs, raw trades, OOS results and multi-instrument evidence are missing.
- **Status:** research-only failed claim; not shortlisted for live trading. Multi-instrument gate **NOT_MET**; bot **NOT_READY_NOT_APPROVED**.
- **Data availability (2026-12-25):** targeted EOD restore covers **2015-01 through 2026-12** (144 files, 3,561,332 rows, 2,946 dates); six official NSE sample dates matched exactly with zero mismatches. Full 1-minute BankNifty options are available only for **2020–2024** packaged coverage plus limited rolling later data; pre-2020 full-chain intraday coverage was not found.
- **Evidence:** `backtest/deep_otm/closest_to_100/README.md` and `backtest/deep_otm/closest_to_100/data_coverage.json`. Raw XLSX and market data are not committed.

### Screened/rejected sources without verified deep-OTM buying evidence

| Source | Status | Reason |
|---|---|---|
| [ramanauday1561/commodities-trading PR #72](https://github.com/ramanauday1561/commodities-trading/pull/72) | negative evidence, not independent | PR reports 11-year 1 OTM skip-expiry-day result −0.48 points (−₹31); live 2-year result is not independent. |
| [pappala8/zero-hero](https://github.com/pappala8/zero-hero) | specification only | Inspected tree has no implementation or results. |
| [kinseyecommerce-alt/victor- PR #64](https://github.com/kinseyecommerce-alt/victor-/pull/64) | rule only | OTM buying grammar was added, but no verified deep-OTM performance result was inspected. |
| [lambdaclass/options_portfolio_backtester](https://github.com/lambdaclass/options_portfolio_backtester) | framework, not standalone NSE strategy | `deep_otm_put` is a SPY tail-hedge preset requiring external data. |
| [socials-zanskar/nubra-zero-hero-strategy-template](https://github.com/socials-zanskar/nubra-zero-hero-strategy-template) | template/no trades | Default signal returns no trades; no backtest evidence. |
| [mrigtrade/nifty_otm_option_screener](https://github.com/mrigtrade/nifty_otm_option_screener) | screener, not buying proof | Contains unverified option-selling regime claims. |
| [Aditya0049/NIFTY-OPTIONS-TRADING-AI](https://github.com/Aditya0049/NIFTY-OPTIONS-TRADING-AI) | option selling | ATM option selling, not deep-OTM buying. |
| [tanmayy20/bull-gan-backtest](https://github.com/tanmayy20/bull-gan-backtest) | multi-leg US structure | Not pure deep-OTM buying. |
| [Cao-YMGG/Zero-or-Hero](https://github.com/Cao-YMGG/Zero-or-Hero) | not verified here | SPY paper-trading repository, not verified NSE deep-OTM evidence. |
| [M0-AR/price-action-zero-to-hero-live-benchmark-2026](https://github.com/M0-AR/price-action-zero-to-hero-live-benchmark-2026) | equities, not options | Price-action equity benchmark. |

---

### #13 reference-verification-ranking

- **Date:** 2026-12-26.
- **Test type:** reference-link audit plus independent raw-data replays, original-rule adapters and cross-source quote checks for the high-WR candidate table.
- **Coverage:** options-lab 170 committed expiry sessions plus 79 rissin-covered sessions; corrected max-pain subset (19 evaluable of 21 selected); Rs1 and last-30-minute original-rule replays through 2026-07-21; wide condor restored raw replay for 2021-10-01 through 2024-09-30; Heston bounded subset. Raw market data remains outside the repository.
- **Result:** risk-adjusted research ranking is recorded in `memory/2026-12-26/reference-verification-ranking.md` and `backtest/deep_otm/closest_to_100/reference_verification_summary.json`. Options-lab 0.75% OTM: **76/79 wins (96.2% WR), +₹36,107.50 quoted** in the independent rissin replay; 1.00% OTM: **79/79 wins (100% WR), +₹25,541.41 quoted / +₹26,457.52 roll**. Follow-up: wide condor **153 trades, 91.50% net WR, +₹10,442.03** with 150 overlapping strike/exit-reason matches; Rs1 **41 trades, 39 gross/net wins (95.12%), +₹4,647.50 gross / +₹321.32 net**; last-30-minute **42 trades, 40 gross wins but 1 net win, +₹1,248 gross / −₹3,119.04 net**; corrected max-pain subset **19/19 wins, +₹15,565.88 fixed-65 net**, with full 60-trade verification still incomplete.
- **Capital:** no live-capital approval. Options-lab and max-pain/Rs1/last-30-minute candidates are option-selling structures with unbounded or full-margin risk, not deep-OTM buying proof. Actual margin, integer-lot capital and tail reserve remain required; ₹2,000–₹10,000 is insufficient for the standard one-lot selling positions discussed.
- **Limitations:** NIFTY-only research; partial coverage for several candidates; no minimum-two-instrument consistency test. Rs1 remains source/timestamp-sensitive and its last 10 reference-period expiry days are missing. Last-30-minute OTM selling is rejected after costs. Wide condor has eight unmatched trades and small price differences. Max-pain full 60-trade replay and TradeMarkk OI/entry coverage remain incomplete.
- **Status:** research-only. Bot **NOT_READY_NOT_APPROVED**; multi-instrument gate **NOT_MET**; no verified 95–100% deep-OTM/HLLP option-buying candidate.
- **Evidence:** `memory/2026-12-26/reference-verification-ranking.md`, `backtest/deep_otm/closest_to_100/reference_verification_summary.json`, `backtest/deep_otm/closest_to_100/reference_replay_expansion/`.

## Capital register — ₹20,000 question

Under the standard one-lot/backtest assumptions, **none of the original five strategies can be started live with only ₹20,000**. Deep-OTM candidates #6–#11 are also research-only and have no live-capital approval; their observed log margin fields are not current exchange/broker quotes. Paper trading or a separately researched smaller instrument/position would be a different execution test, not the original one-lot backtest. Actual exchange/broker margin and a loss buffer must be checked before any live capital decision.

## Research queue

1. **#1 options-lab:** further out-of-sample and paper validation; regime risk remains.
2. **#4 TPMR:** exact-reproduction backup; validate actual execution margin, basis and rollover before any live use.
3. **#2/#3:** complete missing data and repeat validation before upgrading status.
4. **#5 PSAR:** do not prioritize for live use until full F1 coverage, complete sessions and timestamp reconciliation are available.
5. **#6–#11 deep-OTM screen:** no candidate passed. #6 has a verified bounded 12-session genuine NIFTY chunk, still negative. #7/#10/#11 have initial bounded Q4 diagnostics; the HF multi-expiry bundle adds #11 an exact 18/18 Q4 reproduction (still negative) and #10 coverage-limited variants (timestamp-sensitive, not exact). #8 remains blocked pending authorized ThetaData/P123 coverage; #9 now has 37/37 exact-contract and constituent source coverage, but only 32 sessions have valid pre-entry evaluations and the evaluated source-invariant diagnostic passes 0 shifts; it remains unvalidated pending causal replay, warmup rules, official-lot/cost and execution inputs. Next research requires genuine full-period NSE deep-OTM option chains, causal replay, all sessions including non-traded days, skip rates, costs, OOS validation, and minimum two (preferably four) instrument tests. Do not promote a high-WR claim without raw trade logs and exit-based P&L.

## Multi-instrument and small-capital gate — before any bot

**Bot status: NOT READY / NOT APPROVED.** The following gate must pass before strategy finalization or bot development:

1. **Minimum two instruments, preferably four:** test the same finalized rules on at least two genuinely different instruments, ideally four. Record separate results and cross-instrument consistency/combined robustness. Results must be same/consistent in direction and broad WR/net/DD behaviour; exact identical rupee P&L is not required, but differences must be explained. More instruments provide better robustness; never hide a failing instrument. An index-only result cannot be generalized to stock options.
2. **Independent stock-options eligibility:** use genuine contract data for expiry, strike, lot multiplier, unit price/premium, margin, liquidity and costs. Missing contract fields fail closed.
3. **Actual capital calculation and integer lots:** `quantity = integer lots × lot multiplier`; required capital = `quantity × unit price/premium + applicable margin + brokerage/taxes + loss buffer`. ₹1,000, ₹2,000, ₹5,000 and ₹20,000 scenarios are valid for real trading only when the exchange/broker permits the integer quantity and margin. Fractional lots (for example 0.1 or 0.5 lot) are never assumed; if one whole lot plus margin and costs exceeds the capital, the scenario is paper-trading-only. Worked example: 1 lot = 100 units and premium = ₹10/unit means one whole lot costs ₹1,000 before charges; ₹1,000–₹5,000 cannot buy 0.1/0.5 lot, and a ₹10,000 one-lot contract cannot be bought with ₹1,000–₹5,000. A ₹1 favourable/adverse unit move changes P&L by `integer lots × lot multiplier × ₹1` before costs. Higher lot value can increase both profit and loss and does not guarantee a higher percentage return.
4. **Risk before leverage:** do not select an instrument solely for high lot value, low unit price or maximum leverage. Evaluate risk-adjusted capital efficiency, liquidity, maximum loss, tail reserve and data quality. Unbounded-loss positions require an explicit tail reserve.
5. **Bot gate:** finalized rules + minimum two instrument tests (preferably four) with same/consistent results + out-of-sample/holdout + costs + capital/risk validation + complete data coverage + independent verification. No bot development, deployment or live-ready claim before this gate.

### High-notional / low-premium leverage concept — research hypothesis

User requested that this concept be tested first. It is recorded as a **research/backtest hypothesis only**, not a live-trading approval:

- A candidate screen may include contracts with high underlying lot notional value and low unit premium because this can create high leverage and a low premium outlay.
- This does **not** guarantee profit or low risk. P&L for a unit premium move is `integer lots × lot multiplier × premium change`; the opposite move can lose the entire premium plus costs.
- Worked example: 1 lot = 100 units and premium = ₹0.10/unit means one whole lot costs ₹10 before charges. A move to ₹0.20 can make ₹10/lot; a move to ₹0 can lose ₹10/lot.
- Underlying lot value and option premium do not move at the same rate; strike, expiry, IV, delta/gamma and liquidity also matter.
- Every test must still pass integer-lot capital, applicable margin, costs, maximum-loss/tail-reserve, liquidity, genuine-data and multi-instrument consistency gates. Missing required data fails closed.
- Real-money trading remains **NOT_READY_NOT_APPROVED** until all bot-ready gates pass.

### Current gate status

| Candidate | Current evidence | Multi-instrument gate |
|---|---|---|
| #1 options-lab | NIFTY expiry options research | **NOT MET — 2–4 instrument consistency tests pending** |
| #2 condor | NIFTY expiry options research | **NOT MET — 2–4 instrument consistency tests pending** |
| #3 strangle | NIFTY weekly options research | **NOT MET — 2–4 instrument consistency tests pending** |
| #4 TPMR | NIFTY index signals / futures or deep-ITM execution research | **NOT MET — 2–4 instrument consistency tests pending** |
| #5 PSAR | NIFTY futures research | **NOT MET — 2–4 instrument consistency tests pending** |
| #6 expiry-lottery | NIFTY original-log + bounded 12-session genuine chunk; negative expectancy | **NOT MET — rejected; no multi-instrument test** |
| #7 writer-flow OTM | NIFTY original-log + bounded Q4 genuine chunk; positive but timestamp/coverage limited | **NOT MET — research only** |
| #8 p123 OTM puts | Partial US-stock offline cache + 492→479 parser/cache audit; public alternatives inspected; no new full genuine backtest | **NOT MET — not NSE or multi-instrument evidence** |
| #9 Bhairava | raw 37-contract replay + 43-date continuous scan (0/31 claimed-entry invariant passes, 6 unevaluable) + backup 13/28 coverage; causal inputs and execution evidence still missing | **NOT MET — unverified claim rejected as proof** |
| #10 filtered ORB | NIFTY original-log + initial and HF chain-completed Q4 diagnostics; timestamp/coverage-limited / not deep OTM | **NOT MET — rejected** |
| #11 swing break call | NIFTY original-log + HF Q4 diagnostic; 18/18 exact but negative / not deep OTM | **NOT MET — rejected** |

## New-test registration template

```text
Date:
Strategy / variant:
Test type (independent / unchanged-source / trade-log recomputation):
Data source and exact coverage:
Instruments tested (minimum 2, preferably 4; list underlying, expiry, strike, lot multiplier, unit price for each):
Result per instrument and cross-instrument consistency (trades, wins/losses, WR, net, max DD, worst trade; explain differences):
Actual quantity × price/premium + margin + costs + loss buffer:
Small-capital scenario and whether exchange/broker quantity is permitted:
Limitations and skipped sessions:
Evidence path / verification command:
Multi-instrument gate passed? Bot-ready gate passed?
Next action:
```
