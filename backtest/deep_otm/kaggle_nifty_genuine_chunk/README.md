# Candidate #6 — bounded genuine NIFTY chunk

Unchanged `expiry-lottery-option-buy` source ke saath bounded genuine-data rerun. Ye poora full-period backtest, multi-instrument validation, ya live-trading proof nahi hai.

## Scope

- Source commit: `f604428801c86eeb5807e729c1ed82e035f24f4a`.
- Sessions: 12 NIFTY expiry sessions from `2021-10-14` through `2021-12-30`.
- Data: Kaggle `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024` individual option/futures/spot CSVs, plus official NSE F&O bhavcopy for verification.
- Raw CSVs, zip files, parquet, and multi-GB archives are **not committed**. `data/` contains URLs, byte counts, and SHA256 manifests for targeted restore.
- Adapter sirf data loading badalta hai; entry, exit, target, costs, aur position rules unchanged source se aate hain.

## Variants

| Variant | Lot assumption | F1 timestamps | Trades | Wins / losses | Net P&L |
|---|---|---|---:|---:|---:|
| `fixed_shift0` | Source fixed 65 × 2 = 130 | Kaggle raw | 7 | 0 / 7 | −₹3,842.80 |
| `fixed_shift1` | Source fixed 65 × 2 = 130 | F1 +1 minute | 6 | 0 / 6 | −₹3,833.24 |
| `official_shift0` | Official NSE lot 50 × 2 = 100 | Kaggle raw | 7 | 0 / 7 | −₹3,032.23 |
| `official_shift1` | Official NSE lot 50 × 2 = 100 | F1 +1 minute | 6 | 0 / 6 | −₹3,014.00 |

## Original-log comparison

- Original #6 log ke is window mein 6 trades hain, saare losses, net **−₹3,833.24**.
- `fixed_shift1` un saare 6 trades ko **exact** reproduce karta hai: date, symbol, entry/exit time, side, entry/exit price, exit reason, qty, aur net P&L.
- `fixed_shift0` mein ek additional `2021-12-02` trade hai (`NIFTY02DEC2117400CE`, net −₹113.62). F1 +1 variant mein us din ka first breakout `14:31` hai, jo `ENTRY_END=14:30` ke bahar hai, isliye wo trade exclude hota hai.
- `official_shift1` bhi 6 original trades ke entry/exit time, side, prices, aur exit reason exactly match karta hai; qty/net official lot 50 ke karan alag hain.

## Official verification

- 13 traded-contract checks: Kaggle daily HIGH/LOW official NSE OPTIDX rows se match hue.
- 36 official FUTIDX rows check hue; 12 sessions mein Kaggle `NIFTY-I` ka daily HIGH/LOW official near-month futures contract se match hua.
- Expiry-day option rows se underlying settlement nikaal kar lot derive kiya; per-session median derived lot approx **49.96–51.20**, NSE rounding ke saath **50** consistent hai.
- NSE `CLOSE` option settlement/last-trade semantics alag ho sakte hain; verification sirf HIGH/LOW aur lot derivation par based hai, closing-price match par nahi.

## Breakout ledger

Raw F1 first breakout within entry window na milne wale sessions: `2021-11-18`, `2021-12-09`, `2021-12-16` (14:45, window ke bahar), `2021-12-23`, `2021-12-30`.

F1 +1 variant mein `2021-12-02` bhi exclude hota hai kyunki first breakout `14:31` hai.

Poora machine-readable ledger: `results/original_comparison.json`.

## Limitations

- Sirf 12 sessions; full-period #6 validation nahi.
- Timestamp convention materially affect karta hai: raw aur F1 +1 variants ke trade count/net alag hain.
- Official lot 50 is chunk ke liye verified hai; source helper ka generic `site=75` is window par use nahi kiya.
- Ye single-underlying bounded research hai. Multi-instrument gate **NOT MET** aur bot **NOT_READY_NOT_APPROVED** rahta hai.

## Reproduce

Raw data restore karne ke liye `data/kaggle_input_manifest.json` aur `data/official_input_manifest.json` use karo; har file ka URL, bytes, aur SHA256 record hai.

```bash
python3 -m venv /tmp/otm6-venv
/tmp/otm6-venv/bin/pip install pandas numpy

OTM6_DATA=/path/to/kaggle_csv \
OTM6_SOURCE="$PWD/source/strategies" \
OTM6_OUTPUT=/tmp/otm6-results \
/tmp/otm6-venv/bin/python run_kaggle_nifty.py

OTM6_DATA=/path/to/kaggle_csv \
OTM6_OFFICIAL=/path/to/nse_csv \
OTM6_RESULTS=/tmp/otm6-results \
python3 verify_official.py

OTM6_DATA=/path/to/kaggle_csv \
OTM6_RESULTS=/tmp/otm6-results \
OTM6_REPO=/path/to/resume-repo \
python3 compare_original.py
```

Stored compact evidence ko bina raw data ke verify karne ke liye:

```bash
python3 verify_results.py
```

Expected final line:

```text
VERIFIED: variant metrics, original comparisons, official checks, and source hashes match
```
