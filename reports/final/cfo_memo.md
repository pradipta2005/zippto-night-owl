# Memorandum

**To:** Chief Financial Officer & Executive Leadership  
**From:** Analytics & Commercial Finance  
**Date:** 26 December 2026  
**Subject:** Zippto Night Owl — Unit Economics Review & Free-Delivery Experiment Readout  
**Window:** 28 September – 22 November 2026 (8 weeks post-launch, IST)

---

## Executive Conclusion

**Night Owl is not economically sustainable in its current form.** Across the first eight weeks post-launch, night-time delivery (`00:00–03:59 IST`) generated **29,343 delivered orders** (`16.89%` of total volume) and an **80.31% on-time delivery rate, 13.73 percentage points higher than daytime performance**, but lost **₹631,513** on a fully loaded basis (**−₹21.52/order** versus **+₹97.17/order** during daytime).

The blanket **free-delivery experiment increased order frequency but reduced contribution margin**. While it raised night-order frequency by **+14.86%** overall (`0.7467` vs `0.6501` orders per assigned user; `p = 1.66e-10`), it produced no statistically significant lift in conversion or AOV, reduced variable contribution margin by **−₹12.48/user** and fully loaded contribution margin by **−₹19.17/user**, and saw its frequency lift decay from **+36.57%** in Week 1 to **−0.03%** in Week 8.

**Recommendation:** End blanket free delivery at night immediately. Focus next tests on fixed-cost absorption and basket economics in **Hyderabad** and **Gurugram**, where per-order losses are steepest.

---

## 1. Night vs Day Unit Economics (Measured Evidence)

Since launch, Zippto delivered **173,726 cleaned orders** (`316,981` over the full 16-week cleaned dataset). Every night market generates positive variable margin before fixed store costs (`+₹48.71/order` in aggregate), but **₹2,060,800** in fixed night-store overhead—combined with lower AOV, higher rider payouts, and higher refund rates—turns overall night economics negative.

| Metric | Night (`00:00–03:59 IST`) | Day (all other hours) | Difference (Night − Day) |
|---|---:|---:|---:|
| Delivered orders | 29,343 (`16.89%`) | 144,383 (`83.11%`) | — |
| Gross GMV | ₹13,940,154 | ₹83,063,651 | — |
| Average order value (AOV) | **₹475.08** | **₹575.30** | −₹100.22 |
| Refund rate *(linked refunds ÷ gross GMV)* | **2.72%** | **1.81%** | +0.91 pp |
| On-time delivery (SLA) | **80.31%** | **66.58%** | +13.73 pp |
| Net revenue / order | ₹113.71 | ₹138.99 | −₹25.28 |
| Rider cost / order | ₹58.00 | ₹34.81 | +₹23.19 |
| Packaging cost / order | ₹7.00 | ₹7.00 | ₹0.00 |
| Variable CM / order *(excl. store)* | +₹48.71 | +₹97.17 | −₹48.46 |
| Allocated night-store cost / order | ₹70.23 | ₹0.00 | +₹70.23 |
| **Fully loaded CM / order** | **−₹21.52** | **+₹97.17** | **−₹118.69** |
| **Total fully loaded CM** | **−₹631,513** | **+₹14,030,314** | — |

Customer demand itself is sticky: **85.72%** of night buyers (`7,687` of `8,968`) placed two or more night orders during the window. The challenge is cost structure and order density, not reliability.

---

## 2. City-Level Night Performance

All four cities carried the same eight-week fixed night-store cost (**₹515,200** per city — verified in `reports/night_store_cost_audit.csv`: **4 night-enabled stores × 56 nights = 224 store-nights × ₹2,300** per city; 16 stores and 896 store-nights total). Consequently, lower-volume cities suffer far larger per-order losses:

| City | Night Orders | Net Revenue | Fixed Store Cost | Total Night CM | Night CM / Order |
|---|---:|---:|---:|---:|---:|
| **Hyderabad** *(weakest / order)* | 5,061 | ₹580,269 | ₹515,200 | −₹263,896 | **−₹52.14** |
| **Gurugram** *(largest total loss)* | 5,239 | ₹590,355 | ₹515,200 | −₹265,380 | **−₹50.65** |
| **Mumbai** | 8,973 | ₹1,014,023 | ₹515,200 | −₹84,422 | **−₹9.41** |
| **Bengaluru** | 10,070 | ₹1,151,934 | ₹515,200 | −₹17,816 | **−₹1.77** |

**Bengaluru** (`−₹1.77/order`) and **Mumbai** (`−₹9.41/order`) are close to breakeven, whereas **Hyderabad** (`−₹52.14/order`) and **Gurugram** (`−₹50.65/order`) account for **₹529,276 (`83.8%`)** of total night losses despite delivering only `35.1%` of night orders.

---

## 3. Free-Delivery Experiment Readout (M4, Intention-to-Treat)

The 8-week experiment randomised **42,000 customers** (`21,098` free delivery vs `20,902` control). Zero-order customers are retained in all intention-to-treat (ITT) denominators. Randomisation and pre-period balance checks showed no detected imbalance (sample ratio `p = 0.3389`, city balance `p = 0.4925`, pre-period orders `p = 0.8257`, pre-period GMV `p = 0.5337`).

| Outcome | Free Delivery | Control | Difference | 95% CI | p-value | Assessment |
|---|---:|---:|---:|---|---:|---|
| Night orders / assigned user | 0.7467 | 0.6501 | +0.0966 (`+14.86%`*) | +0.0654 to +0.1266 | `1.66e-10` | Statistically significant |
| Night conversion | 21.53% | 21.18% | +0.3531 pp | −0.43 to +1.14 pp | `0.3773` | **Not significant** |
| AOV *(conditional on buyers)* | ₹475.54 | ₹474.54 | +₹0.99 | −₹4.08 to +₹6.00 | `0.7291` | **Not significant; descriptive** |
| **Variable CM / assigned user** | **₹27.82** | **₹40.30** | **−₹12.48** | −₹14.14 to −₹10.69 | `5.50e-48` | Significant value destruction |
| **Fully loaded CM / assigned user** | **−₹24.58** | **−₹5.41** | **−₹19.17** | −₹20.56 to −₹17.84 | `4.88e-174` | Significant value destruction |

*\*Unrounded M4 lift is `14.8550%` (`95% bootstrap CI: 9.84% to 19.94%`), rounding to `+14.86%`; the Q12 SQL report displays `14.85%`.*

**Novelty effect:** Observed weekly order-frequency lift fell from **+36.57%** in Week 1 (`2,287` vs `1,659` orders) to **−0.03%** in Week 8 (`1,777` vs `1,761` orders). In a Poisson regression with customer-clustered robust standard errors, the treatment/control rate ratio dropped from **1.3657** in Week 1 (`95% CI: 1.2697–1.4691`, `p = 5.55e-17`) to **0.9997** in Week 8 (`95% CI: 0.9278–1.0772`, `p = 0.9940`), with a Week 8-vs-Week 1 interaction ratio of **0.7320** (`95% CI: 0.6684–0.8017`, `p = 1.76e-11`).

**Commercial takeaway:** Waiving the ₹25 delivery fee encouraged existing buyers to order slightly more often early on—not new buyers to convert or baskets to grow—while eroding both variable and fully loaded unit economics.

---

## 4. Recommendations: Actions vs Hypotheses to Test

| Priority | Category | Action | Basis |
|---|---|---|---|
| 1 | **Act now (measured)** | **Discontinue blanket free delivery at night.** Restore the delivery fee structure while evaluating targeted alternatives. | Experiment caused **−₹12.48/user** variable CM and **−₹19.17/user** fully loaded CM loss, with Week 8 lift at **~0%**. |
| 2 | **Test next (hypothesis)** | **Pilot store consolidation or reduced night-store coverage in Hyderabad and Gurugram** rather than broad city exits. | Fixed store overhead (`₹515,200/city`) drives the **−₹52.14** and **−₹50.65/order** deficits; actual savings and SLA impact require a controlled pilot. |
| 3 | **Test next (hypothesis)** | **Test minimum-order thresholds or small-basket fees** to evaluate whether higher AOV can close the `₹100.22` gap versus daytime baskets. | Night AOV (`₹475.08`) is below daytime (`₹575.30`), and variable CM per order is positive before fixed costs. Demand elasticity is untested. |
| 4 | **Investigate (diagnostic)** | **Audit night-time refund drivers.** | Night refunds are **2.72%** of gross GMV vs **1.81%** daytime (+0.91 pp); root causes (stockouts, quality, fraud) are not captured in the current dataset. |

*No financial savings projections are claimed for proposed pilots until tested.*

---

## 5. Methodology Notes, Limitations & Audit Discrepancies

- **Scope & cleaning:** Analysis covers cleaned delivered orders (`status = DELIVERED`, duplicates and test orders removed, timestamps normalised to IST; `3,702` duplicate order rows removed and `102,224` raw UTC rows converted). Night is `00:00–03:59 IST`.
- **Fixed store-cost allocation:** Night-store cost (`₹2,300/store-night`) is applied across a complete store × calendar-date grid, including zero-order store-nights.
- **Variable vs fully loaded CM:** Variable CM excludes allocated fixed night-store overhead and is the more direct promotion-economics comparison; fully loaded CM reflects accounting profitability.
- **Causal limitations:** AOV is conditional on buyers who placed night orders and must not be interpreted as an unconditional causal effect. Novelty results cover eight weeks only; longer-term retention is unobserved.
- **Documented report discrepancies (source files unchanged):**
  1. **`net_revenue` formula note:** `cost_sheet.json` and the M2 calculation (`src/03_unit_economics.py`) define net revenue as `22% × (GMV − discount) + delivery fee` (matching the processed parquet). However, `reports/unit_economics_methodology.md` contains a text note reading `22% × (GMV − discount − refunded GMV) + delivery fee`.
  2. **Frequency lift rounding:** `reports/experiment_analysis.md` reports `14.8550%` (rounds to `+14.86%`), whereas `reports/12_business_answers.md` Q12 displays `+14.85%`.

*Companion interactive dashboard (five tabs: Overview, Experiment readout, Bonus analysis, Ask the data via **Zippto Intelligence** [`gemini-3.5-flash-lite` with deterministic Python retrieval over 13 approved non-identifying CSVs and automatic deterministic fallback], and synthetic Order explorer): no raw customer/order IDs, SQL execution, or API secrets are exposed.*
