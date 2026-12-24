# RESTORE.md — IMPORT / RECOVERY LEDGER

Har item ya to repo-durable hai ya is ledger me tracked hai. Secret scan ke bina koi data commit NAHI hoga.

## Imported complete

| Item | Location | Status |
|---|---|---|
| Chat 1 full transcript | `chats/chat1.txt` | IMPORTED — secret scan placeholders only |
| Chat 2 full transcript | `chats/chat2.txt` | IMPORTED — secret scan placeholders only |
| Backtest scripts | `backtest/*.py` | IMPORTED |
| Per-trade results 2020–2024 | `backtest/results/`, `harness/data/expiry_put_results/` | IMPORTED |
| Aggregate results | `backtest/results/aggregate.json`, `harness/data/expiry_put_aggregate.json` | IMPORTED |
| Compact expiry-day PE settlements | `backtest/data/settlements/` | IMPORTED |
| Data manifest + expiry-day list | `backtest/data/` | IMPORTED |
| Candidate #2 independent scripts, raw/filled results, original comparison log and coverage ledger | `backtest/expiry_condor/`, `harness/data/expiry_condor_comparison.json` | IMPORTED |
| Candidate #3 independent scripts, compact trades/results, source rules, hashes and comparison ledger | `backtest/weekly_strangle/`, `harness/data/weekly_strangle_comparison.json` | IMPORTED |
| Candidate #4 TPMR unchanged source code, compact original/rerun logs, input hashes, cutoff validator and year-wise analysis | `backtest/tpmr/`, `harness/data/tpmr_comparison.json` | IMPORTED |
| Candidate #5 PSAR source rules, bounded aligned/raw trade logs, NSE roll manifest, coverage ledger and comparison evidence | `backtest/psar/`, `harness/data/psar_comparison.json` | IMPORTED |
| Central register for all five strategies, tests, coverage, results, capital and ongoing update rule | `STRATEGY_REGISTER.md`, `memory/2026-12-24/strategy-register.md` | IMPORTED |
| Multi-instrument (minimum 2, preferably 4, consistent results), stock-options eligibility, small-capital calculation and bot-ready gate | `AGENTS.md` section 13, `STRATEGY_REGISTER.md`, `memory/2026-12-24/multi-instrument-gate.md` | IMPORTED |
| Deep-OTM research screen, exact source files/logs, recompute script, source hashes, claim audit and staged JSON | `backtest/deep_otm/`, `harness/data/deep_otm_research.json`, `memory/2026-12-24/deep-otm-research.md` | IMPORTED |
| Candidates #8/#9 bounded verification: p123 parser/cache reconciliation, Bhairava derived comparison/timestamp ledgers, compact restore manifest with raw-file hashes, source manifests and standalone verifier | `backtest/deep_otm/verification_8_9/`, `harness/data/deep_otm_verification_8_9.json`, `memory/2026-12-24/deep-otm-verification-8-9.md` | IMPORTED — derived evidence only; raw 1-minute CSVs and remote archive not committed |
| Candidate #6 bounded genuine NIFTY chunk: unchanged source, exact scripts, 12-session input manifests, four variant trade logs/summaries, original comparison, official verification and standalone verifier | `backtest/deep_otm/kaggle_nifty_genuine_chunk/`, `harness/data/deep_otm_kaggle_nifty_chunk.json`, `memory/2026-12-24/deep-otm-kaggle-nifty-chunk.md` | IMPORTED |
| Candidates #7/#10/#11 bounded Q4 genuine NIFTY chunk: unchanged source scripts, 210 targeted input manifests, 62-session coverage ledger, raw/F1+1 and fixed/official-lot results, original comparisons and standalone verifier | `backtest/deep_otm/genuine_nifty_candidates/`, `harness/data/deep_otm_genuine_candidates.json`, `memory/2026-12-24/deep-otm-genuine-candidates.md` | IMPORTED — historical metadata count includes 2021-12-31; see correction below |
| HF multi-expiry Q4 chain-completion bundle: 14 hash-verified HF option files + NIFTY index references, Kaggle merge rule, 61 in-window sessions, six #10/#11 variants, exact #11 18/18 Q4 reproduction, compact/raw verifier | `backtest/deep_otm/hf_multi_expiry_q4/`, `harness/data/deep_otm_hf_multi_expiry_q4.json`, `memory/2026-12-24/deep-otm-hf-chain-completion.md` | IMPORTED — raw archives not committed |
| AGENTS.md §2 referenced repo skills (`api-anything`, `obscura`, `reverse-api-engineer` with references and licenses) | `.agents/skills/` | IMPORTED — targeted API copy from old repo `arshitasanchit/-tradebot-call-put` (full clone nahi); secret scan clean. Third-party SKILL.md content repo safety rules se upar NAHI (§10); CAPTCHA/2FA/access-control bypass forbidden (§2) |

## Not duplicated — recovery path

- Raw multi-GB NIFTY packaged data purani repo `arshitasanchit/-tradebot-call-put` ke `bot2/harness/data/back test bank/` me rahega. Restore: `backtest/restore_nifty_year.py` with `TRADEBOT_REPO` pointing to blob-less clone.
- Full EOD dumps duplicate NAHI kiye; compact expiry-day PE settlement CSVs included hain. Recovery: purani repo `india_eod_options` / NSE bhavcopy se.
- 2025 Dhan rolling data abhi import/validate NAHI hua; format Kaggle CSV se different hai.
- Candidate #2 raw Kaggle/HF multi-GB datasets repo me duplicate NAHI kiye; scripts + hashes + coverage ledger restore path hain.
- Candidate #2 partial Dhan rolling chains full-chain PCR ke liye sufficient NAHI hain; unhe invent karke use NAHI kiya.
- Candidate #3 raw HF parquet and Kaggle futures archives are not duplicated; `backtest/weekly_strangle/data/input_manifest.json` + restore helpers are the recovery path. Genuine F1 futures after 2024-10-31 are still required for a full #3 rerun.
- Candidate #4 raw NIFTY 1-minute CSVs are not duplicated; `backtest/tpmr/data/input_manifest.json` contains URLs and SHA256 hashes, and `tools/prepare_research_data.py` rebuilds the exact 888,302-bar research window.
- Candidate #5 raw Kaggle futures package and public spot CSVs are not duplicated. Restore the Kaggle package with `backtest/weekly_strangle/tools/kaggle_futures_package/`; `backtest/psar/data/input_manifest.json` records the F1 file hashes and spot URLs/hashes. The 37 NSE roll-verification files are represented by `backtest/psar/data/roll_calendar_manifest.json`, not committed as raw archives.
- Deep-OTM full-period NSE option chains are not duplicated; the included compact original logs and source hashes are evidence, not a replacement for raw chain replay. Restore from an authorized NSE/broker/lake source before any independent deep-OTM backtest.
- Candidate #6 bounded chunk raw Kaggle 2021 Q4 CSVs and NSE bhavcopy zips are not committed; `backtest/deep_otm/kaggle_nifty_genuine_chunk/data/*_input_manifest.json` records targeted URLs, byte counts and SHA256 hashes for restore.
- Candidates #7/#10/#11 raw Q4 Kaggle CSVs and September futures warmup files are not committed; `backtest/deep_otm/genuine_nifty_candidates/data/input_manifest.json` records all 210 URLs, byte counts and SHA256 hashes for targeted restore.
- HF multi-expiry raw parquet files and NIFTY index are not committed; `backtest/deep_otm/hf_multi_expiry_q4/data/input_manifest.json` records the 14 targeted HF files and index URL/byte/SHA256 values. `prepare_data.py` rebuilds the external combined parquet from verified HF + Kaggle inputs; `data/coverage.json` records the 61 in-window sessions and 75 lookback days.
- Bhairava raw constituent data and complete exact-expiry option chains for all 37 claims are not duplicated. The bundle includes derived diagnostics and `data/bhairava_contract_manifest.json` with remote row groups, row indices and raw-file SHA256 hashes; raw 1-minute CSVs are not committed. Restore authorized raw constituents/chains and replay every session before validating the claim. The remote HF Parquet archive is represented by URL/metadata in `verification_8_9/source_manifest.json`, not committed.
- p123 full ThetaData coverage beyond the small offline cache is not duplicated. The included cache and hashes support the recorded offline rerun only; restore authorized full coverage for the actual input symbols for a broader test.

## UNIMPORTABLE LEDGER

| Kya | Kyun nahi import hua | Recovery-path | Owner | Status |
|---|---|---|---|---|
| Raw NIFTY/EOD multi-GB datasets | GitHub file-size limits + repo bloat | Purani repo data packages + `backtest/restore_nifty_year.py` | agent | OPEN — old repo me durable |
| 2025 Dhan rolling data | Naya dataset abhi validate nahi hua | `gh release download data-v1 --repo Ved-Aghera-15/dhan-nifty-sensex-options-1min` pattern se purani repo RESTORE me documented | agent | PENDING-EXTERNAL |
| User-side API keys/tokens/cookies | Secrets never commit/push/chat me | User local environment me hi rakhna | user | CLOSED-BY-POLICY |
| /tmp scratch chunks/logs | Session-ephemeral | Scripts + staged JSON repo me hain; cache se rebuild | agent | OPEN — rebuildable |
| Candidate #2 missing/incomplete expiry-day option sessions (12 dates listed in `backtest/expiry_condor/results/data_coverage.json`) | Required full-chain bars/OI unavailable or incomplete in public sources | Restore from authorized NSE/broker/lake source; do not fabricate PCR or fills | agent | OPEN — external data required |
| Candidate #2 HF zero-filled OI samples | Raw values are preserved, but literal PCR skips many original dates | Both raw and last-observed-nonzero forward-filled variants are included; exact original lake rerun still required for byte-identical validation | agent | OPEN — validation limitation |
| Candidate #3 genuine NIFTY F1 futures after 2024-10-31 and original-lake intraday VIX | Restored public futures package ends 2024-10-31; independent daily VIX is not byte-identical to the original lake | Restore authorized futures/VIX source, then rerun the full period; do not substitute spot or fabricate ATR/VIX | agent | OPEN — external data required |
| Candidate #4 actual futures margin, basis and rollover execution costs | Source backtest models index points and a fixed cost fraction only; no authoritative current margin/rollover dataset was supplied | Obtain authorized broker/exchange margin and futures roll data before live-capital or execution claims | agent | OPEN — external data required |
| Candidate #5 genuine F1 futures after 2024-10-31 and original-lake timestamp convention | Restored public F1 package ends 2024-10-31; Kaggle/spot vendor bars are not byte-identical to the original lake and include partial sessions | Restore authorized full-period F1/original-lake data, then rerun and reconcile all fills; do not substitute spot or fabricate missing bars | agent | OPEN — external data required |
| Candidate #5 partial F1 sessions (nine listed in `backtest/psar/data/data_coverage.json`) and 15 coverage-qualified trades | Required 1-minute bars are incomplete/truncated in the restored public package | Obtain complete authorized F1 sessions; until then label results available-bar/coverage-qualified, not a complete genuine backtest | agent | OPEN — external data required |
| Full-period genuine NSE deep-OTM option chains (strikes, expiry, lot multipliers, unit premiums, liquidity and costs) | Required for a genuine independent deep-OTM buying backtest; compact source logs do not contain all raw chain data. The bounded 12-session #6 chunk does not close this full-period gap | Restore authorized full-period NSE/broker/lake data, then run causal fail-closed tests on at least two preferably four instruments | agent | OPEN — external data required |
| Candidates #7/#10/#11 full-period chains, full IV-rank history and original-lake intraday VIX/futures | Kaggle daily files contain one expiry prefix; bounded Q4 next-weekly chains were recovered from HF, but full-period chains, 252-sample IV history and original-lake bars are not public/authorized here; daily HF-decoded VIX is not the original intraday series | Use `backtest/deep_otm/hf_multi_expiry_q4/` for the bounded diagnostic; restore authorized full-period chains and original VIX/futures before any exact full-period claim | agent | OPEN — bounded Q4 recovery imported; full-period external data required |
| Bhairava raw constituent data and complete exact-expiry option chains for all 37 claims | Bounded Upstox candles cover only 24 contracts through 2026-07-20; 13 claims remain uncovered, raw Top-10 constituents and causal signal/exit implementation are missing, and candle ranges do not prove fills | Restore authorized raw constituent and option data plus the exact signal specification, include non-traded sessions, reconcile fields and independently replay | agent | OPEN — bounded diagnostic imported; external data and signal specification required |
| p123 full ThetaData coverage beyond the included offline cache | The recorded rerun used a small cache with 67.6409% skipped positions and zero Greeks/OI; public alternatives inspected do not provide authorized complete coverage for the actual input symbols | Restore authorized complete ThetaData quotes/expirations/strikes (or a separately validated equivalent) and rerun with coverage and skip reporting | agent | OPEN — external data required |

Sweep-status: is ledger ke alawa koi un-imported valuable item nahi. Har session/round ke end sweep refresh karna mandatory hai.
