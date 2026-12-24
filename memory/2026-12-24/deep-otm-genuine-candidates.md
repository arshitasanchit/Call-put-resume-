# 2026-12-24 — Candidates #7/#10/#11 genuine NIFTY Q4 chunk

## Request and scope

User asked for real-genuine-data results for candidates #7–#11 after #6. The work was split honestly:

- #7 writer-flow-otm-buy, #10 filtered-opening-range-option-buy and #11 swing-high-break-call were run with unchanged source rules through a local Kaggle adapter.
- #8 p123 and #9 Bhairava were checked for required raw inputs; missing coverage was not filled with invented data.

## Data restore and coverage

- Kaggle dataset: `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024`.
- Restored in bounded monthly chunks: **189 Q4 NIFTY option/futures/spot files** plus **21 September 2021 NIFTY futures warmup files**.
- Total: **210 files, 154,393,766 bytes**. Every file has URL, byte count and SHA256 in `backtest/deep_otm/genuine_nifty_candidates/data/input_manifest.json`.
- Evaluation coverage: **62 regular sessions, 2021-10-01 through 2021-12-30**. `2021-11-04` is a partial Muhurat session and was excluded fail-closed.
- Each daily option file contains one expiry prefix. Next-weekly chains are unavailable. IndiaVIX is the repo's daily HF-decoded series, not original intraday lake VIX.
- Raw CSVs are not committed.

## Adapter validation

- Source files are the exact files already registered under `backtest/deep_otm/source/`; helper files are the verified helpers from `kaggle_nifty_genuine_chunk/source/strategies/`.
- Initial zero-trade test exposed a mapping bug: Kaggle `oi` had to be renamed to source `OI`. Fixed and rerun.
- `scipy` and `pyarrow` were installed only in the temporary `/tmp/otm6/venv`; no repository dependency files were changed.
- Small tests validated the adapter against original logs before full Q4 runs.
- Timestamp variants shift **only F1 futures** by `+1 minute`; option-chain and spot timestamps remain unshifted.
- `fixed` variants use source lot 65, matching original logs. `official` variants use lot 50 as a separate assumption; lot 50 was officially verified in the earlier #6 chunk, not re-verified for every Q4 date here.

## Results

### #7 writer-flow-otm-buy

Original Q4: **68 trades, 27 wins / 41 losses, 39.7059% WR, +₹27,695.02 net, max DD ₹35,704.80, PF 1.2048**.

| Variant | Trades | Wins / losses | Net P&L | Max DD | Exact original matches |
|---|---:|---:|---:|---:|---:|
| `fixed_shift0` | 68 | 27 / 41 | +₹27,519.06 | ₹35,749.60 | 59/68 |
| `fixed_shift1` | 68 | 27 / 41 | +₹27,542.08 | ₹35,740.76 | 59/68 |
| `official_shift1` | 68 | 27 / 41 | +₹20,445.46 | ₹27,830.60 | 59 price/time |

All 68 original date/symbol pairs are present. Nine exit-price/time rows differ; two leg-target exits (`2021-10-06`, `2021-10-28`) are one minute earlier in the Kaggle adapter. The bounded chunk is positive but is not full-period, OOS or multi-instrument proof.

### #10 filtered-opening-range-option-buy

Original Q4: **41 trades, 23 wins / 18 losses, 56.0976% WR, +₹10,476.07 net, max DD ₹23,061.54, PF 1.2453**.

| Variant | Trades | Wins / losses | WR | Net P&L | Max DD | Exact original matches |
|---|---:|---:|---:|---:|---:|---:|
| `fixed_shift0` | 25 | 12 / 13 | 48.0000% | +₹2,577.23 | ₹9,706.00 | 3/41 |
| `fixed_shift1` | 25 | 16 / 9 | 64.0000% | +₹13,706.30 | ₹7,581.68 | 12/41 |
| `official_shift1` | 25 | 16 / 9 | 64.0000% | +₹10,271.08 | ₹5,875.62 | 12 price/time |

F1 `+1` skip output: `no chain=26`, `no strike passes filters=5`, `chase=1`, `no breakout=2`, `iv rank=1`, `gap=1`. Missing next-weekly/min-DTE chains and full IV-rank history make this a coverage-qualified diagnostic, not an exact reproduction. The strategy is not deep OTM.

### #11 swing-high-break-call

Original Q4: **18 trades, 6 wins / 12 losses, 33.3333% WR, −₹8,333.14 net, max DD ₹9,901.30, PF 0.5887**.

| Variant | Trades | Wins / losses | WR | Net P&L | Max DD | Exact original matches |
|---|---:|---:|---:|---:|---:|---:|
| `fixed_shift0` | 15 | 4 / 11 | 26.6667% | −₹8,886.43 | ₹10,775.04 | 0/18 |
| `fixed_shift1` | 15 | 5 / 10 | 33.3333% | −₹7,588.63 | ₹9,969.30 | 15/18 |
| `official_shift1` | 15 | 5 / 10 | 33.3333% | −₹6,000.67 | ₹7,744.88 | 15 price/time |
| `fixed_shift1_avoid0dte_false` | 18 | 6 / 12 | 33.3333% | −₹10,863.36 | ₹12,156.00 | diagnostic only |

The three original-only trades are `2021-11-03`, `2021-12-02` and `2021-12-23`; they require next-weekly contracts absent from the daily files. `avoid_0dte=False` uses the current expiry contract and is not the exact source variant. The strategy is not deep OTM.

## #8 and #9 blockers

- **#8 p123:** included ThetaData cache has **10,591 quotes, 136 of 196 input symbols and 199 quote dates**. Full coverage is absent. No new full genuine-data backtest is claimed. The earlier offline cached rerun remains separate: 155 executed / 324 skipped, 37.4194% WR, −$14,435.00, PF 0.5209.
- **#9 Bhairava:** only selected audit rows are present. Top-10 constituent 1-minute data and complete option chains are missing; 15/37 audit fields are inconsistent. The 100% WR claim remains unverified and rejected as proof.

## Files and verification

- Bundle: `backtest/deep_otm/genuine_nifty_candidates/`.
- Staged evidence: `harness/data/deep_otm_genuine_candidates.json` and updated `harness/data/deep_otm_research.json`.
- `recompute_metrics.py` now preserves the new candidate chunks when regenerated.
- `python3 backtest/deep_otm/genuine_nifty_candidates/verify_results.py` → **PASS**.
- `GENUINE_DATA=/tmp/otm6/q4 python3 backtest/deep_otm/genuine_nifty_candidates/verify_results.py` → **PASS**, including all 210 raw input hashes.
- `compare_original.py` reproduces `results/original_comparisons.json` byte-for-byte.
- Portable runner test on #11 reproduced the expected small-test trade.

## Resume point and gates

- Next action: restore missing next-weekly chains, full IV-rank history/original-lake VIX, full ThetaData coverage and Bhairava constituent data; then expand bounded tests only with complete inputs and identify a second genuinely different instrument.
- Multi-instrument gate: **NOT MET**. Bot: **NOT_READY_NOT_APPROVED**. No bot development, deployment or live trading is approved.
- Delivery: PR #1 branch `vibe/rulebook-72a178`; evidence commit `7a3e43fd8dbd74e99f44b66e934eb055bd698d73`. This memory update is the metadata commit. PR #17 targeted mirror remains a follow-up without a full old-repo clone.
