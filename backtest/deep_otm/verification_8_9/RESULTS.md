# Verification results — #8/#9

## Status table

| ID | Candidate | Verification performed | Result | Decision |
|---|---|---|---|---|
| #8 | p123 OTM puts | Source parser reconciliation and offline-cache audit; public-data coverage search | 492 raw rows; 13 zero-quantity exclusions; 479 analyzed; 155 executed / 324 skipped; cached result 37.4194% WR, −$14,435.00 | **Not independently verified; negative cached result is not a full genuine-data backtest** |
| #9 | Bhairava 1DTE Monday 555 | Exact Upstox 1-minute candles for 24 covered contracts; entry/peak/exit range checks; timestamp sensitivity; ledger arithmetic audit | 24 contracts × 375 bars; 5/24 exact entry-close matches; 17/24 causal range sequences; 13 claims uncovered | **100% WR / 0% DD / +980.3% ROI claim unverified and rejected as proof** |
| #9 extended | Bhairava + second exact-contract source + constituent pre-entry diagnostic | 29 exact contracts; four Mondays with ten raw constituent series each | 29/37 covered; 22/29 causal range sequences; raw constituent direction gate 1/4; 8 claims uncovered | **Still unverified/rejected as proof; bounded diagnostic only** |

## Extended bounded update

The original 24-contract result above is preserved. A second bounded restore added five exact contracts from `manishbaliii/nifty-options-data`, bringing coverage to **29/37 claims** through **2026-09-21**. The eight uncovered claims are **2026-09-28, 2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09 and 2026-11-16**. No missing contract or price was invented.

| Extended diagnostic | Result |
|---|---:|
| Covered contracts / bars | 29; 375 or 385 bars each |
| Entry bar found | 29/29 |
| Exact entry-close matches | 7/29 |
| Entry inside entry-bar range | 28/29 |
| Peak inside post-entry bar | 28/29 |
| Exit inside post-entry bar | 29/29 |
| Causal candle-range sequence | 22/29 |
| Causal sequence at −1/raw/+1 minute | 22/29, 22/29, 21/29 |

The fixed-15m replay is still not the source strategy: **28/29, 29/29 and 29/29 positive before costs** at −1/raw/+1, with net **₹60,416.25 / ₹82,566.00 / ₹70,117.50**. It does not validate signals, ratchet exits, fills, all sessions or the 37/37 claim.

The unchanged Top-10 constituent engine was also run on raw Close/Volume for four selected Mondays (40 Kaggle files, ten stocks each). Kaggle identifies Yahoo Finance API collection, so this is third-party data. The source's pre-entry direction/breadth gate passed **2/4 at −1 minute, 1/4 at raw time and 1/4 at +1 minute**. At raw time only **2026-06-01** passed. `post_surge` and Omega remain unavailable causally; this is a bounded warning, not a full signal backtest or approval.

Extended evidence: `data/extended/`, `data/constituent_*`, `results/bhairava_extended_summary.json`, `results/constituent_signal_summary.json`, and `extended_source_manifest.json`. Raw option and constituent CSVs are not committed.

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

## Continuous real-data causal gate (2026-12-24)

- Main raw replay: **37/37 contracts**, **29/37** causal range sequences, **14/37** exact entry closes; fresh output matched committed derived metrics with no differences.
- Continuous traded+cash scan: **43/43 dates**, **15,024 evaluated minutes**, **0/31** claimed-entry source-invariant passes and **6/37 unevaluable**. Other-minute invariant diagnostic passes (**21 CE + 2 PE**) are not executable signals because `post_surge`/Omega/ratchet/fills/costs are missing.
- Backup 28-row variant: **13/28** exact entry-close contracts covered, **15/28 unmatched**. Covered-subset diagnostics are not independent validation.
- Source reconciliation: main versus backup on 27 common dates has **4/27 strike matches**, **0/27 peak matches**, **0/27 exit matches**; nine main dates overlap the source cash/no-trade list. Backup `post_surge` is present in **21/28** rows and missing in **7/28**.
- Eight NSE UDiFF ZIP downloads returned HTTP 502 in this round; no new official rerun is claimed.

**Decision:** #9 100% WR remains unverified/rejected as proof; bot `NOT_READY_NOT_APPROVED`; multi-instrument gate not met. Evidence: `data/causal_gate/`, `harness/data/deep_otm_causal_gate.json`; run `python3 backtest/deep_otm/verification_8_9/scripts/verify_causal_gate.py`.

## Verification command

```bash
python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_extended_results.py --stage
```

Expected final status: #8 not independently verified; #9 claim unverified/rejected as proof; bot `NOT_READY_NOT_APPROVED`; multi-instrument gate not met.
