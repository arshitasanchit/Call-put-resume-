# Verification results — #8/#9

## Status table

| ID | Candidate | Verification performed | Result | Decision |
|---|---|---|---|---|
| #8 | p123 OTM puts | Source parser reconciliation and offline-cache audit; public-data coverage search | 492 raw rows; 13 zero-quantity exclusions; 479 analyzed; 155 executed / 324 skipped; cached result 37.4194% WR, −$14,435.00 | **Not independently verified; negative cached result is not a full genuine-data backtest** |
| #9 | Bhairava 1DTE Monday 555 | Exact Upstox 1-minute candles for 24 covered contracts; entry/peak/exit range checks; timestamp sensitivity; ledger arithmetic audit | 24 contracts × 375 bars; 5/24 exact entry-close matches; 17/24 causal range sequences; 13 claims uncovered | **100% WR / 0% DD / +980.3% ROI claim unverified and rejected as proof** |

## #8 reconciliation

```text
raw input rows                         492
zero-quantity rows removed by parser    13
analyzed positions                     479
summary rows                           479
executed                               155
skipped                                324
skip rate                            67.6409%
```

The omitted 13 rows are exactly the zero-quantity rows. The existing offline cached put result is 58 wins / 97 losses, −$14,435.00 net and PF 0.5209. Cache IV/delta/gamma/theta/vega/OI are all zero; therefore the cache cannot supply genuine observed Greeks or liquidity fields for a new independent full backtest.

## #9 covered-contract diagnostics

```text
covered exact contracts                24
bars per contract                     375
uncovered claimed sessions             13
raw 1-minute CSVs committed             no — restore manifest + derived ledgers only
entry bar found                       24/24
entry close exactly matches ledger     5/24
entry price inside entry bar          23/24
entry price inside adjacent bar       24/24
peak price inside post-entry bar      23/24
exit price inside post-entry bar      24/24
causal entry→peak→exit sequence       17/24
```

The seven covered ledgers without a causal range sequence are: 2026-01-05, 2026-02-02, 2026-02-16, 2026-04-06, 2026-05-04, 2026-05-11 and 2026-07-13. This is a candle-range consistency diagnostic, not an official fill disproof.

Timestamp sensitivity:

| Entry-time variant | Exact entry-close matches | Entry in range | Causal sequences | Fixed-15m replay wins before costs |
|---|---:|---:|---:|---:|
| −1 minute | 0/24 | 9/24 | 17/24 | 23/24 |
| Raw time | 5/24 | 23/24 | 17/24 | 24/24 |
| +1 minute | 0/24 | 20/24 | 16/24 | 24/24 |

The fixed-15m replay is not the source strategy and must not be presented as validation. It only shows what happens under a different, explicitly stated exit rule on predetermined ledger entry times.

## Ledger arithmetic

The selected ledger arithmetic gives:

- one-lot fields: **₹33,643.56**
- 20k fields: **₹196,058.72**
- actual `exit_px - start_px` diagnostic: **₹32,629.07**
- `pts_captured` versus exit-minus-entry mismatch: **15/37 rows**
- `max_gain_pct < 45`: **22/37 rows**

These calculations explain how the README numbers were produced, but they are not independent market-data proof. The source engine reads the selected CSV and prints hardcoded win-rate/drawdown statements; it does not provide a complete raw-data → signal → entry → exit replay.

## Verification command

```bash
python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage
```

Expected final status: #8 not independently verified; #9 claim unverified/rejected as proof; bot `NOT_READY_NOT_APPROVED`; multi-instrument gate not met.
