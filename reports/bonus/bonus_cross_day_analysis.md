# Bonus 1 — Cross-Day Behaviour of Night Owl Users

**Period:** 28 September – 22 November 2026 (8 weeks post-launch, IST)  
**Population:** Cleaned delivered orders only (`173,726` orders; `29,343` night, `144,383` day)  
**Unique active customers:** `37,580`  
**Analysis type:** Descriptive observational (not causal)

---

## Executive Answer

Night Owl buyers are **overwhelmingly cross-period customers and existing daytime users**, not an isolated night-only segment:

- Of **`8,968`** customers who placed at least one night order, **`7,740` (`86.31%`)** also placed at least one daytime order during the same 8-week window.
- Only **`1,228` (`3.27%` of all active customers)** were night-only buyers.
- Looking back before launch (`< 28 Sep 2026`), **`86.70%`** of night buyers had already ordered during the pre-launch period (compared with **`89.87%`** of day-only customers).

---

## Customer Cohort Summary

| Cohort | Customers | % of Active | Night Orders | Day Orders | Avg Night / Cust | Avg Day / Cust | Avg Total / Cust | Avg GMV / Cust | Pre-Launch Active % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cross-period | 7,740 | 20.60% | 25,330 | 30,842 | 3.27 | 3.98 | 7.26 | ₹3,846.84 | 90.85% |
| Day-only | 28,612 | 76.14% | 0 | 113,541 | 0.00 | 3.97 | 3.97 | ₹2,283.59 | 89.87% |
| Night-only | 1,228 | 3.27% | 4,013 | 0 | 3.27 | 0.00 | 3.27 | ₹1,540.12 | 60.50% |

## Key Observational Metrics

- **Average daytime orders per night buyer:** `3.44` (vs `3.97` for customers who never ordered at night)
- **Average night orders per cross-period customer:** `3.27`
- **Cross-period share of all night buyers:** `86.31%` (`7,740 / 8,968`)
- **Repeat rate (all orders ≥ 2):** Cross-period `100.00%` | Day-only `80.14%` | Night-only `85.18%`

## Important Limitations & Selection Bias

1. **Not incremental demand:** Cross-period ordering is strictly descriptive. Night buyers may simply be heavier, more engaged Zippto users who would have ordered during the day regardless.
2. **No causal claim:** Comparing night buyers against day-only customers is subject to strong selection bias (higher-frequency users are more likely to appear in both periods).
3. **Mutually exclusive reconciliation:** Cohort customer counts sum to **`37,580`**; cohort night orders sum to **`29,343`**; cohort day orders sum to **`144,383`**. Refunds are excluded from order counts.

**Outputs:** `reports/bonus_cross_day_cohorts.csv`, `reports/bonus_cross_day_city.csv`
