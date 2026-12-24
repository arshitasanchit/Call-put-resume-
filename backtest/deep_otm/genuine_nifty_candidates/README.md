# Genuine NIFTY candidate chunk — #7, #10, #11

Bounded unchanged-source backtests on genuine Kaggle NIFTY 1-minute option/futures/spot CSVs for **2021-10-01 through 2021-12-30**, with September 2021 futures warmup. This is a coverage-qualified research chunk, not full-period, multi-instrument, OOS, or live-trading proof.

## Included candidates

- **#7 writer-flow-otm-buy** — unchanged source rules; OI flow, ATR stops/targets, costs and source fixed-lot/official-lot variants.
- **#10 filtered-opening-range-option-buy** — unchanged source rules; ORB, Greeks, IV/VIX filters, exits and costs. It is not deep OTM (source delta 0.45–0.72).
- **#11 swing-high-break-call** — unchanged source rules; swing structure, 0.5-delta call selection and exits. It is not deep OTM (source delta 0.5).

## Data and coverage

- Kaggle dataset: `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024`.
- **210 targeted raw files**: 189 Q4 NIFTY option/futures/spot files plus 21 September 2021 NIFTY futures warmup files; 154,393,766 bytes total.
- **62 regular Q4 sessions** included. `2021-11-04` is a partial Muhurat session and is excluded fail-closed.
- `data/input_manifest.json` contains every source URL, byte count and SHA256. Raw CSVs are **not committed**.
- Each daily option file contains only one expiry prefix. Next-weekly chains are unavailable; this affects #10 rollover sessions and three #11 expiry-day original trades.
- IndiaVIX is the repo's daily HF-decoded series, not the original intraday data-lake VIX. #10's full 252-sample IV-rank history is not available; the source's available-history behavior and skip counts are retained.
- `fixed` variants use the source fixed lot 65, matching the original logs. `official` variants use lot 50 as a separate assumption; lot 50 was officially verified in the earlier 12-session #6 chunk, not re-verified for every Q4 date here.
- Timestamp variants shift **only F1 futures** by `+1 minute`; option-chain and spot timestamps remain unshifted.

## Results

See `RESULTS.md` for complete tables, original-log match counts and skip ledgers. The short version:

- #7 fixed F1 `+1`: **68 trades, 27 wins / 41 losses, 39.7059% WR, +₹27,542.08 net**.
- #10 fixed F1 `+1`: **25 trades, 16 wins / 9 losses, 64.0000% WR, +₹13,706.30 net**, but only 12/41 original trades match exactly and 26 sessions are `no chain`.
- #11 fixed F1 `+1`: **15 trades, 5 wins / 10 losses, 33.3333% WR, −₹7,588.63 net**; 15/18 original trades match exactly, with three expiry-day trades unavailable because next-weekly chains are missing.

## Reproduce

Restore raw files using `data/input_manifest.json`, then run from this directory with a temporary Python environment containing `pandas`, `numpy` and `scipy`.

```bash
cd backtest/deep_otm/genuine_nifty_candidates
export GENUINE_REPO="$(cd ../../.. && pwd)"
export GENUINE_DATA=/path/to/restored/q4
export GENUINE_OUTPUT=/tmp/genuine-results

python run_candidates.py writer-flow --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 0
python run_candidates.py writer-flow --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 1
python run_candidates.py writer-flow --start 2021-10-01 --end 2021-12-30 --lot-mode official --shift 1

python run_candidates.py filtered-orb --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 0
python run_candidates.py filtered-orb --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 1
python run_candidates.py filtered-orb --start 2021-10-01 --end 2021-12-30 --lot-mode official --shift 1

python run_candidates.py swing-break --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 0
python run_candidates.py swing-break --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 1
python run_candidates.py swing-break --start 2021-10-01 --end 2021-12-30 --lot-mode official --shift 1
python run_candidates.py swing-break --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 1 --avoid-0dte false

GENUINE_RESULTS="$GENUINE_OUTPUT" python compare_original.py
GENUINE_RESULTS="$GENUINE_OUTPUT" GENUINE_DATA="$GENUINE_DATA" python verify_results.py
```

Without raw data, the stored compact evidence can still be verified:

```bash
python verify_results.py
```

Expected final lines:

```text
VERIFIED: candidate metrics, original comparisons, coverage, and source hashes match
VERIFIED: 210 raw input files match manifests
```

The second line appears only when `GENUINE_DATA` is set.

## #8 and #9 status

- **#8 p123:** no new full genuine-data backtest was possible. The included ThetaData cache has 10,591 quotes, 136 of 196 input symbols and 199 quote dates; full coverage is absent. The earlier offline cached rerun remains a separate, limited result.
- **#9 Bhairava:** no genuine causal backtest was possible from the included files. The strategy needs Top-10 constituent 1-minute data and option chains for all sessions; only selected audit rows are present, with inconsistent fields. The 100% WR claim remains unverified and rejected as proof.

Multi-instrument gate remains **NOT MET** and bot remains **NOT_READY_NOT_APPROVED**.
