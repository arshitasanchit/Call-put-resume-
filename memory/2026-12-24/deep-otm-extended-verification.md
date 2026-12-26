# Deep-OTM #8/#9 — extended bounded verification (2026-12-24)

## User request

Bhai ne #8 (p123) aur #9 (Bhairava) ke liye deep-dive karke genuine data se proof/stamp dhoondhne ko kaha. Main ne missing contracts aur actual-input sources dhoondhe; koi approval, live trade, payment, signup ya deployment nahi kiya.

## #8 p123 — focused source search

- Actual input symbols dekhe: 196 unique symbols; examples GME, AMC, MRNA, RIVN, SMCI, AFRM, PLUG, MSTR aur small-cap stocks.
- Focused HF queries: `GME options`, `AMC options`, `MRNA options`, `RIVN options`, `SMCI options`, `US stock options historical quotes`; inspected results did not provide a matching complete dataset.
- Authenticated GitHub repository search bhi check kiya; ThetaData API profile mili, lekin wo authorized paid/API data source hai, public historical quote dataset nahi. SPY/AAPL/TSLA alternatives actual inputs se match nahi karte.
- Existing offline cache result preserve kiya: 492 raw rows → 13 zero-quantity exclusions → 479 analyzed; 155 executed + 324 skipped; 37.4194% WR, −$14,435.00, PF 0.5209. Cache Greeks/OI zero hain.
- **Decision:** #8 ab bhi not independently verified. Authorized ThetaData/P123 coverage for actual symbols required. Search manifest: `backtest/deep_otm/verification_8_9/data/p123_public_data_search.json`.

## #9 option-contract coverage extension

Original bundle: `rissin/nse-options-intraday` covered 24 exact contracts through 2026-07-20; 13 claims uncovered.

Naya source: `manishbaliii/nifty-options-data/upstox_FINAL_COMPLETE.parquet`.

- Remote: 201,951,644 bytes; 19,250,778 rows; 19 row groups.
- LFS SHA256: `a0edf4f83645dbfbb54a5e85ebb62cd2e0706c4db9042cdfe0f2a2df7a583b91`.
- Sirf row groups 15–18 aur required columns padhe: **5 range requests / 39,239,541 bytes**. Full archive download nahi kiya.
- Exact naye contracts: 2026-07-27 (23850 PE), 2026-08-17 (24400 CE), 2026-08-24 (24200 PE), 2026-08-31 (24150 CE), 2026-09-21 (23550 CE).
- Combined coverage: **29/37 claims**, 375/385 bars per contract, through **2026-09-21**.
- Ab bhi uncovered: **2026-09-28, 2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09, 2026-11-16**.
- Raw option CSVs repo me commit NAHI kiye; compact restore manifest aur derived ledgers hain.

## #9 extended candle diagnostics

| Check | Extended result |
|---|---:|
| Entry bar found | 29/29 |
| Exact entry-close match | 7/29 |
| Entry inside entry-bar range | 28/29 |
| Peak inside post-entry bar | 28/29 |
| Exit inside post-entry bar | 29/29 |
| Causal entry→peak→exit range sequence | 22/29 |

Timestamp sensitivity causal sequences: **22/29 at −1 minute, 22/29 at raw time, 21/29 at +1 minute**.

Fixed-15m replay (predetermined ledger entry times, different exit rule, 75 quantity, before costs): **28/29, 29/29, 29/29 positive** at −1/raw/+1; net **₹60,416.25 / ₹82,566.00 / ₹70,117.50**. Ye validation NAHI hai.

## #9 constituent pre-entry diagnostic

- Unchanged `Top10ConstituentEngine` use kiya; raw Close/Volume hi use hue, engineered features nahi.
- Sessions: **2026-05-25, 2026-06-01, 2026-06-08, 2026-06-15**.
- Data: `opendataforresearch/nifty-50-stocks`, 40 CSVs (10 stocks × 4 sessions), 354 bars/stock/session. Kaggle metadata ke mutabik Yahoo Finance API se collected; third-party OHLCV, official NSE order-book evidence nahi.
- Byte/SHA256 manifest: `data/constituent_download_manifest.json`; raw CSVs external.
- Source direction/breadth gate:

| Entry variant | Pass |
|---|---:|
| −1 minute | 2/4 |
| Raw time | 1/4 |
| +1 minute | 1/4 |

Raw time par sirf **2026-06-01** pass hua; 2026-05-25, 2026-06-08, 2026-06-15 fail. Ye bounded warning hai, full backtest nahi.

`post_surge` ka causal definition source me missing hai. Isliye Omega, genuine signal entry, ratchet exit aur fills replay NAHI ho sakte. `post_surge` aur `omega` fields jaan-bojhkar blank chhod diye gaye.

## Verification and delivery

- `python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage` → **PASS** (original 24-contract bundle).
- `python3 backtest/deep_otm/verification_8_9/scripts/verify_extended_results.py --stage` → **PASS** (18 extended files, 29-contract coverage, constituent diagnostics).
- Portable scripts: `restore_manish_contracts.py`, `analyze_extended_bhairava.py`, `test_constituent_signals.py`, `verify_extended_results.py`.
- Staged evidence: `harness/data/deep_otm_verification_8_9_extended.json`.
- Delivery: existing draft PR #1, branch `vibe/rulebook-72a178`; substantive commit `b0d671bef07ce699085a007d0c1d4abc945db2af`.

## Resume point / gates

- #8: authorized ThetaData/P123 actual-input coverage.
- #9: complete exact-expiry chains for 8 uncovered claims; all-session raw Top-10 constituents including non-traded days; causal `post_surge`/signal/exit/ratchet rules; fill/cost evidence.
- Minimum 2 genuinely different instruments (preferably 4) with consistent results ab bhi required.
- **Proof/approval gates NOT PASS. Bot `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`.**
