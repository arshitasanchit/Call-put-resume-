# Continuous Bhairava real-data causal gate — 2026-12-24

## Goal

Test the `#9 bhairava-1dte-monday-555` claim of **100% WR (37/37), 0% drawdown and +980.3% ROI** against restored real market data. Missing causal inputs must fail closed; no invented prices, signals, fills, lots, costs or results.

## Work completed in the new sandbox

- `verify_resume_bundle.py --stage` passed before raw work.
- Created a temporary `/tmp` Python environment with pandas, numpy, scipy and pyarrow; no dependency files were added to the repository.
- Read the repo download skills before API/download work and kept downloads bounded, hash/byte verified and at most four concurrent workers.
- Restored the constituent union for **43 unique dates** (37 trade-claim dates plus 15 cash-claim dates, with nine overlapping dates):
  - **36 Addyfu minute files / 346,544,909 bytes**, release-digest verified; seven assets were absent and are recorded.
  - **10 mvignesh Top-10 parquet files**, hash verified; mirror cutoff remains 2026-06-19 with Addyfu fallback.
  - VED `dhan_live_expiry_contracts.tar`: **92,492,288 bytes**, SHA256 matched the committed manifest.
- Restored the main exact option contracts through bounded HTTP range reads:
  - Original 24 contracts: **160,871,738 bytes** across selected row groups.
  - Extended five contracts: **39,239,541 bytes** across four row groups.
  - Seven Addyfu option files and the VED Nov-16 contract completed **37/37** main-ledger coverage.
- Eight official NSE UDiFF ZIP downloads returned HTTP 502. No repeated bypass or new official rerun was claimed; the previously committed official derived evidence remains intact.
- Scanned the original source repository tree at commit `4cb16121fcf9bd97007f493777b5392062a8d2fb`. It contains only the ledger-arithmetic engine, constituent engine and symbolic invariant, not a complete raw-data-to-signal/exit implementation.

## New real-data diagnostics

### Main 37-row ledger

A fresh combined raw replay covered **37/37 exact contracts** and matched the committed derived metrics with no field differences:

- Entry bar found: **37/37**
- Entry close exact: **14/37**
- Entry inside entry-bar range: **36/37**
- Peak in a post-entry bar: **36/37**
- Exit in a post-entry bar: **37/37**
- Candle-range entry → peak → exit: **29/37**
- Timestamp causal counts: **30/37 at −1 minute, 29/37 raw, 28/37 at +1 minute**

The fixed-15-minute predetermined-entry/different-exit diagnostic remains only a sensitivity check. Its outcome counts are:

| Shift | Positive | Negative | Unevaluable |
|---|---:|---:|---:|
| −1 minute | 34 | 0 | 3 |
| Raw | 37 | 0 | 0 |
| +1 minute | 37 | 0 | 0 |

These are not causal signal, ratchet-fill or 100% WR proofs.

### Continuous constituent scan

The unchanged Top-10 engine was scanned over **09:16–15:15 IST** with a causal 30-minute lookback and prior 20 volume bars:

- **43/43 dates loaded**
- **15,369 candidate minutes; 15,024 evaluated**
- Claimed entries evaluated: **31**
- Claimed entries passing the source-invariant diagnostic: **0/31**
- Claimed entries unevaluable: **6** — 2026-02-23, 04-20, 06-29, 09-28, 10-12 and 10-19
- Other-minute invariant diagnostic passes: **21 CE + 2 PE minutes**. These are not executable signals because `post_surge`, Omega, ratchet rules, fills and costs are undefined.

The raw claimed-entry metrics exactly matched the earlier committed all-session diagnostic on the 31 overlapping raw-shift rows.

### Backup 28-row variant

The source tree also contains a separate 28-trade backup ledger with different strikes/prices and `post_surge` fields. A full bounded required-column scan of the original and extended remote row groups plus seven Addyfu option files found exact entry-close contracts for only **13/28 rows**; **15/28 remain unmatched**.

On the 13 covered contracts, the ledger-range diagnostic found **13/13** entry→peak→exit sequences and **13/13** positive fixed-15m raw diagnostic outcomes before costs. This is still not independent strategy validation: 15 rows are uncovered, entry times are predetermined, and the causal signal/ratchet/fill implementation is absent. At −1 minute the fixed-15m diagnostic has **11 positive and 2 unevaluable**, not two proven losses.

## Source-internal reconciliation

The source's own aggregate audit files contain conflicting variants:

- Main and continuous OTM2 ledgers are byte-identical: **37 rows**.
- Main versus backup on **27 common dates**: only **4/27 strike matches**, **0/27 peak-price matches**, and **0/27 exit-price matches**.
- Main versus near-OTM1 on 36 common dates: **7/36 strike matches**, **0/36 peak matches**, **0/36 exit matches**.
- Backup versus its execution audit: **28/28 key entry/peak/exit fields match**, so the backup is a separate coherent variant family, not the main 37-row ledger.
- Main trade dates overlapping the source `is_traded=False` cash list: **9 dates**.
- `pts_captured` differs from `exit_px - start_px` by more than 0.02 in **15/37** main rows; `max_gain_pct <45` in **22/37**.
- Backup `post_surge` is present in **21/28** rows and missing in **7/28**; no causal raw-data derivation is supplied.

The small source-provided aggregate audit CSVs are preserved under `data/source_audit/`; they are ledger evidence, not raw 1-minute market bars.

## Decision

**FAIL / unverified — rejected as proof.** The real-data work does not establish 100% WR, 0% drawdown or +980.3% ROI. The main ledger has causal-range inconsistencies, claimed entries fail the available source-invariant diagnostic, the backup variant is mostly uncovered and source ledgers conflict. Bot status remains **NOT_READY_NOT_APPROVED** and the multi-instrument gate remains **NOT_MET**.

## Evidence and reproduction

- Derived evidence: `backtest/deep_otm/verification_8_9/data/causal_gate/`
- Staged JSON: `harness/data/deep_otm_causal_gate.json`
- Standalone verifier: `python3 backtest/deep_otm/verification_8_9/scripts/verify_causal_gate.py`
- Resume verifier: `python3 backtest/deep_otm/verification_8_9/scripts/verify_resume_bundle.py --stage`
- Scripts: `continuous_bhairava_scan.py`, `run_combined_raw.py`, `scan_backup_chunk.py`, `run_backup_variant.py`, `reconcile_bhairava_source.py`, `restore_addyfu_union.py`, `restore_bhairava_contracts.py`
- Raw files remain external. Use the committed URL/byte/SHA256 manifests and the environment variables documented in `RESUME.md` and `backtest/deep_otm/verification_8_9/README.md`.

## Next exact gate

Provide and verify a causal `post_surge`/Omega/signal specification, warmup/lookback handling without lookahead, ratchet exit semantics, authorized fills/costs and independent replay. #8 still requires authorized ThetaData/P123 actual-symbol coverage. Before bot readiness, validate at least two genuinely different instruments, preferably four, with consistent results and out-of-sample evidence.
