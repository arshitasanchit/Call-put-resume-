# Genuine NIFTY candidate results — Q4 2021 bounded chunk

All results below are from unchanged source rules through a local Kaggle data adapter. Coverage is **2021-10-01 through 2021-12-30**, with 62 regular sessions and September futures warmup. These are bounded, coverage-qualified diagnostics—not full-period or multi-instrument validation.

## #7 writer-flow-otm-buy

Original Q4 log: **68 trades, 27 wins / 41 losses, 39.7059% WR, +₹27,695.02 net, max DD ₹35,704.80, PF 1.2048, worst −₹7,509.15**.

| Variant | Trades | Wins / losses | WR | Net P&L | Max DD | PF | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|
| `fixed_shift0` | 68 | 27 / 41 | 39.7059% | +₹27,519.06 | ₹35,749.60 | 1.2037 | −₹7,466.88 |
| `fixed_shift1` | 68 | 27 / 41 | 39.7059% | +₹27,542.08 | ₹35,740.76 | 1.2038 | −₹7,470.59 |
| `official_shift1` | 68 | 27 / 41 | 39.7059% | +₹20,445.46 | ₹27,830.60 | 1.1959 | −₹5,757.51 |

- All **68/68** original date/symbol pairs are present in both fixed variants.
- **59/68** original trades match exactly, including prices, times, quantities and costs.
- The remaining differences are nine exit-price/time rows; the two trade-key differences are `2021-10-06` and `2021-10-28` leg-target exits, each one minute earlier in the Kaggle adapter.
- Official-lot variant has the same 59 price/time matches; qty and net differ because lot 50 replaces source fixed 65.

## #10 filtered-opening-range-option-buy

Original Q4 log: **41 trades, 23 wins / 18 losses, 56.0976% WR, +₹10,476.07 net, max DD ₹23,061.54, PF 1.2453, worst −₹3,259.64**.

| Variant | Trades | Wins / losses | WR | Net P&L | Max DD | PF | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|
| `fixed_shift0` | 25 | 12 / 13 | 48.0000% | +₹2,577.23 | ₹9,706.00 | 1.0816 | −₹5,978.67 |
| `fixed_shift1` | 25 | 16 / 9 | 64.0000% | +₹13,706.30 | ₹7,581.68 | 1.5504 | −₹3,514.14 |
| `official_shift1` | 25 | 16 / 9 | 64.0000% | +₹10,271.08 | ₹5,875.62 | 1.5334 | −₹2,714.08 |

- F1 `+1` has **12/41 exact original matches** and 12/41 original date/symbol matches. Raw has only 3 exact matches.
- Source skip output for F1 `+1`: `no chain=26`, `no strike passes filters=5`, `chase=1`, `no breakout=2`, `iv rank=1`, `gap=1`.
- The large coverage gap is genuine: each daily file has only one expiry prefix, so next-weekly/min-DTE chains are unavailable. Full IV-rank history and original-lake intraday VIX are also unavailable.
- Therefore this is **not an exact full-period reproduction or a validated strategy result**. The original negative/full-log result remains separately registered.

## #11 swing-high-break-call

Original Q4 log: **18 trades, 6 wins / 12 losses, 33.3333% WR, −₹8,333.14 net, max DD ₹9,901.30, PF 0.5887, worst −₹3,671.01**.

| Variant | Trades | Wins / losses | WR | Net P&L | Max DD | PF | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|
| `fixed_shift0` | 15 | 4 / 11 | 26.6667% | −₹8,886.43 | ₹10,775.04 | 0.5243 | −₹3,551.92 |
| `fixed_shift1` | 15 | 5 / 10 | 33.3333% | −₹7,588.63 | ₹9,969.30 | 0.5959 | −₹3,671.01 |
| `official_shift1` | 15 | 5 / 10 | 33.3333% | −₹6,000.67 | ₹7,744.88 | 0.5877 | −₹2,834.74 |
| `fixed_shift1_avoid0dte_false` | 18 | 6 / 12 | 33.3333% | −₹10,863.36 | ₹12,156.00 | 0.5124 | −₹3,671.01 |

- Primary F1 `+1` variant has **15/18 exact original matches**. The three original-only trades are `2021-11-03`, `2021-12-02` and `2021-12-23`, where the source uses the next weekly contract but that chain is absent from the Kaggle daily file.
- `avoid_0dte=False` is a diagnostic only: it uses the current expiry contract on those days and produces three different trades. It is **not** the exact source variant.
- Raw timestamps do not reproduce the original entries; F1 `+1` does for the 15 available trades.

## Verification

```bash
python verify_results.py
```

With raw data restored:

```bash
GENUINE_DATA=/path/to/restored/q4 python verify_results.py
```

Expected:

```text
VERIFIED: candidate metrics, original comparisons, coverage, and source hashes match
VERIFIED: 210 raw input files match manifests
```

Original-log comparison details, including result-only and original-only rows, are in `results/original_comparisons.json`.

## #8 and #9 — no new genuine result

- **#8 p123:** the included cache has 10,591 quotes, 136 of 196 input symbols and 199 quote dates. Full ThetaData coverage is absent, so no new full genuine-data backtest is claimed. The earlier offline cached rerun remains: 155 executed / 324 skipped, 37.4194% WR, −$14,435.00.
- **#9 Bhairava:** only selected audit rows are available; Top-10 constituent 1-minute data and complete option chains are missing. The 100% WR claim is not independently verified and remains rejected as proof.

## Decision and gates

#7 is positive in this bounded chunk but still has exit-price/timestamp differences and no multi-instrument/OOS validation. #10 and #11 remain negative or coverage-limited diagnostics. #8 and #9 remain unverified. No candidate passes the multi-instrument/bot-ready gate; bot remains **NOT_READY_NOT_APPROVED** and no live trading is approved.
