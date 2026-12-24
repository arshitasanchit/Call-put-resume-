# Candidate #6 — genuine NIFTY chunk results

Unchanged `expiry-lottery-option-buy` source, bounded to **12 NIFTY expiry sessions from 2021-10-14 through 2021-12-30**. This is not a full-period or multi-instrument validation.

## Variant results

| Variant | Lot assumption | F1 timestamps | Trades | Wins / losses | WR | Net P&L |
|---|---|---|---:|---:|---:|---:|
| `fixed_shift0` | Source fixed 65 × 2 = 130 | Raw | 7 | 0 / 7 | 0.0000% | −₹3,842.80 |
| `fixed_shift1` | Source fixed 65 × 2 = 130 | F1 +1 minute | 6 | 0 / 6 | 0.0000% | −₹3,833.24 |
| `official_shift0` | Official NSE lot 50 × 2 = 100 | Raw | 7 | 0 / 7 | 0.0000% | −₹3,032.23 |
| `official_shift1` | Official NSE lot 50 × 2 = 100 | F1 +1 minute | 6 | 0 / 6 | 0.0000% | −₹3,014.00 |

Original #6 log in the same window: **6 trades, 0 wins / 6 losses, 0.0000% WR, −₹3,833.24**.

## Original-log comparison

- `fixed_shift1`: **6/6 exact original matches** — date, symbol, entry/exit time, side, entry/exit price, exit reason, qty and net P&L all match.
- `official_shift1`: **6/6 exact price/time matches**; qty and net differ because the verified official NSE lot is 50 instead of the source fixed 65.
- Raw variants contain one additional trade on `2021-12-02` (`NIFTY02DEC2117400CE`, entry `14:30:00`): fixed net **−₹113.62**, official net **−₹98.29**.
- In the F1 +1 variant that day's first breakout is `14:31:00`, outside `ENTRY_END=14:30:00`, so the trade is excluded. This timestamp sensitivity is retained, not hidden.

## Official NSE verification

- **13/13** traded-contract checks matched official OPTIDX daily HIGH/LOW.
- **12/12** sessions matched official near-month FUTIDX HIGH/LOW for Kaggle `NIFTY-I`.
- Traded-contract derived lots: **49.5264, 49.5265, 49.6476, 49.9898, 50.0067, 50.0445, 50.1936**, consistent with NSE lot **50** after rounding.
- Per-session median derived lots range approximately **49.96–51.20**.
- Verification uses HIGH/LOW and lot derivation; NSE option `CLOSE` semantics are not treated as the same as the 15:29 last trade.

## Breakout ledger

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

## Verification

```bash
python3 verify_results.py
```

Expected:

```text
VERIFIED: variant metrics, original comparisons, official checks, and source hashes match
```

## Decision

The bounded chunk is **negative** and confirms the original-log recomputation for the six common trades. It does not reverse the #6 research decision: **rejected for negative expectancy; research only**. Multi-instrument gate remains **NOT MET** and bot remains **NOT_READY_NOT_APPROVED**.
