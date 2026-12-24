# Deep-OTM #8/#9 genuine-data verification — 2026-12-24

> Extended update: `deep-otm-extended-verification.md` records the later 29/37-contract coverage and four-session constituent diagnostic. The 24-contract/13-uncovered counts below are the preserved original bundle, not the latest resume state.

## Resume summary

User ke request par candidates #8 `p123_options_backtesting` aur #9 `bhairava-1dte-monday-555` ko deeply verify karne ki koshish ki. Pehle original repositories, source rules, audit ledgers aur missing causal inputs inspect kiye. Phir public data coverage search ki aur feasible bounded diagnostics chalaye. Koi full multi-GB clone, paid data purchase, signup, deployment ya live trade nahi hua.

## #8 p123 — result

- Raw `p123_input_positions.csv`: **492 rows**, 196 unique symbols.
- Source `csv_parser.py` filters `quantity <= 0`; **13 rows** are excluded. The remaining **479 rows** exactly match `p123_backtest_summary.csv`.
- Summary: **155 executed + 324 skipped = 479**, skip rate **67.6409%**. The previous 492-versus-479 question is resolved: all 13 omissions are zero-quantity rows, listed in `backtest/deep_otm/verification_8_9/data/p123_zero_quantity_rows.csv`.
- Existing offline cached output remains **58 wins / 97 losses, 37.4194% WR, −$14,435.00 net, PF 0.5209**. It is not a new independent full genuine-data backtest.
- Included cache: **10,591 quotes**, **136 symbols**, **199 quote dates**, PUT only. IV/delta/gamma/theta/vega/OI have **zero nonzero rows**. Only **318/479** analyzed entry dates and **162/479** exit dates have any same-symbol/date quote.
- Public Kaggle/HF/GitHub searches inspected actual-input symbols including GME, AMC, COIN, MSTR, PLUG, RIVN, AFRM, SMCI, AAL, HOOD, AA and INTC. TSLA/AAPL/NVDA/SPY alternatives do not match the actual p123 inputs. No inspected public dataset supplied complete authorized historical quotes for the actual input set.
- Status: **not independently verified**. Required next input: authorized ThetaData/P123 or equivalent complete coverage for the actual symbols, with genuine quotes/expiries/strikes/Greeks/OI as required, lot multipliers and costs.

## #9 Bhairava — data and diagnostics

### Data route

- HF dataset-server filter/search returned 502, so a bounded HTTP range Parquet reader was used instead of downloading the full file.
- Source: `rissin/nse-options-intraday`, `upstox_intraday/NIFTY/NIFTY_2026.parquet`.
- Remote metadata: **394,805,617 bytes**, **40,177,780 rows**, **39 row groups**; observed date maximum **2026-07-21**.
- Only footer plus selected row-group columns were fetched: **20 range requests / 160,871,738 bytes**. Derived ledgers and a compact restore manifest with raw-file hashes are committed; raw 1-minute CSVs and the remote archive are not committed.
- Dataset README identifies Upstox-collected third-party candles; OI/settlement are unavailable for these rows. This is not official NSE fill evidence.

### Coverage and findings

- Holiday-aware expiry mapping was built from the EOD calendar. Exact claimed contracts were indexed by `(date, expiry, strike, option_type)`.
- **24 exact contracts** were recovered, each with **375 one-minute bars**, covering **2026-01-05 through 2026-07-20**. **13 claims** remain uncovered and fail closed.
- On covered contracts:
  - entry bar found **24/24**;
  - ledger entry exactly equals entry-bar close **5/24**;
  - ledger entry inside entry-bar high/low **23/24**;
  - ledger entry inside adjacent ±1-minute bar **24/24**;
  - ledger peak inside a post-entry bar high/low **23/24**;
  - ledger exit inside a post-entry bar high/low **24/24**;
  - candle-range entry → peak → exit sequence **17/24**.
- Seven covered ledgers lack that causal range sequence: **2026-01-05, 2026-02-02, 2026-02-16, 2026-04-06, 2026-05-04, 2026-05-11, 2026-07-13**. This is a consistency warning, not an official fill disproof.
- Timestamp sensitivity: causal sequences **17/24 at −1 minute, 17/24 raw, 16/24 at +1 minute**. Exact entry-close matches are **0/24, 5/24, 0/24** respectively.
- A separate fixed-15-minute close replay on the covered subset gives **24/24 positive trades, +₹74,004.75 net before costs** at 75 quantity. It uses predetermined ledger entry times and a different exit rule; it does **not** validate signals, ratchet exits, fills, all sessions, or 37/37.

### Source ledger audit

- README claims **100% WR (37/37), 0% max drawdown, +980.3% ROI on INR 20,000**.
- Engine arithmetic from the selected CSV reproduces **₹33,643.56** one-lot fields and **₹196,058.72** 20k fields, but uses `pts_captured` rather than actual exit-minus-entry.
- `pts_captured` differs from `exit_px - start_px` by >0.02 in **15/37 rows**.
- `max_gain_pct < 45` in **22/37 rows**, conflicting with the README 45%+ mandate if it applies to the same ledger.
- CSV 24-lot field is **₹823,535.50**; the engine formula gives **₹790,055.50**. Both are retained as separate ledger calculations, not independent proof.
- Actual exit-based diagnostic `(exit_px - start_px) * 75 - 65` remains **37 wins / 0 losses, net ₹32,629.07, worst ₹115.00**, but is selected-ledger arithmetic only.
- Source engine reads the selected CSV and prints hardcoded 100% WR/0 DD statements; it does not provide a complete raw-data → signal → entry → exit replay. Raw Top-10 constituent 1-minute data, complete exact-expiry chains for all 37 claims, causal `post_surge`/entry/exit rules and non-traded sessions remain required.

## Verification and delivery

Bundle: `backtest/deep_otm/verification_8_9/`.

```bash
python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage
```

Verifier result:

```text
VERIFIED: 7 bundled derived data files match SHA256 manifests
VERIFIED: #9 24 exact contracts, 375 bars each, comparison and timestamp diagnostics
VERIFIED: #8 492 raw rows = 479 analyzed + 13 zero-quantity exclusions; 155 executed + 324 skipped
STATUS: #8 not independently verified; #9 100% WR claim unverified and rejected as proof; bot NOT_READY_NOT_APPROVED
```

Central generator also run:

```bash
python3 backtest/deep_otm/recompute_metrics.py
```

Staged evidence: `harness/data/deep_otm_verification_8_9.json` and regenerated `harness/data/deep_otm_research.json`.

## Exact resume point

- `last_exp`: `deep-otm-verification-8-9`.
- `next_exp`: `authorized-genuine-data-and-second-instrument-validation`.
- #8 needs authorized ThetaData/P123 coverage for actual input symbols.
- #9 needs raw Top-10 constituent data, complete exact-expiry chains for every claimed session, causal signal/exit implementation and fill/cost evidence.
- Multi-instrument gate remains **NOT MET** (minimum 2, preferably 4 genuinely different instruments). Bot remains **NOT_READY_NOT_APPROVED**. No live trading or deployment.
