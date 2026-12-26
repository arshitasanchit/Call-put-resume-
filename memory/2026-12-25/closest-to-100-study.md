# Closest-to-100 claim study — 2026-12-25

- User requested TradeEasyWithMe ko study list mein #1 rakhna aur closest-to-100 ka README banana.
- Naya file: `backtest/deep_otm/closest_to_100/README.md`.
- Existing `STRATEGY_REGISTER.md` IDs #1–#11 preserve kiye gaye; naya entry #12 ke roop mein add kiya gaya taaki historical references na tootein.
- TradeEasyWithMe source repo/issue inspect kiya: repo mein sirf README + XLSX hai; open issue #1 “strategy not found” / “What is the strategy used to buy or sell”.
- XLSX sheet “4yrs” ke 48 monthly aggregates recompute kiye: 47 positive, 1 negative (Oct 2017 −₹2,055.75). `(47/48) × 100 = 97.9167% ≈ 97.92%` monthly aggregate, trade-level WR nahi.
- Claim status: **FAIL_VERIFICATION**. No public causal rules, raw trades, costs, margin, OOS or multi-instrument evidence. Raw XLSX/market data commit nahi kiye.
- Central register update: `STRATEGY_REGISTER.md` #12. Memory index update: `memory/README.md`.
- Data feasibility follow-up: targeted sparse EOD restore has **144 BankNifty monthly files, 2015-01 through 2026-12, 3,561,332 rows, 2,946 dates**. Six official NSE sample dates (2015, 2017, 2020, 2022, 2025, 2026) matched exactly with zero mismatches. Full 1-minute BankNifty options coverage is **2020–2024 packaged**, with later rolling ATM±10 only; pre-2020 full-chain intraday data was not found.
- Derived report: `backtest/deep_otm/closest_to_100/data_coverage.json`; raw data remains outside the repo. Exact TradeEasyWithMe rules are still required before any genuine backtest.
- Bot remains `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`.
