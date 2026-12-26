# Bonus 2 — Four-Week Night Demand Forecast

**Historical training window:** 28 September – 22 November 2026 (`56` complete daily observations; `29,343` night orders)  
**Forecast window:** 23 November – 20 December 2026 (`28` calendar days; `4` weeks)  
**Selected model:** **`7-Day Rolling Mean`** (lowest held-out WAPE on chronological 14-day test set)

---

## Historical Pattern Summary

- Daily night orders: mean **`524.0`/day** (min `447`, max `635`; `0` missing dates)
- Weekday average (Mon–Fri): **`524.2`/day**
- Weekend average (Sat–Sun): **`523.4`/day** (`-0.1%` vs weekday)

## Time-Based Validation (Train: 42 days | Test: 14 days)

| Model | MAE (orders/day) | WAPE (%) | RMSE (orders/day) |
|---|---:|---:|---:|
| 7-Day Rolling Mean | 17.54 | 3.46% | 24.71 |
| Day-of-Week Average | 23.40 | 4.61% | 29.34 |
| OLS Trend + Day-of-Week | 23.60 | 4.65% | 26.70 |
| Historical Mean (baseline) | 25.05 | 4.94% | 30.79 |

## 4-Week Historical-Origin Forecast Summary (23 Nov – 20 Dec 2026)

*Generated from the **22 November 2026** dataset cutoff (historical-origin forecast, not from today's date).*

- **Base 4-week total:** **`14,151` night orders** (`505.4`/day average; weekly rounded sum `14,152`)
- **Indicative narrow recent-volatility range** *(±1.2816 × recent 7-day sample std `30.98`, scaled by √28)*: `13,941 – 14,361` orders
- **Indicative wide recent-volatility range** *(±1.9600 × recent 7-day sample std `30.98`, scaled by √28)*: `13,830 – 14,472` orders

| Forecast Week | Dates | Base Orders | Indicative Narrow Range | Indicative Wide Range |
|---|---|---:|---:|---:|
| FW1 | 2026-11-23 to 2026-11-29 | **3,538** | 3,433 – 3,643 | 3,377 – 3,698 |
| FW2 | 2026-11-30 to 2026-12-06 | **3,538** | 3,433 – 3,643 | 3,377 – 3,698 |
| FW3 | 2026-12-07 to 2026-12-13 | **3,538** | 3,433 – 3,643 | 3,377 – 3,698 |
| FW4 | 2026-12-14 to 2026-12-20 | **3,538** | 3,433 – 3,643 | 3,377 – 3,698 |

## Limitations & Important Notes

1. **Ranges are NOT calibrated 80% / 95% prediction intervals:** On the 14-day chronological holdout (`09 Nov – 22 Nov 2026`), the narrow range covered **`42.9%`** (6/14 days) and the wide range covered **`71.4%`** (10/14 days)—both **below nominal expectations**. The ranges use recent 7-day sample demand volatility (`std = 30.98` orders/day) and should be read as indicative bounds, not calibrated prediction intervals.
2. **Short history (56 days):** Only eight weeks of post-launch data are available. Monthly seasonality, holidays, and major weather or festival spikes cannot be learned reliably.
3. **Policy assumption:** The forecast assumes the operating environment (store footprint, pricing, and delivery fees) stays broadly similar. Ending blanket free delivery may lower order frequency below the historical trend.
4. **No revenue or profit projection:** Future revenue or profitability is not projected because basket size, discounts, and fee policies are separate decisions.
5. **All forecasts and ranges are clipped ≥ 0** (no negative orders).

**Outputs:** `reports/bonus_night_forecast_validation.csv`, `reports/bonus_night_forecast_daily.csv`, `reports/bonus_night_forecast_weekly.csv`
