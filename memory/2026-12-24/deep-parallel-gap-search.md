# Deep parallel gap search for #8/#9 (2026-12-24)

## User request

User ne kaha: verify karo, gaps fill hone tak digte raho, multiple windows par parallel chunks mein search karo, 20 parallel chunks aur 3–50 lots/chunks ke saath no-timeout jaisa run karo.

## Safe interpretation

Is request ko **lightweight public metadata/search chunks** ke roop mein interpret kiya ja raha hai, position-sizing lots ke roop mein nahi. Execution **20 workers maximum**, **50 tasks maximum per batch**, explicit per-request timeout, cache/resume checks, aur chhote bounded downloads ke saath hoga. Multi-GB files, access-control bypass, payment/signup, live trading aur deployment approved nahi hain. “No timeout” literally apply nahi hoga; tool/sandbox limits aur rate limits respect kiye jayenge.

## Current gaps to target

- #9: full 2026-11-16 exact-contract 1-minute chain; all-session Top-10 constituents; causal post_surge/signal/exit/ratchet rules; fills/costs. Existing addyfu restoration covers 36/37 exact claims, but is diagnostic only.
- #8: authorized ThetaData/P123 coverage for actual input symbols; no matching complete public dataset found in earlier focused search.
- Official NSE EOD high/low/lot checks are useful cross-checks but do not prove intraday fills or causal strategy validation.

## Plan

1. Reuse existing scratch caches and manifests; do not redownload known files.
2. Run bounded parallel metadata/search chunks across new public windows/sources with explicit timeouts.
3. Record HTTP status, bytes, hashes where downloaded, coverage and rejection reasons.
4. Fail closed on missing required fields; never invent prices, constituents, fills, lots or results.
5. Update this log, STATE.json, CHECKPOINT.md, RESTORE.md, JOURNEY.md, STRATEGY_REGISTER.md and harness/data on milestones; deliver through existing draft PR #1.

## Bounded search execution

- Completed **50 lightweight metadata/search tasks** with a **20-worker pool**, per-host caps and explicit 15–25 second timeouts. Results were saved incrementally in external scratch storage; no multi-GB raw archive was downloaded.
- GitHub/Kaggle searches found new leads including `Ved-Aghera-15/dhan-nifty-sensex-options-1min`, `npartha/nifty-50-weekly-options-1-minute-ohlcv-oi`, and `myawshome259-a11y` samples. The latter samples do not cover the required Nov-16 session; the npartha option file ends 2026-11-04. No #8 authorized ThetaData/P123 actual-symbol coverage was found.
- Addyfu release inspection found `minute-2026-11/minute_2026-11-16.parquet` (**10,564,723 bytes**, SHA256 `9f1d82734a1951a50b95d38e88c0e6cec179fd01745401bbf8d8cb5b71213383`). It contains all ten Top-10 stocks with **360 bars each** and NIFTY 50 with 375 bars. Raw parquet remains external.

## VED exact-contract restoration

- `Ved-Aghera-15/dhan-nifty-sensex-options-1min` release `data-v1` contains `dhan_live_expiry_contracts.tar` (**92,492,288 bytes**). The repository `SHA256SUMS.txt` hash matched: `6e27f228e774f4f9774c45804dc4d598b3d743fceedf9daf3c4210d5e0f3fbf2`.
- Hash-verified member `live/NIFTY_2026-11-17_2026-11-16.json.gz` contains exact contract `NIFTY-Nov2026-25200-PE`: **385 IST bars**, no duplicate timestamps, high **124.0**, low **42.0**, matching official NSE UDiFF high/low and lot **65**.
- Combined original + extended + addyfu + VED diagnostics now cover **37/37 exact claims**, through 2026-11-16. Entry bar found **37/37**, entry close exact **14/37**, entry in range **36/37**, peak after entry **36/37**, exit after entry **37/37**, causal entry→peak→exit **29/37**. Timestamp causal counts are **30/37 at −1, 29/37 raw, 28/37 at +1 minute**.
- Fixed-15m predetermined-entry/different-exit diagnostic: **37/37 positive before costs**, net **₹108,542.25 at quantity 75** and **₹94,069.95 at official quantity 65**. This is not causal signal, fill, cost or 100% WR validation.
- Nov-16 Top-10 pre-entry diagnostic using the unchanged engine: direction/breadth gate passed **0/1 at −1 minute, 0/1 raw, 1/1 at +1 minute**. Raw-time put breadth was 60%, but lead return was positive, so the PE gate failed. `post_surge` remains undefined; this is not a full signal replay.

## Verification and resume point

- `python3 backtest/deep_otm/verification_8_9/scripts/verify_ved_results.py --stage` → **PASS**.
- Raw VED tar/member, addyfu options, official NSE and addyfu minute hash verification → **PASS**.
- New durable evidence: `data/ved_download_manifest.json`, `data/addyfu_minute_download_manifest.json`, `data/ved_derived_manifest.json`, `data/ved/`, `results/bhairava_ved_combined_summary.json`, and `harness/data/deep_otm_ved_verification.json`.
- #9 remains **unverified/rejected as proof**. Remaining gates: causal `post_surge`/signal/exit/ratchet specification, all-session Top-10 constituents including non-traded days, fills/costs, independent replay, #8 authorized actual-symbol coverage, and minimum two (preferably four) instruments with OOS evidence. Bot remains `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`.

Substantive delivery commit: `9b7354b15ecec297b7b368b8c9213bd6bdc367b6`; exact resume metadata update follows.

## Combined all-session constituent restoration and diagnostic

- Addyfu monthly bounded restore completed **31 files / 295,757,751 bytes**, each verified against the release API SHA256 digest. Six claimed dates had no addyfu asset: 2026-01-05, 01-12, 02-16, 02-23, 03-09 and 03-16.
- `mvignesh2k19/nifty50-stocks-1min-2021-2026-mirror` supplied the ten Top-10 per-stock parquet files (about 60 MB), with computed hashes recorded. Its README describes a repack of the MIT-licensed `shreyashautomation/nifty50-1min-data`; original source is unstated and survivorship bias applies. Early missing dates have **375 bars/stock**.
- Combined mirror (through 2026-06-19, with addyfu fallback) + addyfu later sessions restored source data for **37/37 claimed sessions**. **32 sessions** produced at least one valid pre-entry evaluation; **2026-09-28** is partial; five sessions have no valid 30-minute warmup: **2026-02-23, 04-20, 06-29, 10-12, 10-19**. There are **17 shift-level failures**, preserved individually rather than discarding valid shifts.
- Evaluated-shift diagnostics:

| Shift | Sessions | Direction gate | Velocity gate | Breadth gate | Volume evaluable / pass | Source-invariant diagnostic |
|---|---:|---:|---:|---:|---:|---:|
| −1 minute | 31 | 15 | 0 | 19 | 30 / 4 | **0** |
| Raw | 31 | 10 | 1 | 13 | 30 / 2 | **0** |
| +1 minute | 32 | 13 | 1 | 18 | 31 / 3 | **0** |

- The source `is_traded=False` rows mean **cash/no-trade**, not exchange holidays. Nine claimed dates overlap that source no-trade list: 2026-03-09, 04-06, 05-11, 05-18, 05-25, 06-01, 06-08, 06-15 and 07-27. This is a material ledger-consistency warning.
- `post_surge`, Omega, ratchet exits, fills and costs remain unavailable because the source engine has no complete causal raw-data-to-signal implementation. These are pre-entry diagnostics, not a full backtest or proof of 100% WR.
- Verification: `python3 backtest/deep_otm/verification_8_9/scripts/verify_all_constituents.py --stage` and raw addyfu/mirror hash verification → **PASS**. Staged evidence: `harness/data/deep_otm_all_constituents.json`; derived manifest: `data/all_constituents_derived_manifest.json`.

Substantive delivery commit for combined constituent diagnostics: `dbcd79c8f8b2d2bca248cd6deb4cf51713217caf`; exact resume metadata update follows.
