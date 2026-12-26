# Deep-OTM HF multi-expiry chain completion — 2026-12-24

## Milestone

- Found that Hugging Face `thetrademarkk/india-index-options-1m` files named by an expiry contain not only that expiry day but also the preceding sessions for that contract.
- Downloaded 14 targeted Q4 2021 files (2021-10-07 through 2022-01-13), each byte/SHA256 verified against `backtest/weekly_strangle/data/input_manifest.json`.
- Cross-checked overlapping current-expiry HF rows against the restored Kaggle CSVs: OHLC keys and values match exactly on the inspected sessions, including 2021-12-02 (30,973/30,973 rows). Kaggle rows are retained as authoritative for overlapping keys; HF supplies additional expiry labels. Exact duplicate HF rows are removed; final combined keys have zero duplicate `(timestamp, symbol)` keys.
- The NIFTY index parquet hash also matches the existing manifest: `613864738250107807354c17c7092986960220ac3062b830c65cc5f9ec16fcf7`.

## Bounded unchanged-source results

Coverage remains Q4 2021 regular sessions, 2021-10-01 through 2021-12-30, with the partial 2021-11-04 session excluded. This is not full-period, OOS, multi-instrument or live-trading proof.

- #11 swing-high-break-call, fixed lot and F1 `+1 minute`: **18 trades, 6 wins / 12 losses, 33.3333% WR, −₹8,333.14 net, PF 0.5887, max DD ₹9,901.30, worst −₹3,671.01**. All **18/18** original Q4 trades match exactly on date/time/side/symbol/qty/prices/costs/net/margin. This closes the three previously missing next-weekly-chain dates for this bounded chunk.
- #11 fixed raw `shift0`: 17 trades, 5 wins / 12 losses, −₹8,876.53; official lot 50 `shift1`: 18 trades, 6 / 12, −₹6,606.03, with all 18 price/time matches.
- #10 filtered-opening-range, chain-completed but still coverage/IV/futures-limited: fixed `shift1` **42 trades, 23 wins / 19 losses, 54.7619% WR, +₹3,788.71 net, PF 1.0753, max DD ₹24,397.39, worst −₹3,619.13**; fixed `shift0` **42 trades, 18 / 24, −₹11,110.32 net, PF 0.8161**; official lot 50 `shift1` **42 trades, 23 / 19, +₹2,457.08 net, PF 1.0631, max DD ₹18,887.00**. Only 16/41 original Q4 trades match on price/time in fixed `shift1`; this is not an exact original-lake reproduction.
- #10 remains not deep OTM (source delta 0.45–0.72). Full 252-sample IV-rank history and original-lake intraday VIX/futures semantics remain unavailable; do not promote the positive fixed-shift1 diagnostic into a pass.

## Root cause / data-lake finding

The original strategy repository's requirements point to `sachin80d/india-stockmarket-nse-sensex-future-options-datalake`. Its README/SCHEMA says market data is not committed and requires authorized Zerodha/Dhan/Upstox access. The lake contains current, next and month-end chains and vendor-specific bars. Public HF/Kaggle data can support bounded diagnostics, but cannot be claimed as a byte-identical original-lake full-period replay without the authorized inputs.

## #8 and #9 deep-dive status

- #8 p123: ThetaData remains the required source for the unchanged US-stock strategy. Public search found paid/limited alternatives and ThetaData's free historical EOD tier, but no authorized complete intraday quotes/expirations/strikes coverage for the input positions. No new full genuine backtest; existing partial-cache result remains separate.
- #9 Bhairava: HF `stocks_options/` contains sparse per-stock option rows, not complete Top-10 constituent 1-minute underlying data or complete index chains. Kaggle has candidate NIFTY-stock minute datasets, but Bhairava does not include the exact constituent weights/signal implementation needed for causal replay. Its 100% WR/0 DD claim remains unverified and rejected as proof.

## Pending

- Packaged the bounded scripts, URL/byte/SHA256 manifests, compact results and verifier under `backtest/deep_otm/hf_multi_expiry_q4/`; raw parquet/CSV archives are not committed.
- `prepare_data.py` reproduced the same 75-day/3,655,189-row coverage with zero duplicate keys; the packaged #11 fixed_shift1 trade log was byte-identical to the verified result.
- Compact verifier passes without raw data; with `HF_DIR` and `GENUINE_DATA`, all 14 HF files, NIFTY index and 210 Kaggle inputs also pass hash verification.
- Coverage correction: the stated Q4 window contains **61** in-window sessions; the earlier metadata count of 62 included 2021-12-31 outside the end date. The 75-day lookback file is retained for expiry-label resolution.
- Verify advertised tech-stack claims against official documentation/pricing; no signup, payment, DM, comment or app deployment.
- Update `STATE.json`, `CHECKPOINT.md`, `RESTORE.md`, `STRATEGY_REGISTER.md`, `JOURNEY.md`, `harness/data/` and PR #1 after evidence packaging.
- Substantive evidence delivery: PR #1 commit `236c66b5a85d751ac2f6be2feadfdba28c02aff1`; register, restore ledger, checkpoint, journey and STATE metadata are being updated in the following metadata commit.
- Bot remains `NOT_READY_NOT_APPROVED`; multi-instrument gate remains NOT MET; no live trading approved.
