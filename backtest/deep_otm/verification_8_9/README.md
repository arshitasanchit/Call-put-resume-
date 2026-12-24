# Candidates #8/#9 — bounded genuine-data verification

Research date: 2026-12-24  
Bot status: **NOT_READY_NOT_APPROVED**  
Multi-instrument gate: **NOT MET**

## Bottom line

- **#8 `p123_options_backtesting`: not independently verified.** The existing offline cached result is negative, but it is not a new full genuine-data backtest. The source cache is partial and its IV, delta, gamma, theta, vega and open-interest fields are all zero.
- **#9 `bhairava-1dte-monday-555`: 100% WR claim remains unverified and is rejected as proof.** Genuine third-party 1-minute candles allowed a bounded diagnostic on 24 exact contracts, but they did not validate the signal engine, ratchet exits, fills, all 37 sessions, or the claimed ROI.
- No live trading, bot deployment, payment, signup, or promotional action was performed.

## #8 p123 audit

The raw input contains **492 rows**. The source CSV parser removes **13 rows with quantity <= 0**, leaving **479 analyzed positions**. The backtest summary contains exactly those 479 rows: **155 executed + 324 skipped = 479**, skip rate **67.6409%**. The 13 omitted rows are exactly the zero-quantity rows; they are listed in `data/p123_zero_quantity_rows.csv`.

Existing offline cached output remains:

- 58 wins / 97 losses
- 37.4194% win rate
- −$14,435.00 net
- PF 0.5209

This is an unchanged-source offline cache result, not independent market-data validation. The cache has 10,591 quote rows, 136 symbols and 199 quote dates, but only PUT rights. IV/delta/gamma/theta/vega/OI have zero nonzero rows. Only 318/479 analyzed entry dates and 162/479 exit dates have any same-symbol/date quote in the cache.

Public Kaggle/HF/GitHub searches were inspected for the actual input symbols, including GME, AMC, COIN, MSTR, PLUG, RIVN, AFRM, SMCI, AAL, HOOD, AA and INTC. TSLA/AAPL/NVDA/SPY alternatives do not match the actual p123 inputs. The historicaldata.net sample also does not match them. No paid data was purchased.

See `results/p123_audit.json` for the machine-readable reconciliation and cache profile.

## #9 Bhairava bounded real-data diagnostic

Source market data: `rissin/nse-options-intraday`, `upstox_intraday/NIFTY/NIFTY_2026.parquet`, documented as Upstox-collected 1-minute candles. This is third-party candle data, not official NSE order-book or fill evidence. The remote file is 394,805,617 bytes with 40,177,780 rows; its observed dates end on 2026-07-21. HTTP range requests were used for the footer and selected row-group columns; 160,871,738 bytes were downloaded rather than the full file. OI and settlement fields are documented as unavailable for these intraday rows and were not used.

The derived coverage ledger records **24 exact claimed contracts**, each with **375 one-minute bars**, covering 2026-01-05 through 2026-07-20. The other **13 claimed sessions** remain uncovered by the exact required contract and fail closed. Raw 1-minute CSVs are not committed; `data/bhairava_contract_manifest.json` records remote row groups, row indices, byte counts and SHA256 hashes for authorized restore.

Results on the 24 covered contracts:

| Check | Result |
|---|---:|
| Entry bar found | 24/24 |
| Ledger entry exactly equals entry-bar close | 5/24 |
| Ledger entry lies inside entry-bar high/low | 23/24 |
| Ledger entry lies inside an adjacent ±1-minute bar | 24/24 |
| Ledger peak lies inside a post-entry bar high/low | 23/24 |
| Ledger exit lies inside a post-entry bar high/low | 24/24 |
| Candle-range entry → peak → exit sequence exists | 17/24 |

Seven covered ledgers do not have a causal entry → peak → exit sequence under the stated candle-range diagnostic. Timestamp sensitivity gives 17/24 causal sequences at −1 minute, 17/24 at raw time, and 16/24 at +1 minute. These are data-consistency warnings, not proof that every trade was impossible, because candle ranges cannot prove exact fills and the source may use another data vendor.

A separate fixed-15-minute replay used the stated entry-bar close and the close 15 minutes later, with 75 quantity and before costs. It produced 24/24 positive trades and +₹74,004.75 net on the covered subset. **This is only a diagnostic with predetermined ledger entry times and a different exit rule.** It does not validate the Bhairava constituent signal, the stated ratchet, actual fills, non-traded sessions, or the 37/37 claim.

The source engine arithmetic reproduces the selected ledger's claimed values: ₹33,643.56 for one-lot fields and ₹196,058.72 for the 20k fields. But it calculates from `pts_captured`, while `pts_captured` differs from `exit_px - start_px` by more than 0.02 in **15/37 rows**. The engine also prints hardcoded 100% WR/0 drawdown statements rather than generating signals from raw market data. Additionally, **22/37 rows** have `max_gain_pct < 45`, conflicting with the README's 45%+ mandate if that mandate applies to the same ledger.

See `results/bhairava_summary.json`, `data/bhairava_comparison.csv`, and `data/bhairava_causal_range_sequence.csv` for row-level evidence.

## Reproduction

From the repository root:

```bash
python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage
```

The verifier uses only the Python standard library and the committed derived ledgers. To regenerate the derived analysis, restore the raw contract CSVs using `data/bhairava_contract_manifest.json`, then use an environment with pandas and pyarrow and set `BHAIRAVA_CONTRACT_DIR`:

```bash
BHAIRAVA_CONTRACT_DIR=/path/to/restored/contracts python3 backtest/deep_otm/verification_8_9/scripts/analyze_bhairava.py
python3 backtest/deep_otm/verification_8_9/scripts/analyze_p123.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage
```

The staged evidence is `harness/data/deep_otm_verification_8_9.json`. Source URLs, remote file metadata, download bytes and compact-file SHA256 hashes are in `source_manifest.json`.

## Required before any strategy pass

- #8: authorized ThetaData/P123 coverage for the actual input symbols, including genuine quotes, expiries, strikes, Greeks/OI where required, lot multipliers, costs and complete entry/exit coverage.
- #9: raw 1-minute data for all ten constituents, complete exact-expiry NIFTY chains, all sessions including non-traded days, a causal implementation of `post_surge`/entry/exit/ratchet rules, and fill/cost evidence.
- Both: a second genuinely different instrument, preferably four, with consistent direction, WR/net/drawdown behaviour and out-of-sample validation.
