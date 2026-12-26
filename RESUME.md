# New-sandbox resume guide

Research date: 2026-12-26
Repository: `arshitasanchit/Call-put-resume-`  
Draft PR: https://github.com/arshitasanchit/Call-put-resume-/pull/1  
Branch: `vibe/rulebook-72a178`

Ye guide naye sandbox/chat ke liye hai. Chat transcripts par depend NAHI karna; repo ke scripts, manifests, derived evidence aur memory logs se resume karna.

## 0. One-command auto resume

Naya sandbox mein repo absent ho to ye **ek single shell command** use karo (clone + PR checkout + auto apply):

```bash
gh repo clone arshitasanchit/Call-put-resume- /workspace/github__arshitasanchit__Call-put-resume- -- --depth 1 && cd /workspace/github__arshitasanchit__Call-put-resume- && gh pr checkout 1 --repo arshitasanchit/Call-put-resume- && python3 resume.py --apply
```

Agar repo already cloned/check-out hai to repository root se sirf ye command chalao:

```bash
python3 resume.py --apply
```

Command output hi **complete A-to-Z resume packet** deta hai: poora `AGENTS.md` rulebook, memory index, exact next action, pending input aur open recovery items. Agent ko us output ke rules apply karke `next_action` se continue karna hai; chat copy-paste ya alag manual reconstruction ki zarurat nahi. Durable copies `resume/latest.json` + `resume/latest.md` banti hain, `STATE.json.auto_resume` update hota hai aur dated `memory/` log/index append hota hai. Isme standard library ke alawa koi dependency nahi hai.

Script khud raw market data download, trading, deployment ya git push NAHI karta. Agent ko `AGENTS.md` follow karna hai aur delivery normal reviewed PR workflow se karni hai. Agar koi required file/verifier/secret/raw-artifact check fail ho to script fail-closed rahega.

## 1. Clone aur checkout

```bash
gh repo clone arshitasanchit/Call-put-resume- /workspace/github__arshitasanchit__Call-put-resume- -- --depth 1
cd /workspace/github__arshitasanchit__Call-put-resume-
gh pr checkout 1 --repo arshitasanchit/Call-put-resume-
```

Agar repo already cloned hai to `git fetch origin` ke baad usi PR checkout command se latest branch le lena. Clone mein TLS CA error aaye to environment ke proxy CA bundle ko `SSL_CERT_FILE` mein set karna; certificate verification disable NAHI karna.

## 2. Pehle ye files padho

1. `AGENTS.md` — common rulebook.
2. `resume/latest.md` — latest automatic scan packet; agar missing ho to `python3 resume.py --apply` chalao.
3. `STATE.json` — exact current resume-point.
4. `STRATEGY_REGISTER.md` — sab candidates ke results, coverage, capital aur limitations.
5. `CHECKPOINT.md` — project diary.
6. `RESTORE.md` — imported/unimportable data aur recovery ledger.
7. `memory/README.md` aur `memory/2026-12-25/auto-resume.md` — latest detailed work log.
8. `backtest/deep_otm/verification_8_9/README.md` — #8/#9 evidence aur reproduction details.
9. `harness/data/` — staged machine-readable evidence.

Current candidate ranking (2026-12-26): `memory/2026-12-26/reference-verification-ranking.md`. Machine-readable summary: `backtest/deep_otm/closest_to_100/reference_verification_summary.json`. Follow-up replay evidence: `backtest/deep_otm/closest_to_100/reference_replay_expansion/README.md`. Read these before continuing; `STATE.json.next_action` points to them.

## 3. Current verified snapshot

- #9 exact option-contract diagnostic coverage: **37/37**; causal entry→peak→exit **29/37**; official NSE high/low and lot checks for eight target dates **8/8**, lot **65**.
- Combined Top-10 constituent source files cover **37/37 claimed sessions at file level**. **32 sessions** have valid pre-entry evaluations; **2026-09-28** is partial; five early entries lack the required 30-minute warmup: **2026-02-23, 04-20, 06-29, 10-12, 10-19**. **17 shift failures** are preserved.
- Evaluated source-invariant diagnostic passes **0 shifts at −1/raw/+1 minute**. This is a pre-entry diagnostic, not a full causal backtest.
- New continuous scan covers **43/43 traded+cash dates / 15,024 evaluated minutes**. Claimed entries: **0/31 source-invariant passes**, **6/37 unevaluable**. The separate backup 28-row variant has only **13/28 exact entry-close contracts covered**; 15 remain unmatched.
- New raw replay again confirms **29/37** main-ledger causal range sequences and finds conflicting source ledger variants. #9 100% WR claim remains **unverified/rejected as proof**. #8 p123 remains not independently verified. Bot is **NOT_READY_NOT_APPROVED**; multi-instrument gate is **NOT_MET**.
- Raw multi-GB archives and raw 1-minute CSV/parquet files are intentionally **not committed**. Their URLs, byte counts and SHA256 hashes are in the manifests below.

## 4. Offline verification — raw data ke bina

From repository root:

```bash
python3 backtest/deep_otm/verification_8_9/scripts/verify_resume_bundle.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_results.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_extended_results.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_free_source_search.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_addyfu_results.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_ved_results.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_all_constituents.py --stage
python3 backtest/deep_otm/verification_8_9/scripts/verify_causal_gate.py
python3 backtest/deep_otm/recompute_metrics.py
```

Sab commands ka expected result **PASS** hai. #9 ka claim phir bhi unverified rahega; verification data integrity/derived evidence check karta hai, strategy approval nahi.

## 5. Raw data restore — jab genuinely required ho

`/tmp` ya kisi purane sandbox ka scratch directory resume dependency nahi hai. Naye sandbox mein sirf targeted files restore karna; multi-GB wholesale download NAHI.

### Restore manifests

- Original/extended option contracts: `data/bhairava_contract_manifest.json`, `data/bhairava_extended_contract_manifest.json`, `source_manifest.json`, `extended_source_manifest.json`.
- Addyfu options and official NSE files: `data/addyfu_download_manifest.json`, `data/addyfu_official_manifest.json`.
- VED Nov-16 exact contract: `data/ved_download_manifest.json`.
- Combined constituent inputs: `data/addyfu_minute_all_manifest.json`, `data/addyfu_minute_union_manifest.json`, `data/mvignesh_top10_manifest.json`.
- Continuous/backup causal-gate evidence and source aggregate audit ledgers: `data/causal_gate/`, `data/source_audit/`.
- Sanitized 50-task public search evidence: `data/deep_parallel_search_results.json` and `data/deep_parallel_search_manifest.json`.

### Addyfu minute files

```bash
python3 backtest/deep_otm/verification_8_9/scripts/restore_addyfu_union.py \
  --output-dir /path/to/addyfu-minute-all \
  --manifest-out /path/to/addyfu_minute_union_manifest.json \
  --workers 4
```

Script release API SHA256 digest verify karta hai, monthly bounded chunks use karta hai aur maximum four concurrent downloads rakhta hai. `restore_addyfu_union.py` dono trade aur cash audit date lists ka union (43 unique dates) restore karta hai; missing assets fail-closed record hote hain.

Continuous causal-gate replay ke liye `continuous_bhairava_scan.py`, `run_combined_raw.py`, `scan_backup_chunk.py`, `run_backup_variant.py` aur `reconcile_bhairava_source.py` use karo. Exact environment variables aur commands `backtest/deep_otm/verification_8_9/README.md` ke **Continuous real-data causal gate** section mein hain. Raw dirs ko environment variables se supply karo; /tmp scratch resume dependency NAHI hai.

### Mirror Top-10 files

```bash
python3 backtest/deep_otm/verification_8_9/scripts/restore_mvignesh_top10.py \
  --output-dir /path/to/mvignesh-stocks \
  --manifest-out /path/to/mvignesh_top10_manifest.json \
  --workers 4
```

### VED live-expiry tar

```bash
gh release download data-v1 \
  --repo Ved-Aghera-15/dhan-nifty-sensex-options-1min \
  --pattern dhan_live_expiry_contracts.tar \
  --dir /path/to/ved
```

The analyzer verifies the tar and member hashes before extraction.

### Combined constituent analyzer

Use a Python environment that already has pandas, numpy, scipy and pyarrow; do not install packages without approval.

```bash
ADDYFU_MINUTE_PARQUET_DIR=/path/to/addyfu-minute-all \
ADDYFU_MINUTE_MANIFEST=/path/to/addyfu_minute_all_manifest.json \
MVIGNESH_PARQUET_DIR=/path/to/mvignesh-stocks \
MVIGNESH_MANIFEST=/path/to/mvignesh_top10_manifest.json \
/path/to/python backtest/deep_otm/verification_8_9/scripts/analyze_all_constituents.py
python3 backtest/deep_otm/verification_8_9/scripts/verify_all_constituents.py --stage
```

VED option analyzer ke liye exact environment variables aur command `backtest/deep_otm/verification_8_9/README.md` mein hain.

## 6. Rules aur agla exact kaam

- Metadata search: maximum **20 workers**, per-host caps; downloads: maximum **4 concurrent**, explicit timeouts, cache/resume checks.
- Koi multi-GB wholesale download, CAPTCHA/login/access-control bypass, payment, signup, deployment ya live trading NAHI.
- Missing prices, constituents, fills, lots, margins, costs ya causal rules invent NAHI; fail closed.
- Har milestone par `STATE.json`, `CHECKPOINT.md`, `RESTORE.md`, `STRATEGY_REGISTER.md`, `harness/data/` aur `memory/` update; `[mid-round]` commits aur existing draft PR update.
- Agla #9 gate: causal `post_surge`/signal/exit/ratchet specification, warmup/lookback rules without lookahead, fills/costs aur independent replay. Naya continuous/backup diagnostic bhi fail-closed rahta hai: 0/31 claimed-entry invariant passes, 6 unevaluable, backup 15/28 unmatched.
- #8 ke liye authorized ThetaData/P123 actual-symbol coverage required.
- Bot readiness ke liye minimum **2 genuinely different instruments, preferably 4**, consistent results aur OOS validation required.
- Purani repo `arshitasanchit/-tradebot-call-put` ka full ~13.3 GB clone NAHI karna; targeted API/blob-less reads use karna. Uske existing draft PR #17 ko bhi latest evidence ke saath update karna ho to pehle uski branch/head verify karna.

## 7. Delivery

Naya kaam isi targeted draft PR #1 ke `vibe/rulebook-72a178` branch par update karna. Direct `main`/`master` push NAHI. Har delivery ke baad PR head, body, verifiers aur secret/raw-artifact scans verify karna.

## 8. CI

`.github/workflows/ci.yml` har pull request par `python3 resume.py` chalaata hai, jo saare offline verifiers aur bootstrap checks run karta hai. CI ek clean `git archive HEAD` copy mein `python3 resume.py --apply` bhi test karta hai, taaki naye sandbox/portable checkout ka one-command apply verify ho. Main CI report-only mode use karta hai; ye raw data download, trading, deployment ya automatic push NAHI karta. Local equivalent:

```bash
python3 resume.py
git diff --check
```
