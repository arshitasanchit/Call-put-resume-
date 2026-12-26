# Reference verification and risk-adjusted ranking — 2026-12-26

- User requested reference-link data extraction, additional raw-data verification, and a durable resume table.
- Sources inspected: [options-lab](https://github.com/mevishalsonawane-ai/options-lab), [common NIFTY backtests](https://github.com/sachin80d/all-common-nifty-strategy-backtests), [Heston](https://github.com/selvamkamalesan/heston-0930-option-buyer), [TradeEasyWithMe](https://github.com/TradeEasyWithMe/Best-Banknifty-Option-Strategy-100-Successful-Strategy-With-backtested-results), and the Quantsapp/YouTube links below.
- Raw market data remained in `/tmp`; only compact derived evidence is repo-durable.
- Follow-up original-rule replays are preserved in `backtest/deep_otm/closest_to_100/reference_replay_expansion/`; they are bounded research evidence, not full-period or multi-instrument validation.

## Risk-adjusted ranking — research only

| Rank | Candidate | Scenario / use case | Evidence and status |
|---:|---|---|---|
| 1 | **options-lab 0.75% expiry put** | Calm/range-bound expiry days | Independent rissin replay: **76/79 wins = 96.2% WR, +₹36,107.50 quoted**, holdout 29/30. Full 170-session cache: 97.65% WR. Naked short put; loss unbounded. |
| 2 | **options-lab 1% expiry put** | Highest-WR candidate; tail risk must be accepted | Independent rissin replay: **79/79 wins = 100% WR, +₹25,541.41 quoted / +₹26,457.52 roll**, holdout 30/30. Full 170 cache: quoted 99.41%, roll 100%. Cost-model sensitive; naked short put. |
| 3 | **Max-pain call write** | Calm monthly market | GitHub log: **60 trades, 98.33% WR, +₹35,470.70**. Corrected rissin subset: **19/19 wins, +₹15,565.88 fixed-65 net**, with **16/19** causal max-pain/strike matches; full 60 not independently proven. Naked call has unlimited loss. |
| 4 | **Quantsapp max-pain monthly** | Latest calm monthly expiry | Published **12 trades, 100% WR, +₹10,580 before costs / +₹9,990 after costs**. Independent coverage 9/9 wins; last 3 missing. |
| 5 | **Expiry-day ₹1 far-OTM selling** | Quiet expiry sessions | Published **52 trades, 96% gross WR, +₹6,299 before costs / +₹1,563 after costs**. Original-rule rissin replay through 2026-07-21: **41 trades, 39 gross/net wins (95.12%), +₹4,647.50 gross / +₹321.32 net**; last 10 expiry days missing and results are source/timestamp-sensitive. |
| 6 | **Wide weekly condor** | Range-bound weeks | GitHub log: **232 trades, 90.95% WR**. Restored raw replay for 2021-10-01–2024-09-30: **153 trades, 91.50% net WR, +₹10,442.03**; **150 overlapping trades** match strikes and exit reasons. Five original-only and three replay-only trades remain, so full causal verification is incomplete. Quantsapp latest year: **50 trades, 86% WR, +₹12,836 after costs**. |
| 7 | **Last-30-minute OTM selling** | Research only | Published **96% gross WR**, but **+₹2,143 before costs → −₹2,604 after costs**. Original-rule rissin replay through 2026-07-21: **42 trades, 40 gross wins (95.24%)**, but only **1 net win**, **+₹1,248 gross → −₹3,119.04 net**. Rejected as a profitable after-cost strategy; full 52-trade period not replayed. |
| 8 | **Heston ATM option buying** | Research only | Four available sessions had entry prices within ₹0.40 of raw data, but 2026-07-14 PE blended points were **24.35 vs CSV 18.64**. Full 29/29 claim remains unverified. |
| 9 | **TradeEasyWithMe** | Research only | **47/48 profitable months = 97.92% monthly aggregate**, not trade-level WR. No public causal rules/raw trades; issue #1 remains open. |
| 10 | **YouTube 100% claims** | Do not rely on as proof | Official pages/comments available, but no raw rules/data; comments include losses. Unverified/contradicted. |
| 11 | **Deep OTM/HLLP option buying** | Not selectable yet | No verified 95–100% candidate found. Remains unverified. |

## Key independent evidence

- **options-lab full cache (170 sessions):** 0.75% quoted fixed lot 65: **166/170 wins, +₹67,042** by the repo CLI; independent TradeMarkk spot-settlement replay: **+₹67,910.35**. 1.00% roll: **170/170, +₹46,004**; quoted: **169/170, +₹44,065**; dated lots: **167/170, +₹33,905**.
- **options-lab independent rissin replay:** 79 of 80 covered sessions; 2024-12-26 was skipped for a thin chain. 0.75% quoted: **76/79, +₹36,107.50**. 1.00% quoted: **79/79, +₹25,541.41**; roll: **79/79, +₹26,457.52**.
- Cross-source entry credits matched within **₹0.15** on five checked sessions. Common-date net P&L mean absolute difference was **₹4.51** for 0.75% and **₹1.86** for 1.00%.
- **Wide condor raw quote check:** 75/77 trades fully quoted; only 16/75 entry credits and 64/75 exit costs exactly matched, so that check was not a full causal replay.
- **Wide condor restored raw replay:** original rules over restored Kaggle NIFTY CSVs for 2021-10-01–2024-09-30 produced **153 trades, 140 net wins (91.50%), +₹10,442.03 net**. Of 150 overlapping trades, strikes and exit reasons matched **150/150**; entry prices matched **135/150**, exit prices **149/150**, and net P&L **136/150**. Five original-only and three replay-only trades prevent a full verification claim.
- **₹1 original-rule replay:** through 2026-07-21, the open-entry variant produced **41 trades, 39 gross/net wins (95.12%), +₹4,647.50 gross and +₹321.32 net**; the previous-close sensitivity produced **+₹4,628.00 gross and +₹301.88 net**. The reference page's last 10 expiry days are unavailable. A separate calendar-2025 run is a different sample and is not used to compare against the page.
- **Last-30-minute original-rule replay:** through 2026-07-21, **42 trades** had **40 gross wins (95.24%)** and **+₹1,248 gross**, but only **1 net win** and **−₹3,119.04 net**. This independently supports rejection after costs; it is not a full 52-trade replay.
- **Max-pain corrected replay:** filtering OI to the entry month's contract fixed the earlier mixed-expiry probe. The 21 selected trades had **19 evaluable**, all **19 wins**, **+₹15,565.88 fixed-65 net**, and **16/19** causal max-pain/strike matches. Full 60-trade verification remains incomplete. TradeMarkk supplied no usable entry-strike quotes and no complete OI chain for this reconstruction.
- **Heston cross-check:** raw simulation matched most exit reasons, but 2026-07-14 PE blended points were **24.35 vs CSV 18.64** and 2026-07-07 CE was **23.62 vs 23.80**. Remaining sessions lack raw data.

## Quantsapp reference links

- [Max-pain monthly](https://www.quantsapp.com/backtesting/strategies/max-pain-buffered-call-writing-monthly)
- [Expiry-day ₹1 selling](https://www.quantsapp.com/backtesting/strategies/expiry-day-sell-rs1-far-otm-sl-2x)
- [Last-30-minute OTM selling](https://www.quantsapp.com/backtesting/strategies/expiry-day-last-30min-otm-sell-1pct-band)
- [Wide weekly condor](https://www.quantsapp.com/backtesting/strategies/nifty-weekly-iron-condor-1p5sd-3dte-3x-stop)

## Resume point

Read this file together with `backtest/deep_otm/closest_to_100/reference_verification_summary.json` and the follow-up evidence in `backtest/deep_otm/closest_to_100/reference_replay_expansion/`. The ranking is **research-only**, not live-trading approval. Bot remains **NOT_READY_NOT_APPROVED** and the multi-instrument gate remains **NOT_MET**. Next work requires authorized complete raw chains for partial candidates and 2–4 genuinely different instruments with actual margin, costs and out-of-sample validation.
