"""Bonus 1 — Cross-day behaviour of Night Owl users.

Descriptive observational analysis of post-launch (28 Sep - 22 Nov 2026, IST)
cleaned delivered orders. Builds mutually exclusive customer cohorts:
  - Night-only:   >=1 night order, 0 day orders
  - Day-only:     >=1 day order, 0 night orders
  - Cross-period: >=1 night order AND >=1 day order

Also checks pre-launch (< 28 Sep 2026) daytime ordering history to test
whether night buyers were predominantly existing daytime customers.

Outputs (aggregated, zero customer IDs):
  - reports/bonus_cross_day_cohorts.csv
  - reports/bonus_cross_day_city.csv
  - reports/bonus_cross_day_analysis.md
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
POST_PARQUET = ROOT / "data" / "processed" / "orders_since_launch_economics.parquet"
FULL_CLEANED = ROOT / "data" / "processed" / "orders_cleaned_delivered.csv"
REPORTS = ROOT / "reports"
LAUNCH_DATE = pd.Timestamp("2026-09-28 00:00:00")


def main() -> None:
    df = pd.read_parquet(POST_PARQUET)
    df["customer_id"] = df["customer_id"].astype("string").str.strip()
    df["order_id"] = df["order_id"].astype("string").str.strip()
    df["hour"] = pd.to_numeric(df["hour"], errors="raise").astype(int)
    df["is_night"] = df["hour"].between(0, 3)

    # Reconciliation guards against M2 totals
    total_orders = len(df)
    night_total = int(df["is_night"].sum())
    day_total = int((~df["is_night"]).sum())
    assert total_orders == 173726, f"Unexpected post-launch total: {total_orders}"
    assert night_total == 29343 and day_total == 144383

    # Build customer-level post-launch summary
    cust = (
        df.groupby("customer_id", as_index=False)
        .agg(
            primary_city=("city_clean", lambda s: s.mode().iloc[0]),
            night_orders=("is_night", "sum"),
            total_orders=("order_id", "count"),
            night_gmv=("gmv", lambda s: s[df.loc[s.index, "is_night"]].sum()),
            day_gmv=("gmv", lambda s: s[~df.loc[s.index, "is_night"]].sum()),
            total_gmv=("gmv", "sum"),
            total_cm=("contribution_margin", "sum"),
        )
    )
    cust["night_orders"] = cust["night_orders"].astype(int)
    cust["day_orders"] = (cust["total_orders"] - cust["night_orders"]).astype(int)

    conditions = [
        (cust["night_orders"] >= 1) & (cust["day_orders"] == 0),
        (cust["night_orders"] == 0) & (cust["day_orders"] >= 1),
        (cust["night_orders"] >= 1) & (cust["day_orders"] >= 1),
    ]
    cust["cohort"] = np.select(conditions, ["Night-only", "Day-only", "Cross-period"], default="Invalid")
    assert (cust["cohort"] != "Invalid").all(), "Invalid cohort assignment found"

    # Mutually exclusive reconciliation assertions
    total_customers = len(cust)
    assert int(cust["night_orders"].sum()) == night_total
    assert int(cust["day_orders"].sum()) == day_total
    assert int(cust["total_orders"].sum()) == total_orders

    # Pre-launch daytime history check (< 28 Sep 2026)
    pre_df = pd.read_csv(FULL_CLEANED, usecols=["customer_id", "created_at_ist", "status"], low_memory=False)
    pre_df["created_at_ist"] = pd.to_datetime(pre_df["created_at_ist"], format="mixed", errors="raise")
    pre_df = pre_df[pre_df["created_at_ist"] < LAUNCH_DATE].copy()
    pre_df["customer_id"] = pre_df["customer_id"].astype("string").str.strip()
    pre_buyers = set(pre_df["customer_id"].unique())
    cust["had_prelaunch_order"] = cust["customer_id"].isin(pre_buyers)

    # Cohort summary table
    cohort_order = ["Cross-period", "Day-only", "Night-only"]
    rows = []
    for cname in cohort_order:
        sub = cust[cust["cohort"] == cname]
        n_c = len(sub)
        n_ord = int(sub["night_orders"].sum())
        d_ord = int(sub["day_orders"].sum())
        t_ord = int(sub["total_orders"].sum())
        rows.append(
            {
                "cohort": cname,
                "customers": n_c,
                "customer_share_pct": round(100.0 * n_c / total_customers, 2),
                "night_orders": n_ord,
                "day_orders": d_ord,
                "total_orders": t_ord,
                "avg_night_orders_per_cust": round(n_ord / n_c, 4) if n_c else 0.0,
                "avg_day_orders_per_cust": round(d_ord / n_c, 4) if n_c else 0.0,
                "avg_total_orders_per_cust": round(t_ord / n_c, 4) if n_c else 0.0,
                "avg_gmv_per_cust_inr": round(sub["total_gmv"].sum() / n_c, 2) if n_c else 0.0,
                "avg_cm_per_cust_inr": round(sub["total_cm"].sum() / n_c, 2) if n_c else 0.0,
                "total_repeat_rate_pct": round(100.0 * (sub["total_orders"] >= 2).mean(), 2) if n_c else 0.0,
                "night_repeat_rate_pct": round(100.0 * (sub["night_orders"] >= 2).mean(), 2) if n_ord > 0 else np.nan,
                "day_repeat_rate_pct": round(100.0 * (sub["day_orders"] >= 2).mean(), 2) if d_ord > 0 else np.nan,
                "prelaunch_active_customers": int(sub["had_prelaunch_order"].sum()),
                "prelaunch_active_pct": round(100.0 * sub["had_prelaunch_order"].mean(), 2) if n_c else 0.0,
            }
        )
    cohort_df = pd.DataFrame(rows)
    assert int(cohort_df["customers"].sum()) == total_customers
    assert int(cohort_df["night_orders"].sum()) == night_total
    assert int(cohort_df["day_orders"].sum()) == day_total

    # City-wise cohort breakdown
    city_rows = []
    for city in sorted(cust["primary_city"].unique()):
        csub = cust[cust["primary_city"] == city]
        city_total_c = len(csub)
        for cname in cohort_order:
            sub = csub[csub["cohort"] == cname]
            n_c = len(sub)
            city_rows.append(
                {
                    "city_clean": city,
                    "cohort": cname,
                    "customers": n_c,
                    "city_customer_share_pct": round(100.0 * n_c / city_total_c, 2) if city_total_c else 0.0,
                    "night_orders": int(sub["night_orders"].sum()),
                    "day_orders": int(sub["day_orders"].sum()),
                    "total_orders": int(sub["total_orders"].sum()),
                    "avg_gmv_per_cust_inr": round(sub["total_gmv"].sum() / n_c, 2) if n_c else 0.0,
                    "prelaunch_active_pct": round(100.0 * sub["had_prelaunch_order"].mean(), 2) if n_c else 0.0,
                }
            )
    city_df = pd.DataFrame(city_rows)

    # Save CSVs (zero customer IDs)
    cohorts_out = REPORTS / "bonus_cross_day_cohorts.csv"
    city_out = REPORTS / "bonus_cross_day_city.csv"
    cohort_df.to_csv(cohorts_out, index=False)
    city_df.to_csv(city_out, index=False)

    # Key summary stats for Markdown report
    night_buyers = cust[cust["night_orders"] >= 1]
    never_night = cust[cust["night_orders"] == 0]
    cross = cust[cust["cohort"] == "Cross-period"]
    night_only = cust[cust["cohort"] == "Night-only"]

    avg_day_per_night_buyer = night_buyers["day_orders"].mean()
    avg_day_per_never_night = never_night["day_orders"].mean()
    avg_night_per_cross = cross["night_orders"].mean()
    pct_night_buyers_cross = 100.0 * len(cross) / len(night_buyers)
    pct_night_buyers_prelaunch = 100.0 * night_buyers["had_prelaunch_order"].mean()
    pct_never_night_prelaunch = 100.0 * never_night["had_prelaunch_order"].mean()

    md = f"""# Bonus 1 — Cross-Day Behaviour of Night Owl Users

**Period:** 28 September – 22 November 2026 (8 weeks post-launch, IST)  
**Population:** Cleaned delivered orders only (`173,726` orders; `29,343` night, `144,383` day)  
**Unique active customers:** `{total_customers:,}`  
**Analysis type:** Descriptive observational (not causal)

---

## Executive Answer

Night Owl buyers are **overwhelmingly cross-period customers and existing daytime users**, not an isolated night-only segment:

- Of **`{len(night_buyers):,}`** customers who placed at least one night order, **`{len(cross):,}` (`{pct_night_buyers_cross:.2f}%`)** also placed at least one daytime order during the same 8-week window.
- Only **`{len(night_only):,}` (`{100.0 * len(night_only) / total_customers:.2f}%` of all active customers)** were night-only buyers.
- Looking back before launch (`< 28 Sep 2026`), **`{pct_night_buyers_prelaunch:.2f}%`** of night buyers had already ordered during the pre-launch period (compared with **`{pct_never_night_prelaunch:.2f}%`** of day-only customers).

---

## Customer Cohort Summary

| Cohort | Customers | % of Active | Night Orders | Day Orders | Avg Night / Cust | Avg Day / Cust | Avg Total / Cust | Avg GMV / Cust | Pre-Launch Active % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""
    for _, r in cohort_df.iterrows():
        md += (
            f"| {r['cohort']} | {int(r['customers']):,} | {r['customer_share_pct']:.2f}% | "
            f"{int(r['night_orders']):,} | {int(r['day_orders']):,} | {r['avg_night_orders_per_cust']:.2f} | "
            f"{r['avg_day_orders_per_cust']:.2f} | {r['avg_total_orders_per_cust']:.2f} | "
            f"₹{r['avg_gmv_per_cust_inr']:,.2f} | {r['prelaunch_active_pct']:.2f}% |\n"
        )

    md += f"""
## Key Observational Metrics

- **Average daytime orders per night buyer:** `{avg_day_per_night_buyer:.2f}` (vs `{avg_day_per_never_night:.2f}` for customers who never ordered at night)
- **Average night orders per cross-period customer:** `{avg_night_per_cross:.2f}`
- **Cross-period share of all night buyers:** `{pct_night_buyers_cross:.2f}%` (`{len(cross):,} / {len(night_buyers):,}`)
- **Repeat rate (all orders ≥ 2):** Cross-period `{cohort_df.loc[cohort_df['cohort']=='Cross-period','total_repeat_rate_pct'].iloc[0]:.2f}%` | Day-only `{cohort_df.loc[cohort_df['cohort']=='Day-only','total_repeat_rate_pct'].iloc[0]:.2f}%` | Night-only `{cohort_df.loc[cohort_df['cohort']=='Night-only','total_repeat_rate_pct'].iloc[0]:.2f}%`

## Important Limitations & Selection Bias

1. **Not incremental demand:** Cross-period ordering is strictly descriptive. Night buyers may simply be heavier, more engaged Zippto users who would have ordered during the day regardless.
2. **No causal claim:** Comparing night buyers against day-only customers is subject to strong selection bias (higher-frequency users are more likely to appear in both periods).
3. **Mutually exclusive reconciliation:** Cohort customer counts sum to **`{total_customers:,}`**; cohort night orders sum to **`{night_total:,}`**; cohort day orders sum to **`{day_total:,}`**. Refunds are excluded from order counts.

**Outputs:** `reports/bonus_cross_day_cohorts.csv`, `reports/bonus_cross_day_city.csv`
"""
    (REPORTS / "bonus_cross_day_analysis.md").write_text(md, encoding="utf-8")

    print("BONUS 1 COMPLETE")
    print(cohort_df.to_string(index=False))
    print(f"\nNight buyers={len(night_buyers):,}, Cross-period={len(cross):,} ({pct_night_buyers_cross:.2f}%)")
    print(f"Pre-launch active: night buyers={pct_night_buyers_prelaunch:.2f}% vs day-only={pct_never_night_prelaunch:.2f}%")
    print(f"Avg day orders: night buyer={avg_day_per_night_buyer:.2f} vs never-night={avg_day_per_never_night:.2f}")


if __name__ == "__main__":
    main()
