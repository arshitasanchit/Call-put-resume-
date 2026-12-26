# HF multi-expiry Q4 2021 diagnostic — #10 and #11

Bounded unchanged-source backtests using public genuine NIFTY option chains, futures and spot data. The local adapter changes data loading only; source entry, exit, Greeks, costs and position rules are unchanged. This is research evidence, not full-period, out-of-sample, multi-instrument or live-trading proof.

## What was recovered

Hugging Face `thetrademarkk/india-index-options-1m` files named by an expiry also contain preceding sessions for that contract. Fourteen targeted files from 2021-10-07 through 2022-01-13 were downloaded and SHA256-verified against the existing weekly-strangle manifest. The NIFTY index parquet also matches its existing hash.

Overlapping current-expiry HF rows were checked against Kaggle: on the inspected sessions, including 2021-12-02, all 30,973 `(timestamp, symbol)` keys and OHLC values matched exactly. The merge keeps Kaggle rows authoritative for overlapping keys and uses HF for additional expiry labels. Exact duplicate HF rows are removed. The resulting 75 lookback days contain 3,655,189 rows and zero duplicate `(timestamp, symbol)` keys.

Raw parquet/CSV archives are **not committed**. `data/input_manifest.json`, `data/merge_manifest.json` and `data/coverage.json` record URLs, bytes, hashes, merge rules and coverage.

## Coverage and limitations

- In-window regular sessions: **61**, 2021-10-01 through 2021-12-30. The earlier metadata count of 62 included 2021-12-31 outside the stated end date; this bundle corrects that count.
- The 75-day coverage file also includes four September lookback days, 2021-12-31 and nine January 2022 days needed to resolve expiry labels.
- `2021-11-04` partial Muhurat session is excluded fail-closed.
- Only F1 futures timestamps are shifted in `shift1` variants; option-chain and spot timestamps remain unshifted.
- `fixed` variants use source lot 65. `official` variants separately assume NSE lot 50; lot 50 was officially verified in the earlier #6 chunk, not re-verified for every Q4 date here.
- IndiaVIX is the repository's daily HF-decoded series, not original intraday lake VIX. Full 252-sample IV-rank history and authorized original-lake futures/VIX are unavailable.
- The original strategy repository uses the companion `nsefo-lake`, whose README/SCHEMA requires authorized broker data and says market data is not committed. Therefore these public-data runs are labelled diagnostics, not byte-identical original-lake full-period reproductions.

## Results

See `RESULTS.md` for complete tables and skip ledgers.

- **#11 swing-high-break-call, fixed lot, F1 `+1`:** 18 trades, 6 wins / 12 losses, 33.3333% WR, −₹8,333.14 net, PF 0.5887, max DD ₹9,901.30. **18/18 original Q4 trades match exactly**, including prices, costs, quantity and margin. This restores the three previously missing next-weekly-chain dates in this bounded chunk.
- **#10 filtered-opening-range, fixed lot, F1 `+1`:** 42 trades, 23 wins / 19 losses, 54.7619% WR, +₹3,788.71 net, PF 1.0753, max DD ₹24,397.39. Only 16/41 original Q4 trades match on price/time; raw `shift0` is negative. It remains coverage/IV/futures-limited and is not deep OTM.
- #10 and #11 are both research-only. No candidate passes the multi-instrument or bot-ready gate.

## Reproduce

Use a temporary Python environment with `pandas`, `numpy`, `scipy` and `pyarrow`; no repository dependency files are changed. Restore the 210 Kaggle files using `../genuine_nifty_candidates/data/input_manifest.json` (repo path: `backtest/deep_otm/genuine_nifty_candidates/data/input_manifest.json`). Then run from this directory:

```bash
export GENUINE_REPO="$(cd ../../.. && pwd)"
export GENUINE_DATA=/path/to/restored/q4
export HF_DIR=/path/to/hf/files
export HF_DATA=/tmp/hf_multi_expiry_q4/combined
export GENUINE_OUTPUT=/tmp/hf_multi_expiry_results
export GENUINE_WORK=/tmp/hf_multi_expiry_work

python prepare_data.py --download --hf-dir "$HF_DIR" --kaggle-dir "$GENUINE_DATA/nifty_options" --output "$HF_DATA"

python run_candidates.py filtered-orb --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 0
python run_candidates.py filtered-orb --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 1
python run_candidates.py filtered-orb --start 2021-10-01 --end 2021-12-30 --lot-mode official --shift 1
python run_candidates.py swing-break --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 0
python run_candidates.py swing-break --start 2021-10-01 --end 2021-12-30 --lot-mode fixed --shift 1
python run_candidates.py swing-break --start 2021-10-01 --end 2021-12-30 --lot-mode official --shift 1

GENUINE_RESULTS="$GENUINE_OUTPUT" python compare_original.py
python verify_results.py
```

`prepare_data.py --download` downloads only the 14 HF option files and the NIFTY index sequentially with hash checks. Kaggle files must already be restored from their manifest. Omit `--download` to reuse verified local files.

Compact verification without raw archives:

```bash
python3 verify_results.py
```

With raw files available, the verifier also checks every hash:

```bash
HF_DIR="$HF_DIR" GENUINE_DATA="$GENUINE_DATA" python3 verify_results.py
```

Expected final lines:

```text
VERIFIED: candidate metrics, original comparisons, coverage, and source hashes match
VERIFIED: 61 in-window Q4 sessions; 75 lookback days; zero duplicate keys
```

## #8 and #9

- **#8 p123:** no new full genuine-data backtest. The included ThetaData cache is partial; public alternatives found during the deep-dive are paid or limited and do not provide authorized complete intraday quotes/expirations/strikes for the input positions.
- **#9 Bhairava:** no causal genuine backtest. HF `stocks_options/` contains sparse stock-option rows, not complete Top-10 constituent 1-minute underlying data and complete index chains. Candidate Kaggle constituent datasets do not supply Bhairava's exact constituent weights/signal implementation. Its 100% WR and 0% drawdown claims remain unverified and rejected as proof.

Bot status remains `NOT_READY_NOT_APPROVED`; multi-instrument gate remains **NOT MET**; no live trading is approved.
