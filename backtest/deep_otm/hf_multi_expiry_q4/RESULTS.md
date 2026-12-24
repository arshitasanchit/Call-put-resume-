# Results — HF multi-expiry Q4 2021

All P&L values are INR and use the source cost model. `fixed` = source lot 65; `official` = separate lot-50 assumption. `shift1` shifts only F1 futures by +1 minute. Metrics are computed in trade order; max DD is the positive drawdown magnitude.

## Coverage

- 61 regular sessions inside 2021-10-01 through 2021-12-30; 2021-11-04 excluded as a partial non-standard session.
- 75 total lookback days in `data/coverage.json`, including September lookback, 2021-12-31 and January 2022 label-resolution days.
- 3,655,189 combined option rows; zero duplicate `(timestamp, symbol)` keys.
- This is a bounded public-data diagnostic, not a full-period or original-lake exact replay.

## #11 swing-high-break-call

Original Q4 log: **18 trades, 6 wins / 12 losses, 33.3333% WR, −₹8,333.14 net, PF 0.5887, max DD ₹9,901.30, worst −₹3,671.01**.

| Variant | Trades | Wins / losses | WR | Net P&L | Max DD | PF | Worst | Exact full matches | Price/time matches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed_shift0 | 17 | 5 / 12 | 29.4118% | −₹8,876.53 | ₹10,765.14 | 0.5412 | −₹3,551.92 | 1/18 | 1/18 |
| fixed_shift1 | 18 | 6 / 12 | 33.3333% | −₹8,333.14 | ₹9,901.30 | 0.5887 | −₹3,671.01 | **18/18** | **18/18** |
| official_shift1 | 18 | 6 / 12 | 33.3333% | −₹6,606.03 | ₹7,714.35 | 0.5796 | −₹2,834.74 | 0/18 (quantity/net differ) | **18/18** |

The fixed_shift1 trade log matches every original field: date, entry/exit time, side, exit reason, symbol, quantity, orders, entry/exit prices, gross P&L, slippage, brokerage, taxes, net P&L and margin. The three dates that were missing in the earlier one-expiry adapter—2021-11-03, 2021-12-02 and 2021-12-23—now have their next-weekly chains.

Original full-log context: **374 trades, 152 wins / 222 losses, 40.6417% WR, −₹6,003.07 net, PF 0.9819, max DD ₹42,751.75, worst −₹5,060.41**. The bounded exact Q4 reproduction does not make the full-period result positive and does not establish an edge. The strategy is not deep OTM (source delta 0.5).

## #10 filtered-opening-range-option-buy

Original Q4 log: **41 trades, 23 wins / 18 losses, 56.0976% WR, +₹10,476.07 net, PF 1.2453, max DD ₹23,061.54, worst −₹3,259.64**.

| Variant | Trades | Wins / losses | WR | Net P&L | Max DD | PF | Worst | Exact full matches | Price/time matches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed_shift0 | 42 | 18 / 24 | 42.8571% | −₹11,110.32 | ₹23,054.75 | 0.8161 | −₹5,978.67 | 3/41 | 3/41 |
| fixed_shift1 | 42 | 23 / 19 | 54.7619% | +₹3,788.71 | ₹24,397.39 | 1.0753 | −₹3,619.13 | 16/41 | 16/41 |
| official_shift1 | 42 | 23 / 19 | 54.7619% | +₹2,457.08 | ₹18,887.00 | 1.0631 | −₹2,794.83 | 0/41 (quantity/net differ) | 16/41 |

Skip ledgers:

- fixed_shift0: `no strike passes filters=12`, `chase=1`, `no chain=2`, `no breakout=1`, `iv rank=2`, `gap=1`.
- fixed_shift1 and official_shift1: `no strike passes filters=9`, `chase=1`, `no chain=2`, `no breakout=4`, `iv rank=2`, `gap=1`.

The positive fixed_shift1 result is timestamp- and coverage-sensitive: fixed_shift0 is negative, and only 16/41 original Q4 trades match on price/time. Full IV-rank history, original-lake intraday VIX and authorized original-lake futures semantics remain missing. Do not call this an exact reproduction or a validated pass.

Original full-log context: **796 trades, 331 wins / 465 losses, 41.5829% WR, −₹205,661.73 net, PF 0.7919, max DD ₹241,349.36, worst −₹5,639.32**. The strategy is not deep OTM (source delta 0.45–0.72).

## #8 and #9 status

- **#8 p123:** no new full genuine-data backtest. The existing offline cache remains a separate limited result: 155 executed / 324 skipped, 37.4194% WR, −$14,435.00. Full authorized ThetaData coverage is still required.
- **#9 Bhairava:** no causal genuine backtest. Sparse HF stock-option rows and candidate Kaggle constituent datasets do not provide the complete required constituent/index inputs or exact signal implementation. The 100% WR / 0% drawdown claim remains unverified and rejected as proof.

## Verification

```text
python3 backtest/deep_otm/hf_multi_expiry_q4/verify_results.py
VERIFIED: candidate metrics, original comparisons, coverage, and source hashes match
VERIFIED: 61 in-window Q4 sessions; 75 lookback days; zero duplicate keys
```

With raw files present, `HF_DIR=... GENUINE_DATA=... python3 backtest/deep_otm/hf_multi_expiry_q4/verify_results.py` additionally verifies all 14 HF files, the NIFTY index and all 210 Kaggle inputs.

Multi-instrument gate: **NOT MET**. Bot: **NOT_READY_NOT_APPROVED**. No live trading approved.
