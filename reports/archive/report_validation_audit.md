# Zippto Night Owl — Report Validation Audit

**Audit Date:** 26 December 2026  
**Environment:** Project `.venv` (`Python 3.11.4`, `pandas 3.1.2`, `numpy 2.4.6`, `duckdb 2.0.1`, `scipy 1.17.1`, `statsmodels 0.15.0`, `pyarrow 26.0.1`)

---

## 1. Files Inspected
- **Assignment & cost definitions:** `data/raw/questions.md`, `data/raw/README.md`, `data/raw/cost_sheet.json`, `data/raw/cost_rider_by_hour.csv`
- **Analytical scripts & SQL:** `src/01_data_audit.py`, `src/02_m1_evidence.py`, `src/03_unit_economics.py`, `src/04_business_answers.py`, `src/05_experiment_analysis.py`, `sql/12_business_questions.sql`
- **Processed data:** `data/processed/orders_since_launch_economics.parquet`
- **Reports:** `reports/cfo_memo.md`, `reports/ai_judgment_notes.md`, `reports/12_business_answers.md`, `reports/12_business_answers.csv`, `reports/data_quality_summary.csv`, `reports/m1_data_quality_issue_register.csv`, `reports/status_reconciliation.csv`, `reports/refund_reconciliation.csv`, `reports/timezone_audit.csv`, `reports/city_standardization_audit.csv`, `reports/unit_economics_methodology.md`, `reports/unit_economics_night_day.csv`, `reports/unit_economics_night_by_city.csv`, `reports/unit_economics_by_city_hour.csv`, `reports/night_store_cost_audit.csv`, `reports/experiment_analysis.md`, `reports/experiment_group_summary.csv`, `reports/experiment_inference.csv`, `reports/experiment_weekly_effect.csv`, `reports/experiment_novelty_model.csv`, `reports/experiment_novelty_summary.csv`, `reports/experiment_randomization_checks.csv`, `reports/experiment_preperiod_balance.csv`
- **Draft & app:** Uploaded 10-page draft PDF/DOCX images, `dashboard/app.py`, `README.md`

---

## 2. Pipeline Execution Results

All five analysis scripts were executed sequentially in `.venv` (stdout captured in scratch log):

| Command | Exit Code | Status |
|---|---:|---|
| `.venv\Scripts\python.exe src/01_data_audit.py` | `0` | PASS |
| `.venv\Scripts\python.exe src/02_m1_evidence.py` | `0` | PASS |
| `.venv\Scripts\python.exe src/03_unit_economics.py` | `0` | PASS |
| `.venv\Scripts\python.exe src/04_business_answers.py` | `0` | PASS |
| `.venv\Scripts\python.exe src/05_experiment_analysis.py` | `0` | PASS |

Total runtime: ~38 seconds. No scripts failed and no analytical source files were altered.

---

## 3. Financial Formula & SQL-to-Python Reconciliation

Checked directly on all `173,726` rows of `data/processed/orders_since_launch_economics.parquet`:
- `max|net_revenue − (0.22 × (gmv − discount) + delivery_fee)|` = **`0.0000000000`**
- `max|net_gmv − (gmv − refund_gmv)|` = **`0.0000000000`**
- `max|contribution_margin − (net_revenue − rider_cost − packaging_cost − night_store_cost)|` = **`0.0000000000`**
- City-level `net_gmv` check (`gross_gmv − refunded_gmv − net_gmv`) max difference = **`0.0`**

---

## 4. All 12 Business Question Checks

| Q# | Answer Verified | Source | Status |
|---|---|---|---|
| Q1 | `316,981` delivered orders (16 weeks); `173,726` post-launch | `reports/12_business_answers.csv` | PASS |
| Q2 | Bengaluru `₹32,123,771.74` > Mumbai `₹29,164,027.49` > Gurugram `₹17,017,372.66` > Hyderabad `₹16,815,852.52` | DuckDB SQL & parquet | PASS |
| Q3 | `29,343 / 173,726` = **`16.89%`** | `reports/12_business_answers.csv` | PASS |
| Q4 | Night AOV **`₹475.08`**; Day AOV **`₹575.30`** | `reports/12_business_answers.csv` | PASS |
| Q5 | Night on-time **`80.31%`**; Day on-time **`66.58%`** | `reports/12_business_answers.csv` | PASS |
| Q6 | Night CM/order **`−₹21.52`**; Day CM/order **`+₹97.17`** | `reports/unit_economics_night_day.csv` | PASS |
| Q7 | Weakest night city: **Hyderabad (`−₹52.14/order`)** | `reports/unit_economics_night_by_city.csv` | PASS |
| Q8 | Repeat night buyers: **`7,687 / 8,968` (`85.72%`)** | `reports/12_business_answers.csv` | PASS |
| Q9 | Night refund rate: **`2.72%`**; Day: **`1.81%`** | `reports/12_business_answers.csv` | PASS |
| Q10 | Duplicate order rows removed: **`3,702`** (`1,133` exact duplicates included inside `3,702`) | `reports/m1_data_quality_issue_register.csv` | PASS |
| Q11 | Raw UTC-stamped rows converted: **`102,224`** | `reports/timezone_audit.csv` | PASS |
| Q12 | Control `0.6501` vs Free delivery `0.7467`; lift **`+14.85%`** (`14.854998%` unrounded; `14.8550%` 4 d.p.) | `sql/12_business_questions.sql` & `experiment_inference.csv` | PASS (double-rounding corrected in report) |

---

## 5. Discrepancies Found & Resolved

1. **Q12 Frequency Lift Rounding (`+14.86%` in draft vs `+14.85%` exact 2 d.p.):**
   - Exact ratio: `(15,754 / 21,098) / (13,589 / 20,902) − 1 = 14.8549978189%`.
   - Direct 2-decimal rounding in both Python and DuckDB gives **`+14.85%`**. The draft stated `+14.86%` from double-rounding the 4-d.p. M4 display string `14.8550%`.
   - **Resolution:** Final report displays **`+14.85%` (`14.8550%` at 4 d.p.)** and documents the note transparently. Source reports left unchanged.
2. **Weekly Order Counts in Experiment (omitted in draft):**
   - Earlier notes cited weekly sums of `16,115` and `14,008`. The freshly regenerated `reports/experiment_weekly_effect.csv` sums to **`15,754` (free delivery)** and **`13,589` (control)** — matching `reports/experiment_group_summary.csv` **exactly**.
   - **Resolution:** Verified weekly order counts are included in Section 7 of the final report.
3. **`unit_economics_methodology.md` Formula Note:**
   - The Markdown text mentions subtracting `refunded GMV` inside `net_revenue`, whereas `data/raw/cost_sheet.json` and `src/03_unit_economics.py` (matching the parquet with `0.0` error) use `22% × (GMV − discount) + delivery fee`.
   - **Resolution:** Final report uses the verified formula and documents the stale prose note in Section 10. Source files left unchanged.

---

## 6. Document & PDF Rendering Notes
- Final Word document generated cleanly with `python-docx`: `reports/Zippto_Night_Owl_Business_Analysis_Report_FINAL.docx`.
- LibreOffice / Word COM is not installed in this environment, so `reports/Zippto_Night_Owl_Business_Analysis_Report_FINAL.pdf` was generated directly via `reportlab` using the exact same verified data, sections, and corporate styling, with every page rendered to PNG via `pymupdf` and visually inspected for pagination, readability, blank pages, and table alignment.
- No unresolved critical blockers exist.
