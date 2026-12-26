# Candidates #8/#9 — bounded genuine-data verification

Research date: 2026-12-24  
Bot status: **NOT_READY_NOT_APPROVED**  
Multi-instrument gate: **NOT MET**

## Bottom line

- **#8 `p123_options_backtesting`: not independently verified.** The existing offline cached result is negative, but it is not a new full genuine-data backtest. The source cache is partial and its IV, delta, gamma, theta, vega and open-interest fields are all zero.
- **#9 `bhairava-1dte-monday-555`: 100% WR claim remains unverified and is rejected as proof.** Earlier bounded stages covered 24, then 29, then 36 exact contracts; the latest VED combined diagnostic covers **37/37 exact claims**, but still does not validate the causal signal engine, ratchet exits, fills, all-session constituents, costs, or the claimed ROI.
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

## Extended update — additional exact contracts and constituent pre-entry test

A second public dataset, `manishbaliii/nifty-options-data/upstox_FINAL_COMPLETE.parquet`, supplied the five previously uncovered exact contracts for **2026-07-27, 2026-08-17, 2026-08-24, 2026-08-31 and 2026-09-21**. Its feed/README was not independently documented, so it is labelled third-party public candles with unverified provenance—not official NSE data. The remote file is 201,951,644 bytes with 19,250,778 rows and 19 row groups. Only row groups 15–18 and required columns were read: **5 range requests / 39,239,541 bytes**, not the full archive. The remote LFS SHA256 is recorded in `data/bhairava_extended_contract_manifest.json`; raw contract CSVs are not committed.

Combined with the original `rissin` coverage, the extended diagnostic covers **29/37 claims**, through **2026-09-21**, with **8 claims still uncovered**: 2026-09-28, 2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09 and 2026-11-16. The exact missing list is preserved in `data/extended/bhairava_comparison.csv`.

| Extended check | Result |
|---|---:|
| Covered exact contracts | 29/37 |
| Bars per contract | 375 or 385 |
| Entry bar found | 29/29 |
| Ledger entry exactly equals entry-bar close | 7/29 |
| Ledger entry inside entry-bar high/low | 28/29 |
| Ledger peak inside a post-entry bar | 28/29 |
| Ledger exit inside a post-entry bar | 29/29 |
| Candle-range entry → peak → exit sequence | 22/29 |

Timestamp sensitivity for causal sequences is **22/29 at −1 minute, 22/29 at raw time and 21/29 at +1 minute**. The fixed-15-minute replay remains only a different-exit diagnostic: **28/29, 29/29 and 29/29 positive before costs**, with net **₹60,416.25, ₹82,566.00 and ₹70,117.50** respectively. Predetermined ledger entry times and missing causal signal/fill rules mean this is not validation.

A separate bounded constituent test used the unchanged `Top10ConstituentEngine` on raw Close/Volume for all ten stocks on **2026-05-25, 2026-06-01, 2026-06-08 and 2026-06-15** (40 Kaggle CSVs, 354 bars per stock per session). Kaggle metadata says the data was collected using the Yahoo Finance API; it is third-party OHLCV, not official NSE order-book evidence. Using the source's pre-entry direction/breadth thresholds:

| Entry-time variant | Claimed direction/breadth gate pass |
|---|---:|
| −1 minute | 2/4 |
| Raw time | 1/4 |
| +1 minute | 1/4 |

At raw time, only **2026-06-01** passed the direction/breadth diagnostic; **2026-05-25, 2026-06-08 and 2026-06-15** did not. This is a warning against the claimed signals, not a full backtest: `post_surge` has no causal definition in the source, so Omega, genuine entry signals, ratchet exits and fills cannot be replayed. The 40 raw CSVs and their byte/SHA256 manifest remain external.

## Free public-source search update

A deep free web/YouTube search found a possible data-access route for seven of the eight previously uncovered #9 sessions: `vaibhav9401/nifty-raw-ticks-2026-<date>` public full-mode NIFTY options tick JSONL. The files are approximately 2.9–3.1 GB each; time-sorted HTTP Range requests supported bounded reads, and no full file was downloaded or committed. The 2026-09-28 dataset returned HTTP 403 and was not bypassed. Feed provenance is not documented, so this is third-party tick data, not official NSE fill evidence.

Six exact target instrument metadata records and two bounded entry-minute probes are recorded in `data/free_source_search.json` and `results/free_source_search_summary.json`. Dataset metadata reports lot size **65**, while the source engine uses **75**; official NSE lot verification is required. The probes found selected ledger-price matches but do not replay complete trades, validate causal signals/exits/fills/costs, or prove the 100% WR claim.

Run the compact verifier with:

```bash
python3 backtest/deep_otm/verification_8_9/scripts/verify_free_source_search.py
```

The staged evidence is `harness/data/deep_otm_free_source_search.json`; raw tick rows and multi-GB archives are not committed.

## Addyfu public 1-minute restoration update

A targeted public-source search found `addyfu/zerodha-data` options releases with **7 of the 8 previously missing dates**. Seven hash-verified parquet files were restored externally; raw parquet/ZIP files are not committed. Each of the seven exact target contracts has **385 one-minute bars** and an entry-bar close exactly matching the ledger start price.

Combined with the earlier extended bundle, coverage is now **36/37 exact claims**, with only **2026-11-16** uncovered. Official NSE F&O UDiFF bhavcopy verifies **7/7 new daily high/low pairs** and **8/8 target lot sizes = 65**, including 2026-11-16. The source engine's lot 75 is therefore not confirmed for these dates.

New seven-contract diagnostics: **6/7 causal entry→peak→exit sequences**; fixed-15-minute predetermined-entry diagnostic **7/7 positive before costs**, net **₹24,195 at 75** or **₹20,969 at official 65**. Combined 36-contract diagnostics: **28/36 causal sequences**, and fixed-15m **36/36 positive before costs** (₹106,761 at 75; ₹92,526.20 at 65). These are consistency diagnostics, not causal signal, fill, cost or 100% WR validation.

Reproduce with restored external directories:

```bash
ADDYFU_PARQUET_DIR=/path/to/addyfu ADDYFU_OFFICIAL_DIR=/path/to/official /path/to/python backtest/deep_otm/verification_8_9/scripts/analyze_addyfu_bhairava.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_addyfu_results.py --stage
```

Raw and derived manifests are in `data/addyfu_download_manifest.json`, `data/addyfu_official_manifest.json`, and `data/addyfu_derived_manifest.json`. Staged evidence: `harness/data/deep_otm_addyfu_verification.json`.

## VED Nov-16 restoration and combined 37-contract update

A bounded 50-task metadata search with a 20-worker pool and explicit timeouts found `Ved-Aghera-15/dhan-nifty-sensex-options-1min` release `data-v1`. Its `dhan_live_expiry_contracts.tar` matched the repository SHA256 manifest. The hash-verified member `live/NIFTY_2026-11-17_2026-11-16.json.gz` contains exact contract `NIFTY-Nov2026-25200-PE` with **385 IST bars**, no duplicate timestamps, and high/low **124.0/42.0**, matching official NSE UDiFF and lot **65**. Raw tar/JSON/CSV files are not committed.

Combined with the earlier original, extended and addyfu restores, the bounded diagnostic now covers **37/37 exact claims** through 2026-11-16:

| Check | Result |
|---|---:|
| Entry bar found | 37/37 |
| Ledger entry exactly equals entry-bar close | 14/37 |
| Ledger entry inside entry-bar high/low | 36/37 |
| Ledger entry inside adjacent ±1-minute bar | 37/37 |
| Ledger peak inside a post-entry bar | 36/37 |
| Ledger exit inside a post-entry bar | 37/37 |
| Causal candle-range entry → peak → exit | 29/37 |

Timestamp causal counts are **30/37 at −1 minute, 29/37 raw and 28/37 at +1 minute**. The fixed-15-minute predetermined-entry/different-exit diagnostic is **37/37 positive before costs**, with net **₹108,542.25 at quantity 75** and **₹94,069.95 at official quantity 65**. This remains a consistency diagnostic, not causal signal, fill, cost or 100% WR validation.

Official NSE UDiFF cross-check now has **8/8 target high/low matches** and **8/8 target lot sizes = 65**; source engine lot 75 is not confirmed. Addyfu `minute-2026-11-16.parquet` also supplied all ten Top-10 stocks with **360 bars each**. The unchanged engine's pre-entry direction/breadth gate for Nov-16 passed **0/1 at −1 minute, 0/1 raw and 1/1 at +1 minute**. `post_surge` remains undefined, so this is not a full causal replay.

Reproduce with restored external inputs:

```bash
BHAIRAVA_CONTRACT_DIRS=/path/to/rissin:/path/to/manish ADDYFU_PARQUET_DIR=/path/to/addyfu ADDYFU_OFFICIAL_DIR=/path/to/official VED_TAR=/path/to/dhan_live_expiry_contracts.tar /path/to/python backtest/deep_otm/verification_8_9/scripts/analyze_ved_bhairava.py
ADDYFU_MINUTE_PARQUET_DIR=/path/to/addyfu/minute /path/to/python backtest/deep_otm/verification_8_9/scripts/analyze_ved_constituents.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_ved_results.py --stage
```

Evidence: `data/ved_download_manifest.json`, `data/addyfu_minute_download_manifest.json`, `data/ved_derived_manifest.json`, `results/bhairava_ved_combined_summary.json`, and `harness/data/deep_otm_ved_verification.json`.

## Combined all-session Top-10 constituent diagnostic

Bounded monthly restore produced **31 addyfu minute files (295,757,751 bytes)**, each verified against the release SHA256 digest, plus ten `mvignesh2k19/nifty50-stocks-1min-2021-2026-mirror` Top-10 parquet files with computed hashes. The mirror README describes a repack of the MIT-licensed `shreyashautomation/nifty50-1min-data`; original provenance is unstated and survivorship bias applies. Combined mirror (through 2026-06-19, with addyfu fallback) and later addyfu sessions restore file-level data for **37/37 claimed sessions**.

**32 sessions** produced at least one valid pre-entry evaluation. **2026-09-28** is partial; five early-entry sessions have no valid 30-minute warmup: **2026-02-23, 2026-04-20, 2026-06-29, 2026-10-12 and 2026-10-19**. There are **17 shift-level failures**, preserved individually instead of discarding valid shifts.

| Shift | Sessions | Direction gate | Velocity gate | Breadth gate | Volume evaluable / pass | Source-invariant diagnostic |
|---|---:|---:|---:|---:|---:|---:|
| −1 minute | 31 | 15 | 0 | 19 | 30 / 4 | **0** |
| Raw | 31 | 10 | 1 | 13 | 30 / 2 | **0** |
| +1 minute | 32 | 13 | 1 | 18 | 31 / 3 | **0** |

Nine claimed dates overlap the source `is_traded=False` cash/no-trade list: **2026-03-09, 04-06, 05-11, 05-18, 05-25, 06-01, 06-08, 06-15 and 07-27**. `is_traded=False` means cash/no-trade, not an exchange holiday. `post_surge`, Omega, ratchet exits, fills and costs remain unavailable because the source engine has no complete causal raw-data-to-signal implementation. These are pre-entry diagnostics, not a full backtest or proof of 100% WR.

Reproduce with restored external inputs:

```bash
ADDYFU_MINUTE_PARQUET_DIR=/path/to/addyfu/minute ADDYFU_MINUTE_MANIFEST=/path/to/addyfu_minute_all_manifest.json MVIGNESH_PARQUET_DIR=/path/to/mvignesh/stocks MVIGNESH_MANIFEST=/path/to/mvignesh_top10_manifest.json /path/to/python backtest/deep_otm/verification_8_9/scripts/analyze_all_constituents.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_all_constituents.py --stage
```

Evidence: `data/addyfu_minute_all_manifest.json`, `data/mvignesh_top10_manifest.json`, `data/all_constituents_derived_manifest.json`, `results/all_constituents/summary.json`, and `harness/data/deep_otm_all_constituents.json`.

## Continuous real-data causal gate (2026-12-24)

A new sandbox restored the full traded/cash constituent union and reran the strongest fail-closed diagnostics. Raw files remain external; only compact derived evidence and small source aggregate audit ledgers are committed.

- **Main 37-contract raw replay:** 37/37 covered, **29/37** candle-range entry→peak→exit sequences, entry close exact **14/37**, and raw replay matched the committed derived metrics with no field differences. Fixed-15m outcome counts at −1/raw/+1 are **34 positive + 3 unevaluable**, **37 positive**, and **37 positive**; these are predetermined-entry/different-exit diagnostics, not validation.
- **Continuous constituent scan:** **43/43 dates loaded**, **15,024 minutes evaluated**. Claimed entries evaluated **31**, with **0/31** source-invariant passes; **6/37** claimed entries are unevaluable (2026-02-23, 04-20, 06-29, 09-28, 10-12, 10-19). Other-minute invariant diagnostic passes (**21 CE + 2 PE**) are not executable signals because `post_surge`, Omega, ratchet exits, fills and costs are undefined.
- **Backup 28-row variant:** exact entry-close contracts were found for **13/28** rows; **15/28 remain unmatched**. The 13 covered rows have **13/13** ledger-range sequences and positive raw fixed-15m diagnostics, but this is not independent causal validation. At −1 minute the diagnostic has **11 positive + 2 unevaluable**.
- **Source reconciliation:** main versus backup on 27 common dates has only **4/27 strike matches**, **0/27 peak matches**, and **0/27 exit matches**. Main and continuous OTM2 ledgers are byte-identical; backup and execution audit form a separate 28-row variant family. Nine main trade dates also appear in the source cash/no-trade list. Backup `post_surge` is present in **21/28** rows and missing in **7/28**.
- Eight official NSE UDiFF ZIP downloads returned HTTP 502 during this round. No new official rerun is claimed; the previously committed official derived evidence is preserved.

**Decision:** #9's **100% WR / 0% DD / +980.3% ROI claim remains unverified and rejected as proof**. Bot status remains **NOT_READY_NOT_APPROVED** and the multi-instrument gate **NOT_MET**.

Evidence: `data/causal_gate/`, `data/source_audit/`, `data/addyfu_minute_union_manifest.json`, and `harness/data/deep_otm_causal_gate.json`.

Offline verification:

```bash
python3 backtest/deep_otm/verification_8_9/scripts/verify_causal_gate.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_resume_bundle.py --stage
```

With restored external raw inputs, the portable scripts are:

```bash
python3 backtest/deep_otm/verification_8_9/scripts/restore_addyfu_union.py \
  --output-dir /path/to/addyfu-minute-all \
  --manifest-out /path/to/addyfu_minute_union_manifest.json --workers 4

ADDYFU_MINUTE_PARQUET_DIR=/path/to/addyfu-minute-all \
ADDYFU_MINUTE_MANIFEST=/path/to/addyfu_minute_union_manifest.json \
MVIGNESH_PARQUET_DIR=/path/to/mvignesh-stocks \
MVIGNESH_MANIFEST=/path/to/mvignesh_top10_manifest.json \
/path/to/python backtest/deep_otm/verification_8_9/scripts/continuous_bhairava_scan.py \
  --output-dir /path/to/continuous-output --workers 4

BHAIRAVA_RISSIN_CONTRACT_DIR=/path/to/rissin \
BHAIRAVA_MANISH_CONTRACT_DIR=/path/to/manish \
ADDYFU_PARQUET_DIR=/path/to/addyfu-options \
VED_TAR=/path/to/dhan_live_expiry_contracts.tar \
CAUSAL_GATE_OUTPUT_DIR=/path/to/main-replay \
/path/to/python backtest/deep_otm/verification_8_9/scripts/run_combined_raw.py
```

See `memory/2026-12-24/causal-bhairava-real-data-gate.md` for the complete result ledger and backup/restore commands.

## Reproduction

From the repository root:

```bash
python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_extended_results.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_free_source_search.py
```

Both verifiers use only the Python standard library and the committed derived ledgers. To regenerate the original derived analysis, restore the raw contract CSVs using `data/bhairava_contract_manifest.json`, then use an environment with pandas and pyarrow and set `BHAIRAVA_CONTRACT_DIR`:

```bash
BHAIRAVA_CONTRACT_DIR=/path/to/restored/contracts python3 backtest/deep_otm/verification_8_9/scripts/analyze_bhairava.py
python3 backtest/deep_otm/verification_8_9/scripts/analyze_p123.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage
```

For the original remote row-group restore, the compact CSV serialization can differ from the old hash even when every row and derived market metric matches. Use the explicit flag only together with the derived replay comparison in `run_combined_raw.py`; it does not bypass row-count or market-data verification:

```bash
python3 backtest/deep_otm/verification_8_9/scripts/restore_bhairava_contracts.py \
  --manifest backtest/deep_otm/verification_8_9/data/bhairava_contract_manifest.json \
  --remote-manifest backtest/deep_otm/verification_8_9/data/bhairava_remote_download_manifest.json \
  --output-dir /path/to/rissin/contracts --allow-serialization-difference
```

For the extended bundle, restore the Manish contracts with `scripts/restore_manish_contracts.py`, then combine the restored directories and run:

```bash
BHAIRAVA_CONTRACT_DIRS=/path/to/rissin/contracts:/path/to/manish/contracts python3 backtest/deep_otm/verification_8_9/scripts/analyze_extended_bhairava.py
CONSTITUENT_DIR=/path/to/40/constituent/CSVs python3 backtest/deep_otm/verification_8_9/scripts/test_constituent_signals.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_extended_results.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_free_source_search.py
```

The staged evidence is `harness/data/deep_otm_verification_8_9.json`, `harness/data/deep_otm_verification_8_9_extended.json`, `harness/data/deep_otm_free_source_search.json`, and `harness/data/deep_otm_addyfu_verification.json`. Source URLs, remote file metadata, download bytes and compact-file SHA256 hashes are in `source_manifest.json` and `extended_source_manifest.json`.

## Required before any strategy pass

- #8: authorized ThetaData/P123 coverage for the actual input symbols, including genuine quotes, expiries, strikes, Greeks/OI where required, lot multipliers, costs and complete entry/exit coverage.
- #9: raw 1-minute data for all ten constituents, complete exact-expiry NIFTY chains, all sessions including non-traded days, a causal implementation of `post_surge`/entry/exit/ratchet rules, and fill/cost evidence.
- Both: a second genuinely different instrument, preferably four, with consistent direction, WR/net/drawdown behaviour and out-of-sample validation.
