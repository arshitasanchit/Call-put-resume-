# Reference replay expansion — 2026-12-26

Compact derived evidence from the follow-up raw-data deep dive. **Research only; not live-trading approval.**

## Contents

- `reference_replay_expansion_summary.json` — consolidated results and gates.
- `wide_condor_restored_replay_*` — original wide-weekly-condor rules replayed over restored Kaggle NIFTY option/spot CSVs for 2021-10-01 through 2024-09-30. The replay has 153 trades; 150 overlap the original log with matching strikes and exit reasons, but five original-only and three replay-only trades remain.
- `rs1_original_rissin_*` — original ₹1 far-OTM expiry-selling rules on rissin expiry-day chains through 2026-07-21, with `open` and `prev_close` entry sensitivities. The reference period has 42 available expiry dates and 10 unavailable dates.
- `last30_original_rissin_*` — original last-30-minute OTM-selling rules on the same raw chains. Gross win rate and after-cost net result are kept separate.
- `maxpain_corrected_*` and `maxpain_trademarkk_crosscheck.json` — corrected monthly-contract max-pain replay and the limited TradeMarkk cross-check. The earlier mixed-expiry OI aggregation was corrected; it is not a full 60-trade verification.
- `scripts/` — compact provenance scripts used for the replays. They are **not standalone offline verifiers**: they expect the original `common_nifty_backtests` checkout and authorized restored raw data at the scratch paths recorded in the scripts. Supply those paths explicitly before running; do not treat a failed/missing raw input as a strategy result.

## Interpretation limits

- Raw parquet, tar, ZIP, gzip, CSV extracts and other raw market artifacts remain in `/tmp` and are not repository-durable here.
- Third-party rissin, TradeMarkk and Kaggle data are not official fill evidence. TradeMarkk spot was used for parity/underlying in the rissin adapters.
- The ₹1 and last-30-minute reference pages cover 2025-10-01 through 2026-09-30; raw replay coverage ends 2026-07-21. Do not compare their full-period headlines as though all 52 trades were independently reproduced.
- The last-30-minute strategy has a high **gross** win rate but loses after costs. The ₹1 replay is timestamp/source sensitive and is not full verification.
- No candidate passes the minimum-two-instrument gate. Bot remains **NOT_READY_NOT_APPROVED** and the multi-instrument gate remains **NOT_MET**.
