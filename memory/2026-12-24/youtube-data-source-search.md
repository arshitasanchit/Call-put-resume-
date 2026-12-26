# YouTube data-source search for #8/#9 (2026-12-24)

## Request

Bhai ne YouTube par dhoondhne ko kaha ki NIFTY/BANKNIFTY options historical data kaha se nikal sakta hai. Main ne public web/YouTube results kholle aur free vs account/paid-plan conditions verify kiye. Koi signup, payment, API key, full data download ya live action nahi kiya.

## Best findings

| Route | Kya milta hai | Free? | #9 ke liye use |
|---|---|---|---|
| [Data For Traders — Upstox Expired F&O OHLC](https://www.youtube.com/watch?v=Jo6I58EOkxk) | Expired options/futures contracts aur historical candles | **Nahi assume karo:** official Upstox docs ke mutabik expired-instruments APIs **Upstox Plus plan** ke liye exclusive hain | Authorized Upstox Plus account ho to potential route; abhi paid/account gate |
| [Dhan — expired option data, 5 years](https://www.youtube.com/watch?v=YggnDnrO-no), [Dhan official expired-option video](https://www.youtube.com/watch?v=YFS1PLp0V6g), [Dhan rolling options data](https://www.youtube.com/watch?v=JbI5egSGiF8) | Dhan API par 5 years expired options; OHLC, volume, OI, IV; minute-level data ka claim | **Free nahi mana:** Dhan account/API access chahiye; video comments me additional data charges ka mention hai. Official pricing/coverage verify karni hogi | Sabse promising authorized route agar user Dhan account aur applicable plan approve kare |
| [NSE bhavcopy free download tutorial](https://www.youtube.com/watch?v=txGC81Hg59w), [NSE old option-chain video](https://www.youtube.com/watch?v=oXXrRO-t52E) | NSE/F&O EOD bhavcopy, daily OHLC, OI/lot verification | **Haan, EOD level par free/public route** | Official daily cross-check/lot verification ke liye useful; exact 1-minute full-chain backtest ke liye sufficient nahi |
| [Historical Free Option Charts — 15-minute NIFTY sample](https://www.youtube.com/watch?v=2uiQIr12mYg) | Google Drive me 15-minute NIFTY/BANKNIFTY option charts/samples | **Limited free sample** | Sirf diagnostic; exact 1-minute #9 validation ke liye nahi |
| [StocksRin historical data](https://www.youtube.com/watch?v=cZwJ4IOGWJ8), [StocksRin TradingView charts](https://www.youtube.com/watch?v=ZIu7ilkYRBI), [FNOAnalysis historical OI](https://www.youtube.com/watch?v=BuzjSGHYaGU) | Historical option charts/OI tools | Free status verify nahi hua; account/subscription/demat signals mile | Do not rely as free source without checking terms and actual export coverage |
| [MaticAlgos Upstox API videos](https://www.youtube.com/watch?v=_ek4OuVm5HI), [MaticAlgos part 1](https://www.youtube.com/watch?v=7lgfJuOMOaw), [part 2](https://www.youtube.com/watch?v=jMLme9I0sfA) | Search snippets claim free expired options data | Direct pages private/unverified; Upstox Plus condition bhi relevant | Not a verified free route |
| [webfun free option-chain API](https://www.youtube.com/watch?v=mME0DDp8MYg) | NIFTY/BANKNIFTY option-chain API tutorial | Description me affiliated broker account/DM condition hai; real-time focus, historical coverage prove nahi | Not suitable for the missing historical #9 sessions |

## Official documentation checks

- [Upstox expired-instruments announcement](https://upstox.com/developer/api-documentation/announcements/expired-instruments-api/) kehtaa hai ki expired-instruments APIs Upstox Plus plan me rollout hue hain.
- [Upstox expired option contracts API](https://upstox.com/developer/api-documentation/get-expired-option-contracts/) explicitly kehtaa hai: **available exclusively with an Upstox Plus plan subscription**.
- [Dhan expired options data documentation](https://dhanhq.co/docs/v2/expired-options-data/) minute-level OHLC, IV aur OI ka endpoint describe karta hai. Account/API access aur applicable data charges/pricing verify karna zaroori hai; video ke comments me bhi additional charges ka sawaal mila.

## Decision for current work

- #9 ke missing exact 1-minute sessions ke liye abhi bhi best free lead public Kaggle raw-tick datasets hain (pichla `free_source_search.json`), lekin unki provenance/fill proof verify nahi hui.
- Dhan/Upstox official expired-data APIs potential authorized routes hain, lekin **free nahi** maanenge. Koi payment, signup ya plan upgrade user ke explicit approval ke bina nahi hoga.
- NSE bhavcopy official EOD cross-check/lot verification ke liye use kar sakte hain; isse 1-minute intraday chain ka gap close NAHI hota.
- #8 p123 ke liye ye NSE/Upstox/Dhan routes actual US-stock ThetaData inputs ka replacement NAHI hain; authorized ThetaData/P123 coverage ab bhi required hai.
- #9 100% WR claim abhi bhi unverified/rejected as proof; bot `NOT_READY_NOT_APPROVED`; multi-instrument gate `NOT_MET`.

Substantive delivery commit: `53a7d0a2a45c61a9e35fb11b1f3fe317b4904a5f`; draft PR #1 branch `vibe/rulebook-72a178`.

## Resume point

Next: user ke approval par Dhan pricing + exact eight-date coverage check, ya public raw-tick bounded restore. Official NSE lot verification, causal signal/exit/fill/cost rules aur all-session constituents ab bhi pending hain.
