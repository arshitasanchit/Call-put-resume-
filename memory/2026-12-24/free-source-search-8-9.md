# Free public-source search for #8/#9 (2026-12-24)

## Request and boundary

Bhai ne #8 p123 aur #9 Bhairava ke missing genuine data ke liye free web/YouTube deep search karne ko kaha. Main ne public sources search kiye aur sirf bounded range probes Chalaye. Koi payment, signup, CAPTCHA/login bypass, full multi-GB download, live trade, deployment ya promotional action nahi kiya.

## #8 p123

- Actual input symbols ke liye authorized ThetaData/P123 historical coverage ab bhi missing hai.
- Existing offline cache result preserve hai: 492 raw rows → 13 zero-quantity exclusions → 479 analyzed; 155 executed + 324 skipped; 37.4194% WR, −$14,435.00, PF 0.5209.
- Cache Greeks/OI zero hain. Public SPY/AAPL/TSLA or other symbol alternatives actual inputs se match nahi karte.
- **Status:** not independently verified; no new full genuine-data backtest claimed.

## #9 Bhairava — free source leads

Existing extended diagnostic covers **29/37 exact contracts through 2026-09-21**, with eight uncovered claims: 2026-09-28, 2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09, 2026-11-16.

Public Kaggle dataset family `vaibhav9401/nifty-raw-ticks-2026-<date>` contains full-mode NIFTY options tick JSONL for seven of those dates: **2026-10-05, 2026-10-12, 2026-10-19, 2026-10-26, 2026-11-02, 2026-11-09, 2026-11-16**. `2026-09-28` direct view/list returned HTTP 403 and was not bypassed.

The JSONL files are approximately 2.9–3.1 GB each and are time-sorted by `received_at`; HTTP Range requests returned 206 and supported bounded reads. No full JSONL file was downloaded or committed. The uploader/feed provenance is not documented in inspected metadata, so these are third-party full-mode tick data, not official NSE fill evidence.

Small metadata parquet files supplied exact target instrument tokens/symbols for six targets. Dataset metadata reports **lot_size 65**, while the Bhairava source engine uses **LOT_SIZE 75**; official NSE lot verification is still required. `2026-10-05` has no inspected metadata parquet.

Other sources checked:

- `pawanmali/nifty-intraday-option-chain-snapshots`: 1,181,909 rows and sessions including 2026-11-16, but exact target 25200 PE expiry 2026-11-17 is absent; available expiries were 2026-11-23 and 2026-12-29.
- `mvignesh2k19/nifty50-stocks-1min-2021-2026-mirror`: HDFCBANK coverage ends 2026-06-19; not suitable for missing Sep–Nov sessions. Companion Upstox 2026 source was not publicly accessible in inspected requests and was not bypassed.
- YouTube Stocks Rin video `cZwJ4IOGWJ8`: claims history from Aug 2021 but page/comments contain subscription/payment signals; not verified free.
- MaticAlgos video `7lgfJuOMOaw`: private on direct open; claimed free API could not be verified.
- OpenChart video `5U20BSxMi_E`: open-source library lead, but broker/API source and expired-option coverage remain unverified.

## Bounded entry probes

| Date / target | Window UTC | Range requests / bytes | Selected rows | Ledger start matches | Ledger peak matches | Ledger exit matches |
|---|---|---:|---:|---:|---:|---:|
| 2026-10-12, 22550 PE, token 11421442 | 03:45–03:46 | 41 / 23,592,960 | 90 | 3 | 1 | 0 |
| 2026-11-16, 25200 PE, token 11621122 | 04:50–04:51 | 41 / 23,592,960 | 87 | 4 | 0 | 0 |

These are **entry-minute diagnostics only**. They do not replay the full trade, validate causal `post_surge`/signal/exit/ratchet rules, prove fills/costs, or prove the 100% WR claim.

## Evidence and verification

- Compact evidence: `backtest/deep_otm/verification_8_9/data/free_source_search.json`.
- Summary: `backtest/deep_otm/verification_8_9/results/free_source_search_summary.json`.
- Staged evidence: `harness/data/deep_otm_free_source_search.json`.
- Verifier: `python3 backtest/deep_otm/verification_8_9/scripts/verify_free_source_search.py` → PASS.
- Substantive delivery commit: `efe07a3dc0178e4c167b364401c29b18a3d7a756`; draft PR #1 branch `vibe/rulebook-72a178`.
- Original, extended and central verifiers also pass.
- Raw tick rows, raw 1-minute CSVs and multi-GB archives are not committed.

## Resume point

For a full #9 replay, obtain/approve bounded range-based restore from the public raw-tick source or provide authorized complete exact-expiry chains and all-session Top-10 constituent data; verify official lot size, causal signal/exit rules, fills and costs. #8 still needs authorized ThetaData/P123 actual-symbol coverage. Minimum 2 genuinely different instruments (preferably 4) with consistent results and OOS evidence remain required. **Bot `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`.**
