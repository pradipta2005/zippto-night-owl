# M7 — AI Judgment Notes

**Project:** Zippto Night Owl  
**Date:** 26 December 2026  

These notes explain where AI helped in this project, what was checked against the actual data, which decisions required judgment, and where historical records were not retained.

---

## 1. AI Tools and How They Were Used

**Verified from the project files and this session:**
- **Dashboard audit and fixes (M5 — `dashboard/app.py`, `.streamlit/config.toml`):** Google Antigravity helped inspect, fix, and redesign the Streamlit dashboard. This included fixing a Streamlit API mismatch (`use_container_width=True`), preserving missing values instead of filling them with zero, loading M4 statistics directly from `reports/experiment_*.csv`, fixing masthead overlap caused by Streamlit's top header bar, adding non-breaking paired KPI cards, and configuring a consistent light theme.
- **CFO memo drafting (M6 — `reports/cfo_memo.md`):** Google Antigravity helped draft the one-page memo, check the reported figures against the CSV outputs, verify city-level store counts in `reports/night_store_cost_audit.csv`, and tighten the wording.
- **M7 notes (`reports/ai_judgment_notes.md`):** Google Antigravity helped organize these notes from the existing project files.

**Earlier M1–M4 authoring history:**
- M1–M4 scripts (`src/01_data_audit.py` to `src/05_experiment_analysis.py`), `sql/12_business_questions.sql`, and the first version of `dashboard/app.py` were built with AI assistance during project development, though the original prompts and chat logs were not retained in the repository.

---

## 2. What Was Independently Validated

Key numbers and outputs were checked against the underlying CSV files, audit tables, processed data, and analytical scripts. AI-generated summaries were not treated as the source of truth:

- **M1 data-cleaning checks (`reports/data_quality_summary.csv`, `status_reconciliation.csv`, `timezone_audit.csv`, `city_standardization_audit.csv`):**
  - Raw rows: `340,249` → unique orders after deduplication: `336,547` (`3,702` duplicate rows removed).
  - Test orders removed after deduplication: `900` unique orders (`917` raw test rows).
  - Final cleaned delivered orders: `316,981` (`8,661` cancelled orders kept in audit only; `10,005` negative refund rows kept separately and linked with `0` unmatched refunds).
  - Timezone conversion: `102,224` `legacy_pos` UTC rows converted to IST (`0` parsing failures, `0` source mismatches).
  - City cleanup: `13` raw spellings mapped to `4` cities using `stores.csv` (`0` missing matches).
- **M2 unit economics and store-night audit (`reports/unit_economics_*.csv`, `night_store_cost_audit.csv`):**
  - `16` night-enabled stores (`4` per city × `56` nights = `224` store-nights per city, `896` total) × `₹2,300` = `₹515,200` per city (`₹2,060,800` total fixed cost).
  - Since-launch (`28 Sep – 22 Nov 2026`) delivered orders: `173,726` (`29,343` night, `144,383` day).
- **M3 SQL answers (`reports/12_business_answers.csv`, `12_business_answers.md`):** Checked against the processed Parquet dataset.
- **M4 experiment outputs (`reports/experiment_*.csv`):** Full-sample ITT (`21,098` free delivery vs `20,902` control; zero-order customers included), randomisation checks (sample ratio `p = 0.3389`, city balance `p = 0.4925`, pre-period orders `p = 0.8257`, pre-period GMV `p = 0.5337`), confidence intervals, p-values, and the Poisson novelty model.
- **M5 dashboard checks (Antigravity-assisted testing):** During this session, Antigravity ran `python -m py_compile dashboard/app.py`, Streamlit `AppTest` checks (0 exceptions across filters, search, reset, and chart selectors), programmatic M1–M4 number checks, and live browser checks at `1440px`, `1024px`, `768px`, and `390px`. These findings were reviewed and acted on during the redesign (no separate standalone test log was archived outside the session).
- **M6 memo checks (Antigravity-assisted):** Figures in `reports/cfo_memo.md` were programmatically compared against the source CSV files.

---

## 3. Important Human Decisions

The main judgment calls documented in `reports/data_quality_decisions.md`, `reports/unit_economics_methodology.md`, and `reports/experiment_analysis.md` are:

1. **Duplicate priority:** When the same `order_id` existed in both systems, `app` records were kept over `legacy_pos`.
2. **Timezones:** `app` timestamps were treated as IST, and `legacy_pos` timestamps ending in `Z` were converted from UTC to IST (+5h 30m).
3. **Canonical city names:** `stores.csv` was used as the source of truth for city names while keeping the raw `city` column.
4. **Order of test-order removal:** `is_test=True` rows were removed after deduplication so row counts stay consistent.
5. **Refund handling:** Negative refund rows were stored separately and linked back to delivered orders with the `-R` suffix. Missing delivery times for refunded/cancelled orders were not filled in.
6. **Store-night fixed costs:** Fixed costs (`₹2,300/store-night`) were calculated across the full store-by-date grid rather than only dates with orders. The audit table (`reports/night_store_cost_audit.csv`) confirmed **zero zero-order store-nights** during the 56-day window (`896` store-nights total).
7. **Experiment denominators & AOV:** Zero-order customers stayed in the ITT denominator. AOV was reported as conditional on buyers, not as an unconditional causal effect.
8. **Variable vs fully loaded margin:** Both were reported so direct promotion impact is not mixed with allocated fixed store overhead.

These decisions were reviewed against the audit tables and project brief definitions as part of building the analytical pipeline.

---

## 4. AI Limitations and Corrections

Several real issues were caught and fixed during code review, testing, and editing:

- **Streamlit API mismatch:** The earlier `dashboard/app.py` used `st.plotly_chart(..., width="stretch")`, which does not work on the installed Streamlit `1.48.1`. It was changed to `use_container_width=True`.
- **Boolean conversion (`as_bool()`):** Verified in the current `dashboard/app.py` that `as_bool()` now returns `pd.NA` for missing or unrecognized values instead of silently treating them as `False` (late deliveries).
- **Missing financial values:** Verified in the current `dashboard/app.py` that missing financial values are preserved as NA and trigger a data-quality warning rather than being silently replaced with zero.
- **Hardcoded stats and dates:** The earlier dashboard hardcoded some M4 experiment numbers and date labels. It now reads dates from the orders dataset and loads M4 stats straight from `reports/experiment_*.csv`.
- **Visual clipping caught only in the browser:** The masthead clipping looked like an overflow problem in code, but live browser inspection showed `.block-container` had too little top padding (`21.6px`) and sat behind Streamlit's `60px` header. Testing also caught dark-mode styles bleeding into light inputs and a KPI line break splitting `+₹97.17`.
- **Overstated memo wording tightened:** In `reports/cfo_memo.md`, *"strong service reliability (80.31% on-time)"* was replaced with a factual comparison to daytime (`13.73 pp` higher) because no contractual SLA target exists in the data. *"Destroyed value"* was also softened to *"increased order frequency but reduced contribution margin."*
- **Small discrepancies left documented (source files not changed):**
  - `reports/unit_economics_methodology.md` says `net_revenue = 22% × (GMV − discount − refunded GMV) + delivery fee`, while `cost_sheet.json` and `src/03_unit_economics.py` (matching the processed parquet) calculate `22% × (GMV − discount) + delivery fee`.
  - M4 (`reports/experiment_analysis.md`) displays a frequency lift of **`14.8550%`** (4 decimal places), while M3 Q12 (`sql/12_business_questions.sql`) displays **`14.85%`**. Re-checking the exact ratio `(15,754 / 21,098) / (13,589 / 20,902) − 1` yields **`14.8549978%`**, which correctly rounds to **`14.85%`** at 2 decimal places (DuckDB `ROUND(..., 2)` and Python `round(..., 2)` agree). The apparent `14.86%` comes from rounding the already-rounded `14.8550%` display value a second time.

---

## 5. Data Integrity and Responsible Use

- **Source data and analytical logic protected:** Raw datasets, processed datasets, M1–M4 analytical scripts, and SQL analysis were kept unchanged during the M5 dashboard redesign and M6–M7 documentation work. Dashboard and presentation files were modified where required.
- **No made-up projections:** Proposed ideas like store consolidation or minimum-order thresholds are clearly labeled as hypotheses to test next, with no invented savings estimates.
- **Honest reporting of non-results:** Non-significant results (conversion `p = 0.3773`, conditional AOV `p = 0.7291`) and Week 8 novelty decay (IRR `0.9997`, `p = 0.9940`) are reported clearly. Pooled M4 inference stays separate from City-filtered descriptive views.
- **Known UI limitations disclosed:** Remaining minor display issues—such as the `768px` layout when the sidebar is forced open and horizontal scrolling on the rightmost columns of the 10-column ITT table—were noted rather than hidden.

---

## 6. What I Learned

Working on this project taught me that AI is very helpful for speeding up code, cleanup, and writing, but AI-generated code and analysis always need to be checked against the actual data. In a real business problem, small mistakes—like a wrong timezone rule, a duplicate order, a broken denominator, or a silent `fillna(0)`—can change the final answer completely.

Checking important numbers directly against the source datasets and audit reports gave me much more confidence in the results, especially for the fixed store-night costs and the free-delivery experiment. I also learned that business recommendations are much easier to trust when they clearly separate what the data actually proves, where there is statistical uncertainty, and what is still just an idea that needs to be tested.
