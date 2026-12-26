# Reports Directory Guide

This guide helps evaluators and leadership navigate the organised `reports/` directory quickly.

## Where to Start
1. **`reports/final/cfo_memo.md`** — Concise one-page executive summary & recommendations.
2. **`reports/final/Zippto_Night_Owl_Business_Analysis_Report_FINAL.pdf`** — Complete 9-page corporate business analysis report (`.docx` editable version alongside it).
3. **`reports/bonus/bonus_analysis_summary.md`** — Summary of the three bonus analyses (cross-day cohorts, 4-week forecast, and Ask the Data).

---

## Folder Structure

### `reports/final/` — Final Deliverables
- `Zippto_Night_Owl_Business_Analysis_Report_FINAL.pdf` — Final formatted PDF report (unchanged).
- `Zippto_Night_Owl_Business_Analysis_Report_FINAL.docx` — Editable Word report (unchanged).
- `cfo_memo.md` — One-page CFO decision memorandum.

### `reports/bonus/` — Bonus Analyses & Validation
- `bonus_analysis_summary.md` — Concise overview of all three bonus features.
- `bonus_cross_day_analysis.md` — Bonus 1 report (cross-day customer behaviour).
- `bonus_cross_day_cohorts.csv` / `bonus_cross_day_city.csv` — Aggregated cohort tables (zero customer IDs).
- `bonus_night_forecast.md` — Bonus 2 report (historical-origin 4-week night demand forecast).
- `bonus_night_forecast_daily.csv` / `bonus_night_forecast_weekly.csv` / `bonus_night_forecast_validation.csv` — Forecast & validation tables.
- `FINAL_BONUS_AUDIT.md` — Independent audit covering Bonus 1–3 and UI verification.

### `reports/evidence/` — Mandatory Analytical Evidence (M1–M4 & M7)
- **M1 (Data Quality):** `data_quality_summary.csv`, `data_quality_decisions.md`, `m1_data_quality_issue_register.csv`, `status_reconciliation.csv`, `refund_reconciliation.csv`, `timezone_audit.csv`, `city_standardization_audit.csv`, `missing_values_audit.csv`.
- **M2 (Unit Economics):** `unit_economics_methodology.md`, `unit_economics_night_day.csv`, `unit_economics_night_by_city.csv`, `unit_economics_by_city_hour.csv`, `night_store_cost_audit.csv`.
- **M3 (Business Questions):** `12_business_answers.md`, `12_business_answers.csv`.
- **M4 (Experimentation):** `experiment_analysis.md`, `experiment_group_summary.csv`, `experiment_inference.csv`, `experiment_weekly_effect.csv`, `experiment_novelty_model.csv`, `experiment_novelty_summary.csv`, `experiment_randomization_checks.csv`, `experiment_preperiod_balance.csv`.
- **M7 (AI Judgment):** `ai_judgment_notes.md`.

### `reports/archive/` — Internal Development Artifacts
Intermediate reconciliations, earlier evidence packs, and duplicated helper exports preserved for audit history (not required reading for evaluators).

### Top-Level Guides
- `REPORTS_DIRECTORY_GUIDE.md` — This guide.
- `GEMINI_ASSISTANT_IMPLEMENTATION.md` — Architecture, setup, security, and test documentation for **Zippto Intelligence**.
