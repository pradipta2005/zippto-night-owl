# Zippto Night Owl — Unit Economics & Experimentation Analysis

An end-to-end Business Analyst project examining the profitability of Zippto's late-night delivery operations (`00:00–03:59 IST`) across four Indian cities and evaluating an eight-week free-delivery experiment. Built as a submission for **India AI Open, Round 2**.

---

## Executive Summary

Zippto launched **Night Owl** late-night delivery on **28 September 2026** across Bengaluru, Mumbai, Gurugram, and Hyderabad. This project evaluates two core leadership questions:

1. **Are late-night operations economically sustainable?**
2. **Does blanket free delivery create durable, profitable customer behaviour?**

Over the first eight weeks post-launch (**28 September – 22 November 2026**, IST), late-night demand is established (`16.89%` of orders), and night orders achieve an **80.31%** on-time delivery rate (`13.73 pp` above daytime). However, **Night Owl loses money on a fully loaded basis** (`−₹21.52/order` vs `+₹97.17/order` daytime) because of lower basket sizes, higher rider payouts, and fixed night-store overhead.

The **free-delivery experiment increased order frequency (`+14.85%` exact 2-decimal lift; `+14.8550%` unrounded M4) but reduced contribution margin** (`−₹12.48/user` variable CM, `−₹19.17/user` fully loaded CM), and the initial frequency lift faded from **`+36.57%` in Week 1 to `−0.03%` in Week 8**.

---

## Key Findings

### Operating Performance (Since Launch: 28 Sep – 22 Nov 2026)

| Metric | Night (`00:00–03:59 IST`) | Day (all other hours) | Difference |
|---|---:|---:|---:|
| Delivered orders | 29,343 (`16.89%`) | 144,383 (`83.11%`) | — |
| Average order value (AOV) | **₹475.08** | **₹575.30** | −₹100.22 |
| Refund rate *(linked refunds ÷ gross GMV)* | 2.72% | 1.81% | +0.91 pp |
| On-time delivery (SLA) | 80.31% | 66.58% | +13.73 pp |
| Rider cost / order | ₹58.00 | ₹34.81 | +₹23.19 |
| Variable CM / order *(excl. fixed store)* | +₹48.71 | +₹97.17 | −₹48.46 |
| Allocated night-store cost / order | ₹70.23 | ₹0.00 | +₹70.23 |
| **Fully loaded CM / order** | **−₹21.52** | **+₹97.17** | **−₹118.69** |
| **Total fully loaded CM** | **−₹631,513** | **+₹14,030,314** | — |

### City-Level Night Profitability

All four cities carried the same eight-week fixed night-store cost (**₹515,200** per city: `4` night-enabled stores × `56` nights × `₹2,300/store-night`).

| City | Night Orders | Total Night CM | Night CM / Order |
|---|---:|---:|---:|
| **Hyderabad** *(weakest / order)* | 5,061 | −₹263,896 | **−₹52.14** |
| **Gurugram** *(largest total loss)* | 5,239 | −₹265,380 | **−₹50.65** |
| **Mumbai** | 8,973 | −₹84,422 | **−₹9.41** |
| **Bengaluru** | 10,070 | −₹17,816 | **−₹1.77** |

Hyderabad and Gurugram account for **83.8%** of total night losses while generating only **35.1%** of night orders.

### Free-Delivery Experiment (Intention-to-Treat, 42,000 Assigned Customers)

| Outcome | Free Delivery (`n = 21,098`) | Control (`n = 20,902`) | Difference | 95% CI | p-value |
|---|---:|---:|---:|---|---:|
| Night orders / assigned user | 0.7467 | 0.6501 | +0.0966 (`+14.8550%`*) | +0.0654 to +0.1266 | `1.66e-10` |
| Night conversion | 21.53% | 21.18% | +0.3531 pp | −0.43 to +1.14 pp | `0.3773` *(n.s.)* |
| AOV *(conditional on buyers)* | ₹475.54 | ₹474.54 | +₹0.99 | −₹4.08 to +₹6.00 | `0.7291` *(n.s.)* |
| **Variable CM / assigned user** | **₹27.82** | **₹40.30** | **−₹12.48** | −₹14.14 to −₹10.69 | `5.50e-48` |
| **Fully loaded CM / assigned user** | **−₹24.58** | **−₹5.41** | **−₹19.17** | −₹20.56 to −₹17.84 | `4.88e-174` |

*\*Exact unrounded lift is `14.8549978%`: M3 Q12 SQL rounds directly to `14.85%`, while M4 displays `14.8550%`.*

### Novelty Effect (Weeks 1–8)

- **Observed weekly lift:** dropped from **`+36.57%` in Week 1** (`2,287` vs `1,659` orders) to **`−0.03%` in Week 8** (`1,777` vs `1,761` orders).
- **Poisson regression (customer-clustered robust SEs):** Week 1 rate ratio **`1.3657`** (`95% CI: 1.2697–1.4691`, `p = 5.55e-17`); Week 8 rate ratio **`0.9997`** (`95% CI: 0.9278–1.0772`, `p = 0.9940`); Week 8 vs Week 1 interaction ratio **`0.7320`** (`95% CI: 0.6684–0.8017`, `p = 1.76e-11`).

---

## What the Dashboard Offers

Built in Streamlit with a warm editorial light theme and responsive layout (`dashboard/app.py`):

- **Overview:** Headline KPI snapshot, Night vs Day paired comparison strip, horizontal diverging city profitability chart, unit-economics cost stack, 24-hour demand & margin profile, weekly operating trend, dynamic chart takeaways, and a **Management readout** brief separating measured findings from proposed tests.
- **Experiment Readout:** Clearly separates the **City-filterable descriptive ITT summary** (from pre-aggregated `city × week × group` tables retaining zero-order denominators) from **pooled full-sample M4 inferential results**, novelty decay charts (observed vs Poisson model), randomisation/balance checks, and commercial interpretation.
- **Bonus Analysis:** Mutually exclusive cross-day customer cohorts (`86.31%` of night buyers also order during the day) and a chronologically validated 4-week daily night demand forecast (`14,151` base orders; `7-Day Rolling Mean`, `WAPE = 3.46%`).
- **Ask the Data (`Zippto Intelligence`):** Hybrid conversational analytics assistant pairing deterministic Python retrieval with the optional Google GenAI (`gemini-2.5-flash`) SDK (configurable via `GEMINI_API_KEY` / `GEMINI_MODEL`, with full deterministic fallback, zero SQL execution, and zero raw ID exposure).
- **Synthetic Order Explorer:** Interactive search, row-limit selector, formatted preview table, and CSV export powered exclusively by **`250` synthetic `DEMO-*` records**—zero real competition records are exposed.

---

## Analytical Methodology

1. **Data Quality & Cleaning (M1):** Cleaned `340,249` raw rows down to `316,981` delivered orders (16 weeks). Removed `3,702` duplicate order rows (preferring `app` over `legacy_pos`), removed `900` unique test orders after deduplication (`917` raw test rows), converted `102,224` UTC-stamped `legacy_pos` rows to IST, standardized `13` raw city spellings to `4` canonical cities via `stores.csv`, and linked `10,005` negative refund transactions via the `-R` suffix (`0` unmatched).
2. **Unit Economics (M2):** Mapped hourly rider payouts (`₹58` night, `₹42` shoulder, `₹34` day), packaging (`₹7/order`), and fixed night-store overhead (`₹2,300/store-night` across a complete store-by-date grid: `16` stores × `56` nights = `896` store-nights; `0` zero-order store-nights observed).
3. **Business Questions (M3):** Answered all 12 standardized questions in DuckDB SQL (`sql/12_business_questions.sql`), reconciled against the processed Parquet dataset.
4. **Experiment Design & Statistical Testing (M4):** Randomisation verified via 50:50 sample-ratio (`p = 0.3389`), city balance (`p = 0.4925`), and pre-period balance (`orders p = 0.8257`, `GMV p = 0.5337`). Evaluated ITT outcomes using Welch tests, Newcombe/bootstrap confidence intervals, customer-level permutation tests, and a customer-clustered Poisson novelty regression.

---

## AI-Assisted Development and Human Validation

AI assistance (Google Antigravity) was used to audit and refine the Streamlit dashboard, build the public aggregated data layer, draft the CFO memo, and organize project documentation. All analytical figures were checked against the underlying CSVs, audit tables, processed data, and scripts—**AI-generated prose was never treated as the source of truth**. Full details are documented in [`reports/evidence/ai_judgment_notes.md`](reports/evidence/ai_judgment_notes.md).

---

## Project Structure

```text
zippto-night-owl/
├── .streamlit/
│   └── config.toml                 # Light editorial Streamlit theme
├── dashboard/
│   └── app.py                      # Public-safe Streamlit dashboard (entrypoint)
├── data/
│   └── public/                     # Aggregated, non-identifying public summaries
│       ├── operating_aggregates.csv
│       ├── repeat_buyer_summary.csv
│       ├── experiment_city_summary.csv
│       ├── experiment_city_week.csv
│       ├── metadata.json
│       └── demo_orders_synthetic.csv
├── reports/
│   ├── REPORTS_DIRECTORY_GUIDE.md  # Start-here guide for evaluators
│   ├── GEMINI_ASSISTANT_IMPLEMENTATION.md
│   ├── final/                      # Final PDF, DOCX & one-page CFO memo
│   ├── bonus/                      # Cross-day cohorts, 4-week forecast & audit
│   ├── evidence/                   # Verified M1–M4 & M7 evidence tables/notes
│   └── archive/                    # Intermediate dev/reconciliation artifacts
├── scripts/
│   └── build_public_data.py        # Rebuilds & PII-validates data/public/
├── sql/
│   └── 12_business_questions.sql   # DuckDB analytical queries
├── src/
│   ├── 01_data_audit.py
│   ├── 02_m1_evidence.py
│   ├── 03_unit_economics.py
│   ├── 04_business_answers.py
│   └── 05_experiment_analysis.py
├── requirements.txt                # Deployment dependencies (Streamlit Cloud)
├── requirements-analysis.txt       # Full M1–M4 + public-data build dependencies
└── README.md
```

*(Local `data/raw/` and `data/processed/` directories are intentionally excluded from the public repository.)*

---

## Technology Stack

- **Dashboard & Visualization:** Python `3.11`, Streamlit (`1.69.0`), Plotly (`7.3.0`), Pandas (`3.1.2`), NumPy (`2.4.6`), PyArrow (`26.0.1`)
- **Analysis & Experimentation:** DuckDB (`2.0.1`), SciPy (`1.17.1`), Statsmodels (`0.15.0`)

---

## Running the Public Dashboard Locally

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The dashboard reads exclusively from `data/public/` and the pooled M4 CSVs in `reports/`. No raw or processed competition files are required.

---

## Reproducing the Analysis & Public Data Layer

If you have the authorized local competition datasets placed under `data/raw/`:

```bash
pip install -r requirements-analysis.txt

python src/01_data_audit.py
python src/02_m1_evidence.py
python src/03_unit_economics.py
python src/04_business_answers.py
python src/05_experiment_analysis.py
python src/06_bonus_cross_day.py
python src/07_bonus_night_forecast.py

# Regenerate and validate public-safe aggregates + synthetic demo table
python scripts/build_public_data.py
```

`build_public_data.py` runs automated checks for forbidden identifier columns, real-ID regex patterns, synthetic overlap, aggregate row bounds, and exact reconciliation against the M2/M4 totals before completing.

---

## Deploying to Streamlit Community Cloud

1. Push the repository (excluding `data/raw/` and `data/processed/`) to GitHub.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create a new app connected to the repository.
3. Set **Main file path** to `dashboard/app.py`.
4. Streamlit Community Cloud automatically installs `requirements.txt` from the repository root and loads `.streamlit/config.toml`.

---

## Data Privacy Notice

Original competition datasets (`data/raw/`) and row-level processed datasets (`data/processed/`) are **intentionally excluded** from this public repository. The public dashboard operates strictly on:

- Aggregated, non-identifying summary tables in `data/public/` (minimum cell size: `10` orders overall; `23` orders in the night window; zero real IDs or transaction timestamps),
- Pooled statistical summary CSVs in `reports/experiment_*.csv`, and
- A `250`-row **synthetic demonstration dataset** (`DEMO-ORD-*`, `DEMO-CUST-*`, `DEMO-S-*`) for the Order Explorer tab.

---

## Limitations and Analytical Caveats

- **Conditional AOV:** AOV is calculated among customers who placed orders and must not be interpreted as an unconditional causal treatment effect.
- **No contractual SLA benchmark:** Night on-time delivery (`80.31%`) outperforms daytime (`66.58%`), but no external SLA target is provided to classify it as meeting contract.
- **Short observation window:** The novelty analysis covers eight weeks; longer-term customer retention beyond Week 8 is unobserved.
- **Repeat buyer rate in public mode:** Exact repeat buyer rates are precomputed for overall, Night, Day, and single-city slices. Arbitrary custom slices (e.g., partial weeks or a single arm) display `N/A (slice)` rather than estimating unique customers from aggregated sums.
- **Documented source discrepancies (originals unchanged):**
  - `reports/unit_economics_methodology.md` describes `net_revenue` as subtracting `refunded GMV`, whereas `cost_sheet.json` and `src/03_unit_economics.py` (matching the processed parquet) compute `22% × (GMV − discount) + delivery fee`.
  - Exact unrounded frequency lift is `14.8549978%`, which rounds to `14.85%` in M3 Q12 SQL and is displayed as `14.8550%` in M4.

---

## Links

- **Live Dashboard:** https://zippto-night-owl-j8kknfcjiipqcev2mjf8yd.streamlit.app/
- **Public Report / CFO Memo:** [`reports/final/cfo_memo.md`](reports/final/cfo_memo.md)
