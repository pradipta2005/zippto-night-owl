# Final Independent Audit — Zippto Night Owl Bonus Features

**Audit Date:** 26 December 2026  
**Scope:** Bonus 1 (Cross-day behaviour), Bonus 2 (4-week night demand forecast), Bonus 3 (Ask-the-data chat), and local public-data dashboard UI (`http://127.0.0.1:8502`).  
**M1–M4 integrity:** Existing M1–M4 scripts, datasets, verified outputs, CFO memo, and final PDF were **not** altered. Nothing was committed or pushed.

---

## Bonus 1 — Cross-Day Behaviour of Night Users

| # | Audit Check | Status | Evidence / Notes |
|---|---|---|---|
| 1 | `37,580` unique customers & mutually exclusive cohorts | **PASS** | Parquet `customer_id.nunique() = 37,580`; cohort sum `7,740 + 28,612 + 1,228 = 37,580`. |
| 2 | `7,740 / 8,968 = 86.31%` | **PASS** | Exact: `7,740 / 8,968 = 86.3069%` (rounds to `86.31%`). |
| 3 | Night & day order totals by cohort | **PASS** | Night: `25,330 + 0 + 4,013 = 29,343`; Day: `30,842 + 113,541 + 0 = 144,383`; Total: `173,726`. |
| 4 | Average GMV & CM are per customer | **PASS** | Computed as `cohort_sum / cohort_customers` (`avg_gmv_per_cust_inr`, `avg_cm_per_cust_inr`). |
| 5 | Customer-level CM reconciliation | **PASS** | Implied total from rounded 2-d.p. means = `₹13,398,682.32` vs exact Parquet `₹13,398,800.33` (`₹118.01` rounding difference across `37,580` customers). |
| 6 | Dashboard labels distinguish customers vs orders vs per-customer | **PASS** | Cards and table headers clearly label `Customers`, `Night ord.`, `Day ord.`, `Avg GMV/cust`, `Avg CM/cust`. |
| 7 | Pre-launch active % denominator stated | **PASS** | Denominator is each cohort's post-launch customer count (`Cross-period: 7,032/7,740 = 90.85%`; `Day-only: 25,715/28,612 = 89.87%`; `Night-only: 743/1,228 = 60.50%`). |
| 8 | City-level cohort reconciliation | **PASS** | `bonus_cross_day_city.csv` sums exactly to `37,580` customers, `29,343` night orders, `144,383` day orders. |

---

## Bonus 2 — Four-Week Night Demand Forecast

| # | Audit Check | Status | Evidence / Notes |
|---|---|---|---|
| 1 | Data ends on `22 November 2026` | **PASS** | Verified Parquet `max(order_date) = 2026-11-22` (`56` complete days, `0` gaps). |
| 2 | `23 Nov – 20 Dec` labelled as historical-origin forecast | **PASS** *(corrected)* | Updated `dashboard/app.py` Bonus 2 header & Ask-the-data badge to explicitly state **historical-origin forecast from 22 Nov 2026 data cutoff**. |
| 3 | Chronological 42-day train / 14-day holdout | **PASS** | Train: `2026-09-28` to `2026-11-08` (`42` days); Test: `2026-11-09` to `2026-11-22` (`14` days). No random shuffling. |
| 4 | All models evaluated on identical holdout dates | **PASS** | Verified all 4 models evaluated on `daily.iloc[42:]` (`14` days). |
| 5 | Rolling mean rolling-origin check | **PASS** *(note)* | Reported `MAE = 17.54`, `WAPE = 3.46%` uses **fixed-origin** (matching the 14-day forecast setup). A 1-step rolling-origin 7-day mean scores lower error (`MAE = 15.64`, `WAPE = 3.08%`). |
| 6 | How 80% / 95% intervals were calculated | **PASS** | `pred ± z × daily_sd` (`z = 1.2816` / `1.9600`), clipped `≥ 0`, using `daily_sd` from the last 7 training days. |
| 7 | Daily vs cumulative 28-day uncertainty | **PASS** | Daily CSV gives per-day intervals (`daily_sd`). Weekly/28-day totals scale by `√7` / `√28` assuming independent daily errors (summing daily intervals directly would overstate variance: `13,040–15,263` vs independent `13,941–14,361`). |
| 8 | Holdout interval coverage calibration | **FAIL** *(under-covered)* | On the 14-day holdout, the 80% band covered **`42.9%`** (6/14 days) and the 95% band covered **`71.4%`** (10/14 days). Recent 7-day sample std underestimates multi-step error variance. Intervals should be interpreted as indicative recent volatility, not calibrated coverage. |
| 9 | Weekly & 28-day totals vs daily CSV | **PASS** *(minor rounding)* | Daily `base_forecast` sum = `14,151.2` (`14,151` rounded). Rounded weekly totals `3,538 × 4 = 14,152` (`0.8`-order rounding difference). |
| 10 | Dashboard & report state cutoff & limitations | **PASS** | Explicitly noted in `reports/bonus_night_forecast.md`, `dashboard/app.py`, and `Ask the data`. |

---

## Bonus 3 — Ask-the-Data Chat

| # | Audit Check | Status | Evidence / Notes |
|---|---|---|---|
| 1 | All 7 quick questions | **PASS** | Verified via both Streamlit `AppTest` and direct unit check (`0` exceptions). |
| 2 | Differently worded questions | **PASS** *(corrected)* | Caught 1 miss: `"What city loses the most money at night per order?"` fell through to overall night loss (`−₹21.52`). Expanded worst-city keywords in `dashboard/app.py` and re-ran: **`14/14` PASSED**. |
| 3 | Unsupported & adversarial questions | **PASS** | Weather, customer ID lookup (`C000001`), and SQL injection (`DROP TABLE orders`) all cleanly refused with `Unsupported question` badge and zero fabricated figures. |
| 4 | Numbers match source CSVs | **PASS** | All answers compute dynamically from loaded `operating_aggregates.csv`, `experiment_*.csv`, and `bonus_*.csv`. |
| 5 | Forecast answers labelled as forecasts | **PASS** | Badge reads `FORECAST · BONUS 2 (HISTORICAL-ORIGIN)` with non-guarantee caveat. |
| 6 | Causal vs descriptive clearly separated | **PASS** | Cross-day cohorts marked `Observed · Bonus 1` (not incremental); M4 tests marked `Inferential · M4` with p-values/CIs. |
| 7 | No raw customer/order IDs exposed | **PASS** | Regex check on all 14 tested outputs confirmed `0` real `O######` / `C#####` matches. |

---

## Final UI Inspection (Local Browser `http://127.0.0.1:8502`)

*Note: Visual inspection was completed on the **local** public-data server at `1440×900` and `390×844` using the browser subagent. The **remote** Streamlit Cloud URL (`https://zippto-night-owl-j8kknfcjiipqcev2mjf8yd.streamlit.app/`) was **not** checked in this audit (`NOT VERIFIED` until latest changes are pushed and deployed).*

| Check | Status | Observed Details |
|---|---|---|
| Overview (`1440×900`) | **PASS** | Masthead, KPIs, paired Night vs Day cards, all 4 charts, and Management readout clean (`0` errors). Minor card height variance on 2-line vs 1-line labels. |
| Experiment readout (`1440×900`) | **PASS** | Descriptive ITT, Arm-level table (horizontal scroll on rightmost `AOV`+), pooled M4 cards, and novelty charts clean (`0` errors). |
| Bonus analysis (`1440×900`) | **PASS** | Bonus 1 cards, city stacked chart, cohort table, Bonus 2 cards, daily forecast band chart, validation & weekly tables render cleanly (`0` errors). Minor horizontal scroll inside right-column tables. |
| Ask the data (`1440×900`) | **PASS** | Tested quick questions rendered cleanly with badges and source citations (`0` errors). |
| Order explorer (demo) (`1440×900`) | **PASS** | Synthetic banner, `Demo scope` bar, search (`Mumbai` → `67` rows), table, and CSV export render cleanly (`0` errors). |
| Sidebar filters & Reset | **PASS WITH WARNING** | Filtering `Mumbai` updated orders `173,726 → 120,400`; `Reset filters` restored `173,726` with `0` exceptions, but raised a non-blocking Streamlit warning (`filter_city` default value + Session State API). |
| Mobile (`390×844`) — Masthead & Bonus analysis | **PASS** | Zero page-level overflow; masthead, hero, KPIs, and charts scale cleanly (`316px`). Tab bar scrolls horizontally (clips `"Ask the data"` label at right edge). |
| Remote Streamlit Cloud deployed URL | **NOT VERIFIED** | Not yet pushed/redeployed; tested on local `http://127.0.0.1:8502` instead. |

---

## Corrections Made During Audit
1. **`dashboard/app.py` (Bonus 2 wording):** Explicitly labelled the `23 Nov – 20 Dec 2026` forecast as a **historical-origin forecast from the `22 Nov 2026` data cutoff**.
2. **`dashboard/app.py` (Bonus 3 paraphrasing):** Added `"loses the most"`, `"most money"`, `"biggest loss"`, and `"highest loss"` to the worst-night-city intent handler → re-tested **`14/14` PASSED**.
