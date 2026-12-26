# Closest-to-100 claim study list

**Status:** research-only claim audit. Ye koi trading approval, guaranteed return ya verified 100% win-rate claim nahi hai. Bot `NOT_READY_NOT_APPROVED` aur multi-instrument gate `NOT_MET` rahega.

## Study list

Ye study queue inspected headline results ke basis par hai, approved strategies ki leaderboard nahi. #1 user ke request par TradeEasyWithMe ko diya gaya hai; uska claim **FAIL_VERIFICATION** hai.

| Rank | Strategy / claim | Inspected result | Verification status |
|---:|---|---|---|
| 1 | [TradeEasyWithMe BankNifty “100% Successful Strategy”](https://github.com/TradeEasyWithMe/Best-Banknifty-Option-Strategy-100-Successful-Strategy-With-backtested-results) | 47/48 profitable months = **97.92% monthly aggregate**; Oct 2017 **−₹2,055.75** | **FAIL_VERIFICATION** — public rules/trade log nahi; [open issue #1](https://github.com/TradeEasyWithMe/Best-Banknifty-Option-Strategy-100-Successful-Strategy-With-backtested-results/issues/1) mein “strategy not found”; ye trade-level WR nahi hai |
| 2 | Bhairava `#9` | **100% WR / 0% DD claimed** | **UNVERIFIED / REJECTED AS PROOF** — causal signal, fills, costs aur execution evidence incomplete |
| 3 | options-lab expiry-put | **92.54% rupee WR** (335 trades), +₹83,709.49 | Research-only; last-30 holdout 86.67%, regime-dependent |
| 4 | NIFTY expiry-day short-put baseline | **91.57% WR** (249 trades), +₹47,286.25 | Historical zero-transaction-cost baseline; live proof nahi |
| 5 | weekly-atr-band-strangle | **82.39% WR** (159 trades), +₹42,358.38 | Bounded independent rerun; full-period validation pending |
| 6 | expiry-morning-range-condor | **81.25% WR** (96 trades), +₹28,431.88 | Coverage/OI assumptions retained; research-only |

100% claimed entries ko numeric proof ke roop mein count NAHI kiya gaya. Unhe audit ke liye list mein rakha gaya hai.

## #1 ka 97.92% calculation

TradeEasyWithMe ke Excel sheet **“4yrs”** ke monthly aggregates se:

- 2017: 11 positive months / 12; Oct 2017 negative.
- 2018: 12/12 positive.
- 2019: 12/12 positive.
- 2020: 12/12 positive.

```text
Total = 47 positive months / 48 total months
(47 / 48) × 100 = 97.9167% ≈ 97.92%
```

Ye **monthly profitable-month percentage** hai, actual trade-level win rate ya independent backtest result nahi.

## #1 evidence aur limitation

- [Source repository](https://github.com/TradeEasyWithMe/Best-Banknifty-Option-Strategy-100-Successful-Strategy-With-backtested-results) mein sirf README aur Excel hai; strategy code, raw option data aur trade-level entry/exit log public nahi.
- [Open issue #1](https://github.com/TradeEasyWithMe/Best-Banknifty-Option-Strategy-100-Successful-Strategy-With-backtested-results/issues/1) ka title **“strategy not found”** aur body **“What is the strategy used to buy or sell”** hai.
- Excel mein **48 monthly observations: 47 positive, 1 negative**. Isliye “Every Month is a Profitable Month” apne hi sheet se contradict hota hai.
- Compounding projection hypothetical hai; usse genuine backtest proof nahi banta.
- Exact causal rules, raw trades, costs, margin, OOS validation aur minimum two instruments ka evidence missing hai. Isliye #1 study list mein hain, live-trading shortlist mein nahi.

## 10–15 year data feasibility (2026-12-25)

- **EOD BankNifty options:** targeted sparse restore se **144 monthly files, 2015-01 through 2026-12, 3,561,332 rows, 2,946 distinct dates** mile. Ye roughly 12 years ka EOD coverage hai.
- **Official NSE crosscheck:** 2015, 2017, 2020, 2022, 2025 aur 2026 ke six sample dates par restored rows official NSE bhavcopy se exact match hue—**zero mismatches**.
- **Full 1-minute options:** BankNifty full-chain packaged Kaggle source **2020–2024** available; 2023 committed monthly files bhi hain. Dhan rolling 2021–2026 sirf **ATM±10** hai. Pre-2020 full-chain 1-minute options public source nahi mila.
- Isliye EOD data monthly/expiry-level study ke liye use ho sakta hai, lekin **10–15 year ka genuine intraday backtest abhi possible nahi** hai. TradeEasyWithMe ke exact causal rules bhi missing hain; koi backtest claim NAHI karna.
- Compact derived report: `data_coverage.json`. Raw CSV/GZ/zip files `/tmp` mein hain aur repo mein commit NAHI kiye gaye.

## Evidence links

- `#1 TradeEasyWithMe`: external repository/issue links upar; raw XLSX commit nahi kiya gaya.
- `#2 Bhairava`: `STRATEGY_REGISTER.md` #9 aur `backtest/deep_otm/verification_8_9/`.
- `#3 options-lab`: `backtest/options_lab/RESULTS.md`.
- `#4 expiry-put baseline`: `backtest/RESULTS.md`.
- `#5 weekly strangle`: `backtest/weekly_strangle/RESULTS.md`.
- `#6 condor`: `backtest/expiry_condor/RESULTS.md`.

## 2026-12-26 reference-verification update

- Naya durable resume table: `memory/2026-12-26/reference-verification-ranking.md`.
- Compact derived summary: `reference_verification_summary.json`.
- Independent rissin replay ne options-lab expiry-put variants ke liye naya evidence diya: 0.75% OTM **76/79 wins (96.2% WR)** aur 1.00% OTM **79/79 wins (100% WR)**. Ye results previous historical results ko overwrite NAHI karte; unhe naye variants ke roop mein preserve kiya gaya hai.
- Risk-adjusted ranking aur partial/unverified candidates ka complete table usi memory log mein hai. Raw market data repo mein commit NAHI kiya gaya. Bot `NOT_READY_NOT_APPROVED` aur multi-instrument gate `NOT_MET` rahega.
