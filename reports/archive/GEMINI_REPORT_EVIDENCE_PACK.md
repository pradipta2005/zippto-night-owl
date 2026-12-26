# Zippto Night Owl — Gemini Report Evidence Pack

**Purpose:** Copy-ready, verified factual source pack for editing the final Business Analysis Report. Every number is traceable to freshly executed scripts/queries run on 26 December 2026 in `.venv` (`Python 3.11.4`, `pandas 3.1.2`, `numpy 2.4.6`, `duckdb 2.0.1`, `scipy 1.17.1`, `statsmodels 0.15.0`, `pyarrow 26.0.1`).  
**Note:** No DOCX, PDF, source scripts, SQL, or datasets were modified when creating this pack.

---

## 1. Project & Assignment Context

- **Source brief:** `data/raw/questions.md`, `data/raw/README.md` (India AI Open, Round 2 — Data Analyst Build, dataset v1.1).
- **Night definition:** Orders placed between `00:00` and `03:59` IST (hours `0–3`). All other hours are classified as Day.
- **Since-launch window:** `28 September 2026, 00:00 IST` through `22 November 2026, 23:59:33 IST` (`8 weeks` / `56 days`; Night delivery launched Week 9 of the 16-week dataset).
- **Cleaned order population:** Delivered orders only (`status = DELIVERED`), duplicates removed, test orders removed, city spellings standardized, timestamps in IST.
- **Full 16-week cleaned delivered orders:** `316,981`
- **Post-launch 8-week delivered orders:** `173,726` (`29,343` night, `144,383` day)
- **Cities:** Bengaluru, Gurugram, Hyderabad, Mumbai.
- **Experiment population:** `42,000` assigned customers (`21,098` `free_delivery`, `20,902` `control`).

---

## 2. Exact 12 Business Questions & Verified Answers

*Question wording verbatim from `data/raw/questions.md`.*

| Q# | Exact Question Wording | Verified Answer | Source | Status |
|---|---|---|---|---|
| Q1 | How many **delivered orders** are there after cleaning (all 16 weeks)? | **`316,981`** *(post-launch 8-week subset: `173,726`)* | `reports/12_business_answers.csv`; `sql/12_business_questions.sql` | PASS |
| Q2 | What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities. | 1. **Bengaluru:** `₹32,123,771.74` (`58,749` orders)<br>2. **Mumbai:** `₹29,164,027.49` (`53,326` orders)<br>3. **Gurugram:** `₹17,017,372.66` (`31,009` orders)<br>4. **Hyderabad:** `₹16,815,852.52` (`30,642` orders) | `reports/12_business_answers.csv`; DuckDB SQL | PASS |
| Q3 | What **share of orders** since launch are night orders (%)? | **`16.89%`** (`29,343` of `173,726`) | `reports/12_business_answers.csv` | PASS |
| Q4 | What is the **average order value** (GMV) of night orders and of day orders since launch? | **Night:** `₹475.08` (`₹13,940,154.26` GMV)<br>**Day:** `₹575.30` (`₹83,063,651.18` GMV) | `reports/12_business_answers.csv` | PASS |
| Q5 | What is the **on-time %** (delivered within the promised minutes) for night and for day orders since launch? | **Night:** `80.31%` (`23,566 / 29,343`)<br>**Day:** `66.58%` (`96,136 / 144,383`) | `reports/12_business_answers.csv` | PASS |
| Q6 | What is the **contribution margin per order** for night and for day orders since launch? | **Night:** `−₹21.52/order` (`−₹631,513.43` total)<br>**Day:** `+₹97.17/order` (`+₹14,030,313.76` total) | `reports/unit_economics_night_day.csv`; Q6 SQL | PASS |
| Q7 | Which **city** has the most negative contribution margin per night order? | **Hyderabad:** `−₹52.14/order` (`5,061` orders; `−₹263,896.17` total) | `reports/unit_economics_night_by_city.csv`; Q7 SQL | PASS |
| Q8 | What is the **night repeat rate**: of customers with at least one night order since launch, what % placed 2 or more? | **`85.72%`** (`7,687` of `8,968` night customers) | `reports/12_business_answers.csv` | PASS |
| Q9 | What is the **refund rate** (refunded GMV as % of GMV) for night and for day orders since launch? | **Night:** `2.72%` (`₹378,998.28 / ₹13,940,154.26`)<br>**Day:** `1.81%` (`₹1,503,782.75 / ₹83,063,651.18`) | `reports/12_business_answers.csv` | PASS |
| Q10 | How many **duplicate order rows** did you remove? | **`3,702`** *(includes `1,133` exact duplicates; do not add)* | `reports/data_quality_summary.csv`; Q10 SQL | PASS |
| Q11 | How many **raw rows** have timestamps stamped in UTC? | **`102,224`** (`legacy_pos`; `238,025` `app` rows treated as IST) | `reports/timezone_audit.csv`; Q11 SQL | PASS |
| Q12 | Experiment: how many **night orders per assigned user** did the free-delivery group and the control group place since launch, and what is the % lift? | **Control:** `0.6501` (`13,589 / 20,902`)<br>**Free delivery:** `0.7467` (`15,754 / 21,098`)<br>**Lift:** **`+14.85%`** direct 2 d.p. (`14.854998%` unrounded; `14.8550%` 4 d.p. in M4) | `sql/12_business_questions.sql`; `reports/experiment_inference.csv` | PASS *(rounding note)* |

---

## 3. M1 — Data Quality Reconciliation

*Sources: `src/01_data_audit.py`, `src/02_m1_evidence.py`, `reports/data_quality_summary.csv`, `reports/m1_data_quality_issue_register.csv`, `reports/status_reconciliation.csv`, `reports/refund_reconciliation.csv`, `reports/timezone_audit.csv`, `reports/missing_values_audit.csv`.*

- **Deduplication code verified (`src/01_data_audit.py` lines 119–130):** `_source_priority` maps `{"app": 0, "legacy_pos": 1}`, sorts by `["order_id", "_source_priority", "_raw_row_number"]`, and runs `.drop_duplicates("order_id", keep="first")`. Thus `app` is strictly preferred over `legacy_pos`.
- **Duplicate counts:** Raw rows = `340,249`; unique raw `order_id`s = `336,547`; duplicate order rows removed = **`3,702`**; exact duplicate rows = **`1,133`** *(subset of the `3,702` duplicate rows — do NOT add them together)*.
- **Test orders:** `917` raw test rows; **`900` unique test orders** removed *after* deduplication.
- **Timezone conversion:** `102,224` `legacy_pos` UTC rows converted to IST (`+5h 30m`); `238,025` `app` rows treated as IST; `0` parsing failures; `0` timezone-source mismatches.
- **City standardization:** `13` raw city labels across `101,201` rows mapped to `4` canonical cities via `stores.csv` (`0` missing matches).
- **Refunds:** `10,128` raw negative refund rows (`₹3,414,789.14`) → **`10,005`** after deduplication/test removal (`₹3,374,553.45`), all linked via `-R` suffix (`0` unmatched).
- **Status reconciliation:**
  - Raw: `DELIVERED 321,328` | `REFUNDED 10,128` | `CANCELLED 8,793`
  - After dedup: `DELIVERED 317,851` | `REFUNDED 10,005` | `CANCELLED 8,691`
  - After test removal: `DELIVERED 316,981` | `REFUNDED 10,005` | `CANCELLED 8,661`
- **Missing values (Delivered set, `316,981` rows):** `0` missing values in all ID, timestamp, financial, and SLA columns. Only `promo_code` has nulls (`259,991` rows, `82.02%`).

---

## 4. M2 — Unit Economics Definitions & Verified Formulas

*Sources: `data/raw/cost_sheet.json`, `data/raw/cost_rider_by_hour.csv`, `src/03_unit_economics.py`, `data/processed/orders_since_launch_economics.parquet`.*

- **Gross GMV:** `gmv` before discounts and refunds.
- **Net GMV:** `gmv − refund_gmv` *(max abs error vs parquet: `0.0000000000`)*.
- **Net Revenue:** `0.22 × (gmv − discount) + delivery_fee` *(max abs error vs parquet: `0.0000000000`)*. *(Note: `reports/unit_economics_methodology.md` has a stale prose line subtracting `refunded GMV`; actual code and `cost_sheet.json` do NOT subtract it.)*
- **Rider cost:** `₹58.00` (`00–03`), `₹42.00` (`04–05`, `22–23`), `₹34.00` (`06–21`).
- **Packaging cost:** `₹7.00` per delivered order.
- **Variable CM:** `net_revenue − rider_cost − packaging_cost`.
- **Night-store fixed cost:** `₹2,300.00` per night-enabled store per night across the complete store × date grid (`16` stores × `56` nights = `896` store-nights; `4` stores / `224` store-nights / `₹515,200` per city; **`0` zero-order store-nights**; total = **`₹2,060,800.00`**).
- **Fully loaded CM:** `variable_cm − night_store_cost` *(max abs error vs parquet: `0.0000000000`)*.
- **Refund rate:** `SUM(refund_gmv) ÷ SUM(gmv)`.

---

## 5. Night vs Day Unit Economics (`reports/unit_economics_night_day.csv`)

| Metric | Night (`00:00–03:59`) | Day (all other hours) | Difference (Night − Day) |
|---|---:|---:|---:|
| Orders | `29,343` (`16.89%`) | `144,383` (`83.11%`) | — |
| Gross GMV | `₹13,940,154.26` | `₹83,063,651.18` | — |
| Refunds | `₹378,998.28` (`2.72%`) | `₹1,503,782.75` (`1.81%`) | `+0.91 pp` |
| Discounts | `₹318,078.94` | `₹1,693,106.82` | — |
| Net revenue | `₹3,336,581.57` (`₹113.71/order`) | `₹20,067,264.76` (`₹138.99/order`) | `−₹25.28/order` |
| Rider cost | `₹1,701,894.00` (`₹58.00/order`) | `₹5,026,270.00` (`₹34.81/order`) | `+₹23.19/order` |
| Packaging cost | `₹205,401.00` (`₹7.00/order`) | `₹1,010,681.00` (`₹7.00/order`) | `₹0.00/order` |
| Variable CM | `+₹1,429,286.57` (`+₹48.71/order`) | `+₹14,030,313.76` (`+₹97.17/order`) | `−₹48.46/order` |
| Fixed night-store cost | `₹2,060,800.00` (`₹70.23/order`) | `₹0.00` (`₹0.00/order`) | `+₹70.23/order` |
| **Fully loaded CM** | **`−₹631,513.43` (`−₹21.52/order`)** | **`+₹14,030,313.76` (`+₹97.17/order`)** | **`−₹118.69/order`** |

---

## 6. City-Wise Night Economics (`reports/unit_economics_night_by_city.csv`)

| City | Night Orders | Gross GMV (₹) | Refunds (₹) | Net Revenue (₹) | Rider Cost (₹) | Packaging (₹) | Store Cost (₹) | Total Night CM (₹) | CM / Order (₹) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hyderabad | 5,061 | 2,420,228.80 | 58,201.10 | 580,268.83 | 293,538.00 | 35,427.00 | 515,200.00 | −263,896.17 | **−52.14** |
| Gurugram | 5,239 | 2,469,618.56 | 67,463.41 | 590,355.05 | 303,862.00 | 36,673.00 | 515,200.00 | −265,379.95 | **−50.65** |
| Mumbai | 8,973 | 4,243,680.65 | 119,528.61 | 1,014,023.42 | 520,434.00 | 62,811.00 | 515,200.00 | −84,421.58 | **−9.41** |
| Bengaluru | 10,070 | 4,806,626.25 | 133,805.16 | 1,151,934.28 | 584,060.00 | 70,490.00 | 515,200.00 | −17,815.72 | **−1.77** |

*Hyderabad + Gurugram = `−₹529,276.13` (`83.8%` of total night loss) on `10,300` orders (`35.1%` of night orders).*

### City × Hour-Band Summary (`reports/unit_economics_by_city_hour.csv`)

| City | Hour Band | Orders | Net Revenue (₹) | Total CM (₹) | CM / Order (₹) |
|---|---|---:|---:|---:|---:|
| Bengaluru | 00–03 Night | 10,070 | 1,151,934.28 | −17,815.72 | −1.77 |
| Bengaluru | 06–21 Day | 43,722 | 6,073,257.10 | +4,280,655.10 | +97.91 |
| Bengaluru | 22–23 Late | 4,957 | 683,333.26 | +440,440.26 | +88.85 |
| Gurugram | 00–03 Night | 5,239 | 590,355.05 | −265,379.95 | −50.65 |
| Gurugram | 06–21 Day | 23,159 | 3,229,644.89 | +2,280,125.89 | +98.46 |
| Gurugram | 22–23 Late | 2,611 | 363,615.23 | +235,676.23 | +90.26 |
| Hyderabad | 00–03 Night | 5,061 | 580,268.83 | −263,896.17 | −52.14 |
| Hyderabad | 06–21 Day | 23,025 | 3,195,334.39 | +2,251,309.39 | +97.78 |
| Hyderabad | 22–23 Late | 2,556 | 358,783.62 | +233,539.62 | +91.37 |
| Mumbai | 00–03 Night | 8,973 | 1,014,023.42 | −84,421.58 | −9.41 |
| Mumbai | 06–21 Day | 39,821 | 5,531,511.87 | +3,898,850.87 | +97.91 |
| Mumbai | 22–23 Late | 4,532 | 631,784.40 | +409,716.40 | +90.41 |

---

## 7. City-Wise Net GMV (`reports/12_business_answers.csv`, Q2)

| Rank | City | Orders | Gross GMV (₹) | Refunded GMV (₹) | Net GMV (₹) |
|---|---|---:|---:|---:|---:|
| 1 | Bengaluru | 58,749 | 32,768,928.70 | 645,156.96 | **32,123,771.74** |
| 2 | Mumbai | 53,326 | 29,750,190.00 | 586,162.51 | **29,164,027.49** |
| 3 | Gurugram | 31,009 | 17,351,666.92 | 334,294.26 | **17,017,372.66** |
| 4 | Hyderabad | 30,642 | 17,133,019.82 | 317,167.30 | **16,815,852.52** |

*Arithmetic check (`gross_gmv − refunded_gmv − net_gmv`): max diff = `0.0`.*

---

## 8. M4 — Experiment Design & Statistical Inference

*Sources: `src/05_experiment_analysis.py`, `reports/experiment_group_summary.csv`, `reports/experiment_inference.csv`, `reports/experiment_randomization_checks.csv`, `reports/experiment_preperiod_balance.csv`.*

- **Design:** 8-week ITT experiment (`28 Sep – 22 Nov 2026`, Night `00:00–03:59 IST`). Zero-order customers retained in all ITT denominators.
- **Sample sizes:** Free delivery = `21,098` (`4,542` buyers, `15,754` orders, `₹0.00` delivery fee/order); Control = `20,902` (`4,426` buyers, `13,589` orders, `₹25.00` delivery fee/order). Total = `42,000`.
- **Randomisation checks:** 50:50 sample ratio `p = 0.338879`; City balance `p = 0.492489`; Pre-period orders `p = 0.825681` (`SMD −0.002149`); Pre-period GMV `p = 0.533723` (`SMD −0.006074`). No imbalance detected.

| Outcome | Free Delivery | Control | Difference | 95% CI | p-value | Test / Status |
|---|---:|---:|---:|---|---:|---|
| Night orders / assigned user | `0.746706` | `0.650129` | **`+0.096577`** (`+14.854998%`*) | `+0.065352 to +0.126602` | `1.660975e-10` | Welch t / bootstrap CI — **Significant** |
| Night conversion | `21.5281%` | `21.1750%` | `+0.3531 pp` | `−0.4308 to +1.1368 pp` | `0.377279` | Two-proportion z-test — **Not sig.** |
| AOV *(conditional on buyers)* | `₹475.54` | `₹474.54` | `+₹0.99` | `−₹4.08 to +₹6.00` | `0.729135` | Permutation / cluster CI — **Not sig.; descriptive** |
| **Variable CM / assigned user** | **`₹27.82`** | **`₹40.30`** | **`−₹12.48`** | `−₹14.14 to −₹10.69` | `5.502784e-48` | Welch t / bootstrap CI — **Sig. decline** |
| **Fully loaded CM / assigned user** | **`−₹24.58`** | **`−₹5.41`** | **`−₹19.17`** | `−₹20.56 to −₹17.84` | `4.880993e-174` | Welch t / bootstrap CI — **Sig. decline** |

*\*Exact unrounded lift is `14.8549978189%`: rounds directly to `14.85%` at 2 d.p. (Q12 SQL), displayed as `14.8550%` at 4 d.p. in M4.*

---

## 9. Weekly Experiment Results (`reports/experiment_weekly_effect.csv`)

| Week | Free Del. Orders | Control Orders | Free Del. / User | Control / User | Observed Lift (%) |
|---|---:|---:|---:|---:|---:|
| 1 | 2,287 | 1,659 | 0.108399 | 0.079370 | `+36.57%` |
| 2 | 2,117 | 1,649 | 0.100341 | 0.078892 | `+27.19%` |
| 3 | 2,012 | 1,779 | 0.095364 | 0.085111 | `+12.05%` |
| 4 | 1,908 | 1,652 | 0.090435 | 0.079035 | `+14.42%` |
| 5 | 1,863 | 1,675 | 0.088302 | 0.080136 | `+10.19%` |
| 6 | 1,934 | 1,703 | 0.091667 | 0.081475 | `+12.51%` |
| 7 | 1,856 | 1,711 | 0.087970 | 0.081858 | `+7.47%` |
| 8 | 1,777 | 1,761 | 0.084226 | 0.084250 | `−0.03%` |
| **Sum / Total** | **`15,754`** | **`13,589`** | **`0.746706`** | **`0.650129`** | **`+14.85%`** |

*Sums match `experiment_group_summary.csv` (`15,754` and `13,589`) **exactly**.*

### Poisson Novelty Model (`reports/experiment_novelty_summary.csv`)
- **Week 1 treatment vs control IRR:** `1.365735` (`95% CI: 1.269652 to 1.469089`, `p = 5.546783e-17`)
- **Week 8 treatment vs control IRR:** `0.999711` (`95% CI: 0.927756 to 1.077248`, `p = 0.993956`)
- **Week 8 vs Week 1 interaction ratio:** `0.731995` (`95% CI: 0.668368 to 0.801680`, `p = 1.763655e-11`)

---

## 10. Dashboard & Repository Facts

*Sources: `README.md`, `dashboard/app.py`, `scripts/build_public_data.py`, `requirements.txt`, `requirements-analysis.txt`, `.streamlit/config.toml`.*

- **Live dashboard URL (recorded in `README.md`, not externally fetched in this audit):** `https://zippto-night-owl-j8kknfcjiipqcev2mjf8yd.streamlit.app/`
- **Public repo URL (recorded in draft report, not externally verified in this audit):** `https://github.com/pradipta2005/zippto-night-owl`
- **Hosting platform:** Streamlit Community Cloud; entrypoint `dashboard/app.py`.
- **Dashboard tabs:** `Overview`, `Experiment readout`, `Order explorer (demo)`.
- **Sidebar filters:** `City`, `Hour band`, `Week`, `Experiment group` + `Reset filters`.
- **Public data layer (`data/public/`):** Strictly aggregated non-identifying CSVs + `metadata.json` (`min cell size = 10`, `min night cell = 23`, `0` real IDs) + `demo_orders_synthetic.csv` (`250` fabricated `DEMO-*` rows). Order Explorer displays synthetic data only, with CSV export.
- **Dependency files:** `requirements.txt` (`streamlit==1.69.0`, `pandas==3.1.2`, `numpy==2.4.6`, `plotly==7.3.0`, `pyarrow==26.0.1`); `requirements-analysis.txt` adds `duckdb==2.0.1`, `scipy==1.17.1`, `statsmodels==0.15.0`.

---

## 11. M7 — AI Judgment Facts (`reports/ai_judgment_notes.md`)

- **AI-assisted tasks verified from session:** Dashboard audit/redesign (`dashboard/app.py`, `.streamlit/config.toml`), CFO memo drafting (`reports/cfo_memo.md`), public data layer (`scripts/build_public_data.py`), and documentation structuring. Original M1–M4 prompts/chat logs were not retained in the repository.
- **Key errors caught & fixed:** Streamlit `width="stretch"` mismatch → `use_container_width=True`; `as_bool()` silent `False` coercion → `pd.NA`; silent financial `.fillna(0)` → preserved NA + warning; masthead clipping diagnosed via DOM measurement (`padding-top: 1.35rem` under `60px` `stHeader`); dark-mode theme bleed → `.streamlit/config.toml`; KPI `+₹97.17` wrap → `pair_metric_card()`; CFO memo phrasing tightened (*"strong service reliability"* removed; *"destroyed value"* → *"increased order frequency but reduced contribution margin"*).
- **Source protection:** Raw datasets, processed datasets, M1–M4 scripts, and SQL kept unchanged during M5–M7; public repo excludes `data/raw/` and `data/processed/`.

---

## 12. Recommended Copy-Ready Wording for Limitations

- **On-time delivery:** *"Night orders achieved an 80.31% on-time delivery rate, 13.73 percentage points higher than daytime (66.58%). No contractual SLA target is provided in the dataset."*
- **Conditional AOV:** *"AOV is calculated among customers who placed night orders and is descriptive; it must not be interpreted as an unconditional causal effect."*
- **Q12 lift rounding:** *"Exact unrounded frequency lift is `14.854998%`, which rounds directly to `+14.85%` at 2 decimal places (M3 Q12 SQL) and is displayed as `14.8550%` at 4 decimal places in M4."*
- **Experiment commercial takeaway:** *"The blanket free-delivery experiment increased order frequency (`+14.85%`) but reduced contribution margin (`−₹12.48/user` variable CM; `−₹19.17/user` fully loaded CM), and the Week 8 lift faded to `−0.03%`."*
