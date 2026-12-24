# Addyfu public 1-minute restoration for #9 (2026-12-24)

## User request and source

Bhai ne zyada se zyada available data use karke kaam karne ko kaha. Targeted public search me [addyfu/zerodha-data](https://github.com/addyfu/zerodha-data) releases mile. Uske public options releases se **7 missing dates** ke small parquet files download kiye: 2026-09-28, 2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09. `2026-11-16` asset us release me absent tha.

Raw files scratch me hi rahe; repo me sirf URL/byte/SHA256 manifests aur derived ledgers hain. Source repo ka collector Zerodha-collected 1-minute OHLCV+OI bars batata hai; public release ka license/provenance independently verified nahi hai. Isliye ye **third-party candles**, official NSE fill evidence nahi hain.

## Exact contract coverage

Har naye date par strike/type ke candidates me sirf ek contract ka entry-bar close ledger `start_px` se exactly match hua. Ye selection diagnostic hai, independent signal selection nahi.

| Date | Exact contract | Expiry | Bars | Entry close exact |
|---|---|---|---:|---|
| 2026-09-28 | NIFTY26SEP22800PE | 2026-09-29 | 385 | Yes |
| 2026-10-05 | NIFTY26O0622550CE | 2026-10-06 | 385 | Yes |
| 2026-10-12 | NIFTY26O1322550PE | 2026-10-13 | 385 | Yes |
| 2026-10-19 | NIFTY26O1923000PE | 2026-10-19 | 385 | Yes |
| 2026-10-26 | NIFTY26OCT22650CE | 2026-10-27 | 385 | Yes |
| 2026-11-02 | NIFTY26N0323200PE | 2026-11-03 | 385 | Yes |
| 2026-11-09 | NIFTY26N0925050CE | 2026-11-09 | 385 | Yes |

Combined with previous extended bundle: **36/37 exact claims covered**, covered bars 375/385, uncovered sirf **2026-11-16**.

## Official NSE verification

NSE F&O UDiFF bhavcopy ke 8 target dates download kiye. Official rows me:

- Naye 7 contracts ke full-day high/low **7/7 exactly match** hue.
- Saare 8 target contracts ka `NewBrdLotQty` **65** hai, including 2026-11-16. Isliye source engine ka `LOT_SIZE=75` in dates par official lot se confirm nahi hota.
- 2026-11-16 official EOD: NIFTY26N1725200PE, expiry 2026-11-17, high **124.00**, low **42.00**, close **60.20**, last **44.90**, lot **65**. Intraday full-chain file ab bhi missing hai.

Official EOD high/low/lot verification fills, causal signals, exits ya costs ka proof nahi hai.

## Diagnostics — not strategy validation

Naye 7 contracts:

- Entry close exact **7/7**, entry in range **7/7**.
- Causal candle-range entry→peak→exit sequence **6/7** (`2026-10-12` fail).
- Fixed-15-minute replay, predetermined ledger entry aur different exit rule: **7/7 positive before costs**; net **₹24,195 at source 75 quantity**, **₹20,969 at official 65 quantity**.

Combined 36 covered contracts:

- Entry close exact **14/36**, entry in range **35/36**, entry near range **36/36**.
- Peak bar after entry **35/36**, exit bar after entry **36/36**, causal sequence **28/36**.
- Timestamp causal counts: **29/36 at −1 minute, 28/36 raw, 27/36 at +1 minute**.
- Fixed-15m diagnostic: **36/36 positive before costs**; net **₹106,761 at 75**, **₹92,526.20 at official 65**. Ye bhi predetermined entries/different exit ki wajah se validation nahi hai.

## Verification and reproduction

- Raw manifest: `backtest/deep_otm/verification_8_9/data/addyfu_download_manifest.json`.
- Official manifest: `backtest/deep_otm/verification_8_9/data/addyfu_official_manifest.json`.
- Derived manifest: `backtest/deep_otm/verification_8_9/data/addyfu_derived_manifest.json`.
- Combined summary: `backtest/deep_otm/verification_8_9/results/bhairava_addyfu_combined_summary.json`.
- Staged evidence: `harness/data/deep_otm_addyfu_verification.json`.
- Stage verifier: `python3 backtest/deep_otm/verification_8_9/scripts/verify_addyfu_results.py --stage` → **PASS**.
- Raw verifier with restored directories: `ADDYFU_PARQUET_DIR=/path/to/addyfu ADDYFU_OFFICIAL_DIR=/path/to/official python3 backtest/deep_otm/verification_8_9/scripts/verify_addyfu_results.py` → **PASS**.
- Portable analyzer: `ADDYFU_PARQUET_DIR=/path/to/addyfu ADDYFU_OFFICIAL_DIR=/path/to/official /path/to/python backtest/deep_otm/verification_8_9/scripts/analyze_addyfu_bhairava.py`.

## Resume point / gates

- #9 100% WR claim abhi bhi **unverified/rejected as proof**. Causal `post_surge`/signal/exit/ratchet implementation, all-session constituents, fills and costs ab bhi missing hain.
- Next: `2026-11-16` full exact-contract 1-minute data, causal replay, official-lot-based capital/cost model, aur minimum 2 genuinely different instruments (preferably 4) with OOS evidence.
- #8 p123 remains unverified pending authorized ThetaData/P123 actual-symbol coverage.
- Bot `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`; no live trading/deployment approved.

Substantive delivery commit: `fb8c0132602e1a6f50810670e8ebeb6d60438900`; draft PR #1 branch `vibe/rulebook-72a178`.
