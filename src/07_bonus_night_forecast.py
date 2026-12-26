"""Bonus 2 — Four-week daily night demand forecast (28 days).

Uses post-launch daily delivered night orders (28 Sep - 22 Nov 2026, 56 days)
to forecast 23 Nov - 20 Dec 2026 (28 calendar days).

Validation: strictly time-based train/test split (no random shuffling).
  - Train: first 42 days (28 Sep - 08 Nov 2026, Weeks 1-6)
  - Test:  last  14 days (09 Nov - 22 Nov 2026, Weeks 7-8)

Models compared on held-out 14-day test set using MAE, WAPE, RMSE:
  1. Historical Mean (baseline)
  2. 7-Day Rolling Mean (last observed week)
  3. Day-of-Week Seasonal Average
  4. OLS Linear Trend + Day-of-Week Indicators

Outputs:
  - reports/bonus_night_forecast_validation.csv
  - reports/bonus_night_forecast_daily.csv
  - reports/bonus_night_forecast_weekly.csv
  - reports/bonus_night_forecast.md
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
POST_PARQUET = ROOT / "data" / "processed" / "orders_since_launch_economics.parquet"
REPORTS = ROOT / "reports"


def metrics(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[float, float, float]:
    err = y_true - y_pred
    mae = float(np.mean(np.abs(err)))
    wape = float(100.0 * np.sum(np.abs(err)) / np.sum(np.abs(y_true)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    return mae, wape, rmse


def fit_predict_ols_trend_dow(train_df: pd.DataFrame, target_df: pd.DataFrame) -> tuple[np.ndarray, float]:
    def design(frame: pd.DataFrame) -> np.ndarray:
        t = frame["day_idx"].to_numpy(dtype=float)
        dow = frame["dow"].to_numpy(dtype=int)
        cols = [np.ones(len(frame)), t]
        for d in range(1, 7):  # Monday (0) is reference
            cols.append((dow == d).astype(float))
        return np.column_stack(cols)

    X_tr = design(train_df)
    y_tr = train_df["night_orders"].to_numpy(dtype=float)
    beta, *_ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
    resid = y_tr - X_tr @ beta
    dof = max(len(y_tr) - X_tr.shape[1], 1)
    resid_std = float(np.sqrt(np.sum(resid ** 2) / dof))
    pred = np.clip(design(target_df) @ beta, 0.0, None)
    return pred, resid_std


def fit_predict_dow_mean(train_df: pd.DataFrame, target_df: pd.DataFrame) -> tuple[np.ndarray, float]:
    means = train_df.groupby("dow")["night_orders"].mean().to_dict()
    fallback = float(train_df["night_orders"].mean())
    tr_pred = train_df["dow"].map(lambda d: means.get(d, fallback)).to_numpy(dtype=float)
    y_tr = train_df["night_orders"].to_numpy(dtype=float)
    dof = max(len(y_tr) - 7, 1)
    resid_std = float(np.sqrt(np.sum((y_tr - tr_pred) ** 2) / dof))
    pred = np.clip(target_df["dow"].map(lambda d: means.get(d, fallback)).to_numpy(dtype=float), 0.0, None)
    return pred, resid_std


def main() -> None:
    df = pd.read_parquet(POST_PARQUET)
    df["created_at_ist"] = pd.to_datetime(df["created_at_ist"], errors="raise")
    df["order_date"] = df["created_at_ist"].dt.normalize()
    df["hour"] = pd.to_numeric(df["hour"], errors="raise").astype(int)
    night = df[df["hour"].between(0, 3)].copy()
    assert len(night) == 29343

    full_dates = pd.date_range("2026-09-28", "2026-11-22", freq="D")
    daily = (
        night.groupby("order_date", as_index=False)["order_id"]
        .count()
        .rename(columns={"order_id": "night_orders"})
    )
    daily = pd.DataFrame({"order_date": full_dates}).merge(daily, on="order_date", how="left")
    assert daily["night_orders"].notna().all(), "Missing calendar date detected in historical night series"
    daily["night_orders"] = daily["night_orders"].astype(int)
    daily["day_idx"] = np.arange(len(daily), dtype=int)
    daily["dow"] = daily["order_date"].dt.dayofweek
    daily["day_name"] = daily["order_date"].dt.day_name()
    daily["is_weekend"] = daily["dow"].isin([5, 6])

    # Time-based split: Train = first 42 days, Test = last 14 days
    train = daily.iloc[:42].copy()
    test = daily.iloc[42:].copy()
    y_test = test["night_orders"].to_numpy(dtype=float)

    # Model 1: Historical mean
    p_mean = np.full(len(test), float(train["night_orders"].mean()))
    sd_mean = float(train["night_orders"].std(ddof=1))

    # Model 2: 7-day rolling mean (last 7 days of training window)
    p_roll7 = np.full(len(test), float(train["night_orders"].tail(7).mean()))
    sd_roll7 = float(train["night_orders"].tail(7).std(ddof=1))

    # Model 3: Day-of-week average
    p_dow, sd_dow = fit_predict_dow_mean(train, test)

    # Model 4: OLS trend + day-of-week
    p_ols, sd_ols = fit_predict_ols_trend_dow(train, test)

    val_rows = []
    for name, pred in [
        ("Historical Mean (baseline)", p_mean),
        ("7-Day Rolling Mean", p_roll7),
        ("Day-of-Week Average", p_dow),
        ("OLS Trend + Day-of-Week", p_ols),
    ]:
        mae, wape, rmse = metrics(y_test, pred)
        val_rows.append(
            {
                "model": name,
                "train_days": len(train),
                "test_days": len(test),
                "mae_orders_per_day": round(mae, 2),
                "wape_pct": round(wape, 2),
                "rmse_orders_per_day": round(rmse, 2),
            }
        )
    val_df = pd.DataFrame(val_rows).sort_values(["wape_pct", "mae_orders_per_day"]).reset_index(drop=True)
    best_model = str(val_df.iloc[0]["model"])

    # Forecast next 28 calendar days (23 Nov - 20 Dec 2026) using best-validated model refit on all 56 days
    future_dates = pd.date_range("2026-11-23", periods=28, freq="D")
    future = pd.DataFrame(
        {
            "forecast_date": future_dates,
            "day_idx": np.arange(len(daily), len(daily) + 28, dtype=int),
            "dow": future_dates.dayofweek,
            "day_name": future_dates.day_name(),
            "forecast_week": [f"FW{i // 7 + 1}" for i in range(28)],
        }
    )

    if best_model == "OLS Trend + Day-of-Week":
        f_pred, f_sd = fit_predict_ols_trend_dow(daily, future)
    elif best_model == "Day-of-Week Average":
        f_pred, f_sd = fit_predict_dow_mean(daily, future)
    elif best_model == "7-Day Rolling Mean":
        f_pred = np.full(28, float(daily["night_orders"].tail(7).mean()))
        f_sd = float(daily["night_orders"].tail(7).std(ddof=1))
    else:
        f_pred = np.full(28, float(daily["night_orders"].mean()))
        f_sd = float(daily["night_orders"].std(ddof=1))

    # 80% (z=1.2816) and 95% (z=1.9600) prediction intervals, clipped non-negative
    future["model_used"] = best_model
    future["base_forecast"] = np.round(np.clip(f_pred, 0.0, None), 1)
    future["low_80"] = np.round(np.clip(f_pred - 1.2816 * f_sd, 0.0, None), 1)
    future["high_80"] = np.round(np.clip(f_pred + 1.2816 * f_sd, 0.0, None), 1)
    future["low_95"] = np.round(np.clip(f_pred - 1.9600 * f_sd, 0.0, None), 1)
    future["high_95"] = np.round(np.clip(f_pred + 1.9600 * f_sd, 0.0, None), 1)

    assert (future["base_forecast"] >= 0).all()
    assert (future["low_80"] >= 0).all()
    assert (future["low_95"] >= 0).all()

    # Weekly aggregated forecast (using sqrt(7) scaling on daily residual std for independent daily errors)
    weekly = future.groupby("forecast_week", as_index=False).agg(
        start_date=("forecast_date", "min"),
        end_date=("forecast_date", "max"),
        days=("forecast_date", "count"),
        base_orders=("base_forecast", "sum"),
    )
    wk_sd = f_sd * np.sqrt(7.0)
    weekly["low_80_orders"] = np.round(np.clip(weekly["base_orders"] - 1.2816 * wk_sd, 0.0, None), 0)
    weekly["high_80_orders"] = np.round(np.clip(weekly["base_orders"] + 1.2816 * wk_sd, 0.0, None), 0)
    weekly["low_95_orders"] = np.round(np.clip(weekly["base_orders"] - 1.9600 * wk_sd, 0.0, None), 0)
    weekly["high_95_orders"] = np.round(np.clip(weekly["base_orders"] + 1.9600 * wk_sd, 0.0, None), 0)
    weekly["base_orders"] = np.round(weekly["base_orders"], 0)
    weekly["start_date"] = weekly["start_date"].dt.strftime("%Y-%m-%d")
    weekly["end_date"] = weekly["end_date"].dt.strftime("%Y-%m-%d")

    tot_base = float(future["base_forecast"].sum())
    tot_sd = f_sd * np.sqrt(28.0)
    tot_low80 = max(0.0, tot_base - 1.2816 * tot_sd)
    tot_high80 = tot_base + 1.2816 * tot_sd
    tot_low95 = max(0.0, tot_base - 1.9600 * tot_sd)
    tot_high95 = tot_base + 1.9600 * tot_sd

    # Save outputs
    val_df.to_csv(REPORTS / "bonus_night_forecast_validation.csv", index=False)
    daily_out = future[["forecast_date", "day_name", "forecast_week", "model_used", "base_forecast", "low_80", "high_80", "low_95", "high_95"]].copy()
    daily_out["forecast_date"] = daily_out["forecast_date"].dt.strftime("%Y-%m-%d")
    daily_out.to_csv(REPORTS / "bonus_night_forecast_daily.csv", index=False)
    weekly.to_csv(REPORTS / "bonus_night_forecast_weekly.csv", index=False)

    # Historical weekday vs weekend stats
    wkday_mean = float(daily.loc[~daily["is_weekend"], "night_orders"].mean())
    wkend_mean = float(daily.loc[daily["is_weekend"], "night_orders"].mean())
    hist_mean = float(daily["night_orders"].mean())
    hist_min = int(daily["night_orders"].min())
    hist_max = int(daily["night_orders"].max())

    md = f"""# Bonus 2 — Four-Week Night Demand Forecast

**Historical training window:** 28 September – 22 November 2026 (`56` complete daily observations; `29,343` night orders)  
**Forecast window:** 23 November – 20 December 2026 (`28` calendar days; `4` weeks)  
**Selected model:** **`{best_model}`** (lowest held-out WAPE on chronological 14-day test set)

---

## Historical Pattern Summary

- Daily night orders: mean **`{hist_mean:.1f}`/day** (min `{hist_min}`, max `{hist_max}`; `0` missing dates)
- Weekday average (Mon–Fri): **`{wkday_mean:.1f}`/day**
- Weekend average (Sat–Sun): **`{wkend_mean:.1f}`/day** (`{100.0 * (wkend_mean / wkday_mean - 1):+.1f}%` vs weekday)

## Time-Based Validation (Train: 42 days | Test: 14 days)

| Model | MAE (orders/day) | WAPE (%) | RMSE (orders/day) |
|---|---:|---:|---:|
"""
    for _, r in val_df.iterrows():
        md += f"| {r['model']} | {r['mae_orders_per_day']:.2f} | {r['wape_pct']:.2f}% | {r['rmse_orders_per_day']:.2f} |\n"

    md += f"""
## 4-Week Forecast Summary (23 Nov – 20 Dec 2026)

- **Base 4-week total:** **`{tot_base:,.0f}` night orders** (`{tot_base / 28:.1f}`/day average)
- **80% uncertainty range (Low / High):** `{tot_low80:,.0f}` – `{tot_high80:,.0f}` orders
- **95% uncertainty range (Low / High):** `{tot_low95:,.0f}` – `{tot_high95:,.0f}` orders

| Forecast Week | Dates | Base Orders | 80% Range | 95% Range |
|---|---|---:|---:|---:|
"""
    for _, r in weekly.iterrows():
        md += (
            f"| {r['forecast_week']} | {r['start_date']} to {r['end_date']} | "
            f"**{r['base_orders']:,.0f}** | {r['low_80_orders']:,.0f} – {r['high_80_orders']:,.0f} | "
            f"{r['low_95_orders']:,.0f} – {r['high_95_orders']:,.0f} |\n"
        )

    md += """
## Limitations & Important Notes

1. **Short history (56 days):** Only eight weeks of post-launch data are available. Monthly seasonality, holidays, and major weather or festival spikes cannot be learned reliably.
2. **Policy assumption:** The forecast assumes the operating environment (store footprint, pricing, and delivery fees) stays broadly similar. Ending blanket free delivery may lower order frequency below the historical trend.
3. **Uncertainty, not a guarantee:** Prediction intervals assume approximately independent daily residual variance (`residual std = """ + f"{f_sd:.2f}" + """` orders/day). Future revenue or profitability is not projected because basket size, discounts, and fee policies are separate decisions.
4. **All forecasts and intervals are clipped ≥ 0** (no negative orders).

**Outputs:** `reports/bonus_night_forecast_validation.csv`, `reports/bonus_night_forecast_daily.csv`, `reports/bonus_night_forecast_weekly.csv`
"""
    (REPORTS / "bonus_night_forecast.md").write_text(md, encoding="utf-8")

    print("BONUS 2 COMPLETE — Selected:", best_model)
    print(val_df.to_string(index=False))
    print(f"\n4-week base total: {tot_base:,.0f} (80%: {tot_low80:,.0f}-{tot_high80:,.0f} | 95%: {tot_low95:,.0f}-{tot_high95:,.0f})")
    print(weekly.to_string(index=False))


if __name__ == "__main__":
    main()
