# Gemini Validation Audit Log

**Audit Date:** 26 December 2026  
**Environment:** `.venv` (`Python 3.11.4`, `pandas 3.1.2`, `numpy 2.4.6`, `duckdb 2.0.1`, `scipy 1.17.1`, `statsmodels 0.15.0`, `pyarrow 26.0.1`)

## 1. Pipeline Execution Results (Freshly Executed)
| Command | Exit Code | Status |
|---|---:|---|
| `.venv\Scripts\python.exe src/01_data_audit.py` | `0` | PASS |
| `.venv\Scripts\python.exe src/02_m1_evidence.py` | `0` | PASS |
| `.venv\Scripts\python.exe src/03_unit_economics.py` | `0` | PASS |
| `.venv\Scripts\python.exe src/04_business_answers.py` | `0` | PASS |
| `.venv\Scripts\python.exe src/05_experiment_analysis.py` | `0` | PASS |

*(Full run duration: ~38 seconds; zero failures.)*

## 2. Files Inspected
- `data/raw/questions.md`, `data/raw/README.md`, `data/raw/cost_sheet.json`, `data/raw/cost_rider_by_hour.csv`
- `src/01_data_audit.py` (including lines 119–130 confirming `_source_priority` `app=0, legacy_pos=1`), `src/02_m1_evidence.py`, `src/03_unit_economics.py`, `src/04_business_answers.py`, `src/05_experiment_analysis.py`
- `sql/12_business_questions.sql`
- `data/processed/orders_since_launch_economics.parquet`
- All `reports/*.csv` and `reports/*.md` listed in the brief (`data_quality_summary.csv`, `m1_data_quality_issue_register.csv`, `status_reconciliation.csv`, `refund_reconciliation.csv`, `timezone_audit.csv`, `city_standardization_audit.csv`, `missing_values_audit.csv`, `unit_economics_*.csv`, `night_store_cost_audit.csv`, `12_business_answers.*`, `experiment_*.csv`, `experiment_analysis.md`, `data_quality_decisions.md`, `ai_judgment_notes.md`, `README.md`, `dashboard/app.py`).

## 3. Core Reconciliation Checks
- **M1:** Raw `340,249` → dedup `336,547` (`3,702` removed, `1,133` exact subset) → test removal `900` unique (`917` raw) → `316,981` delivered (`16` weeks); `102,224` UTC converted (`0` errors); `13 → 4` cities (`0` missing); `10,005` refunds linked (`0` unmatched); `0` missing financial/SLA values in delivered set.
- **M2 formulas (parquet `173,726` rows):** `net_revenue`, `net_gmv`, and `contribution_margin` all matched exact formulas with **`0.0000000000`** max absolute error.
- **Store-night audit:** `16` stores × `56` nights = `896` rows; `4` stores / `₹515,200` per city; **`0` zero-order nights**; total `₹2,060,800.00`.
- **M3 SQL vs Python:** All 12 answers match; Q2 city `gross − refund − net` max error = **`0.0`**.
- **M4 experiment:** Weekly CSV sums **`15,754`** (`free_delivery`) and **`13,589`** (`control`), matching `experiment_group_summary.csv` exactly.

## 4. Discrepancies Found
1. **Q12 lift rounding:** Exact `(15,754/21,098)/(13,589/20,902) − 1 = 14.854998%`. Direct 2-d.p. rounding (`Q12 SQL`) = **`14.85%`**. Earlier draft cited `14.86%` by double-rounding `14.8550%`.
2. **Stale weekly counts in earlier notes:** Earlier notes cited `16,115 / 14,008`; fresh `reports/experiment_weekly_effect.csv` sums cleanly to **`15,754 / 13,589`**.
3. **Stale prose in `reports/unit_economics_methodology.md`:** Mentions subtracting `refunded GMV` inside `net_revenue`, whereas `cost_sheet.json` and `src/03_unit_economics.py` (and the Parquet output) compute `22% × (GMV − discount) + delivery fee`.
