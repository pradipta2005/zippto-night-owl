# Bonus Analyses Summary — Zippto Night Owl

This document summarises the three bonus analyses implemented to extend the core M1–M4 Zippto Night Owl project without altering any existing methodology, datasets, or verified mandatory outputs.

---

## Bonus 1 — Cross-Day Behaviour of Night Users

- **Business question:** Do customers who order during Night Owl hours (`00:00–03:59 IST`) also generate daytime demand, or are they primarily night-only customers?
- **Methodology:** Mutually exclusive customer-level cohorts built from post-launch (`28 Sep – 22 Nov 2026`) cleaned delivered orders only (refunds excluded). Cross-checked against pre-launch (`< 28 Sep 2026`) order history.
- **Principal findings:**
  - Out of **`37,580`** unique active post-launch customers: **`7,740` (`20.60%`)** Cross-period, **`28,612` (`76.14%`)** Day-only, and **`1,228` (`3.27%`)** Night-only.
  - Of **`8,968`** night buyers, **`7,740` (`86.31%`)** also placed daytime orders; **`86.70%`** had already ordered before Night Owl launched (`90.85%` of Cross-period vs `60.50%` of Night-only).
  - Average cumulative CM per customer: Cross-period **`+₹317.14`** | Day-only **`+₹385.71`** | Night-only **`−₹74.85`**.
- **Limitation:** Strictly descriptive and observational—cannot prove incremental demand because of selection bias.
- **Outputs:** [`bonus_cross_day_analysis.md`](bonus_cross_day_analysis.md), [`bonus_cross_day_cohorts.csv`](bonus_cross_day_cohorts.csv), [`bonus_cross_day_city.csv`](bonus_cross_day_city.csv) | **Script:** `src/06_bonus_cross_day.py`

---

## Bonus 2 — Four-Week Night Demand Forecast

- **Business question:** How many night orders should Zippto expect over the next four weeks (`23 Nov – 20 Dec 2026`)?
- **Methodology:** Chronological time-based split (Train: first `42` days; Test: last `14` days; no random shuffling). Compared Historical Mean, 7-Day Rolling Mean, Day-of-Week Average, and OLS Trend + Day-of-Week using MAE, WAPE, and RMSE.
- **Principal findings:**
  - Best-validated model: **`7-Day Rolling Mean`** (`MAE = 17.54 orders/day`, **`WAPE = 3.46%`**, `RMSE = 24.71`), outperforming Historical Mean (`WAPE = 4.94%`), OLS Trend + DOW (`4.65%`), and DOW Average (`4.61%`).
  - **4-week historical-origin base forecast:** **`14,151` night orders** (`3,538`/week; `~505.4`/day).
  - **Indicative recent-volatility ranges (not calibrated PIs):** Narrow `13,941 – 14,361` | Wide `13,830 – 14,472` orders *(holdout coverage was below nominal expectations: `42.9%` narrow / `71.4%` wide)*.
- **Limitation:** Only `56` historical days are observed. Assumes broadly similar fee/store policies; does not project revenue or profit.
- **Outputs:** [`bonus_night_forecast.md`](bonus_night_forecast.md), [`bonus_night_forecast_daily.csv`](bonus_night_forecast_daily.csv), [`bonus_night_forecast_weekly.csv`](bonus_night_forecast_weekly.csv), [`bonus_night_forecast_validation.csv`](bonus_night_forecast_validation.csv) | **Script:** `src/07_bonus_night_forecast.py`

---

## Bonus 3 — Ask-the-Data Chat (Dashboard Integration)

- **Business question:** Can leadership ask plain-English business questions and receive verified, source-cited answers interactively?
- **Methodology:** Controlled, allowlisted rule-based intent engine integrated into the **`Ask the data`** tab of `dashboard/app.py`. Zero paid API dependency, zero arbitrary SQL execution, and zero raw customer/order ID exposure.
- **Capabilities:** Answers questions covering unit economics, worst night city, AOV, refunds, on-time SLA, free-delivery experiment conversion/frequency/novelty/CM impact, repeat buyers, cross-day customer cohorts, and the 4-week night demand forecast. Every response tags its evidence type (`Observed`, `Inferential (M4)`, or `Forecast (Bonus 2)`), cites the source table, and honestly declines unsupported questions.
