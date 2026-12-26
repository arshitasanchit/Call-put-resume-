# 2026-12-24 — Candidate #6 bounded genuine NIFTY chunk

## Context and recovery

- Previous chat had completed the bounded #6 `expiry-lottery-option-buy` genuine-data work but stopped before the evidence commit; the sandbox reset then removed the uncommitted files and scratch data.
- This session recreated the bundle from the verified remote PR state, exact source commit and targeted public data restores. The old repository `arshitasanchit/-tradebot-call-put` was **not** fully cloned because it is about 13.3 GB.
- Source: `sachin80d/all-common-nifty-strategy-backtests` at commit `f604428801c86eeb5807e729c1ed82e035f24f4a`.
  - `backtest.py` SHA256: `77817fecfb968a33468a7e44c180cfbc4114d16c53149ff2777be5c7817a229d`.
  - `strategy.json` SHA256: `673b458be05b648cf5076202edf782af6278f4b96675319d26ff2106a9433808`.
- Strategy rules were unchanged. The local adapter changed only data loading.

## Data and coverage

- Kaggle dataset: `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024`.
- 36 individual Kaggle CSVs for 12 NIFTY expiry sessions, 2021 Q4; 28,599,536 bytes downloaded.
- 12 official NSE F&O bhavcopy files for independent HIGH/LOW and lot verification.
- Sessions: `2021-10-14`, `2021-10-21`, `2021-10-28`, `2021-11-03`, `2021-11-11`, `2021-11-18`, `2021-11-25`, `2021-12-02`, `2021-12-09`, `2021-12-16`, `2021-12-23`, `2021-12-30`.
- Raw CSVs/zips are not committed. `data/kaggle_input_manifest.json` and `data/official_input_manifest.json` contain targeted URLs, byte counts and SHA256 hashes.

## Exact variant results

| Variant | Lot / F1 timestamps | Trades | Wins / losses | Net P&L |
|---|---|---:|---:|---:|
| `fixed_shift0` | Source fixed 65 × 2 = 130 / raw | 7 | 0 / 7 | −₹3,842.80 |
| `fixed_shift1` | Source fixed 65 × 2 = 130 / F1 +1 minute | 6 | 0 / 6 | −₹3,833.24 |
| `official_shift0` | Official NSE lot 50 × 2 = 100 / raw | 7 | 0 / 7 | −₹3,032.23 |
| `official_shift1` | Official NSE lot 50 × 2 = 100 / F1 +1 minute | 6 | 0 / 6 | −₹3,014.00 |

Original #6 log in this window: **6 trades, 0 wins / 6 losses, −₹3,833.24**.

## Original-log comparison

- `fixed_shift1` exactly reproduces all **6/6** original trades: date, symbol, entry/exit time, side, entry/exit price, exit reason, qty and net P&L.
- `official_shift1` matches all **6/6** on entry/exit time, side, prices and exit reason. Qty/net differ because official NSE lot 50 replaces source fixed 65.
- Raw variants contain one additional trade: `2021-12-02`, `NIFTY02DEC2117400CE`, entry `14:30:00`; fixed net **−₹113.62**, official net **−₹98.29**.
- In the F1 +1 variant that day's first breakout is `14:31:00`, outside `ENTRY_END=14:30:00`, so the trade is excluded.
- **Correction to the earlier transcript claim:** raw has 7 trades; F1 +1 has 6. Do not claim 7 trades in both timestamp variants.

## Official verification

- `trade_checks=13`; `trades_with_official_match=13`; `trades_with_high_low_match=13`.
- `futures_rows_checked=36`; `futures_with_high_low_match=12`. Kaggle `NIFTY-I` matched official near-month FUTIDX HIGH/LOW on every session.
- Traded-contract derived lots: `49.5264`, `49.5265`, `49.6476`, `49.9898`, `50.0067`, `50.0445`, `50.1936`; per-session medians approximately `49.96–51.20`, consistent with NSE lot **50** after rounding.
- Official option `CLOSE` is settlement/last-trade semantics and was not incorrectly required to match the 15:29 Kaggle last price.

## Timestamp sensitivity ledger

| Date | Raw F1 first breakout | F1 +1 first breakout |
|---|---|---|
| 2021-10-14 | 14:04:00 | 14:05:00 |
| 2021-10-21 | 14:04:00 | 14:05:00 |
| 2021-10-28 | 14:00:00 | 14:01:00 |
| 2021-11-03 | 14:28:00 | 14:29:00 |
| 2021-11-11 | 14:10:00 | 14:11:00 |
| 2021-11-18 | none | none |
| 2021-11-25 | 14:25:00 | 14:26:00 |
| 2021-12-02 | 14:30:00 | 14:31:00 |
| 2021-12-09 | none | none |
| 2021-12-16 | 14:45:00 | 14:46:00 |
| 2021-12-23 | none | none |
| 2021-12-30 | none | none |

`2021-12-16` is outside the entry window in both variants. `2021-12-02` is inside only in the raw variant.

## Verification and files

- Bundle: `backtest/deep_otm/kaggle_nifty_genuine_chunk/`.
- Staged evidence: `harness/data/deep_otm_kaggle_nifty_chunk.json`.
- Standalone verifier: `python3 backtest/deep_otm/kaggle_nifty_genuine_chunk/verify_results.py`.
- Expected result: `VERIFIED: variant metrics, original comparisons, official checks, and source hashes match`.
- `source_manifest.json` covers 15 source files; do not edit listed scripts without regenerating hashes and rerunning the verifier.

## Decision and resume point

- The bounded chunk is negative and confirms the original-log recomputation for the six common trades. #6 remains **rejected for negative expectancy / research only**.
- This is not a full-period backtest, not OOS validation, not multi-instrument validation and not live-trading proof.
- Multi-instrument gate: **NOT MET**. Bot: **NOT_READY_NOT_APPROVED**. No bot development, deployment or live trading is approved.
- Next action: expand bounded genuine NIFTY weekly chunks only for #6 diagnostics and identify a second genuinely different instrument with complete genuine contract data for the required minimum-two (preferably four) instrument gate.
- Delivery: PR #1 branch `vibe/rulebook-72a178` in `arshitasanchit/Call-put-resume-`; evidence commit `38d3867a47e62c58249f8c0cf5c19f5248c052da`. This memory update is the metadata commit. PR #17 targeted mirror under `resume/` remains a follow-up without a full old-repo clone.
