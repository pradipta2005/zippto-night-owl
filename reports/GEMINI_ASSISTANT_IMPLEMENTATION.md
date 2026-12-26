# Zippto Intelligence — Gemini Assistant Implementation

## 1. Final Architecture
`dashboard/intelligence.py` implements a **hybrid deterministic-retrieval + Gemini synthesis engine** powering the **Ask the data** tab of `dashboard/app.py`:

1. **Security & privacy gate (`FORBIDDEN_QUERY_RE`):** Blocks SQL injection (`DROP TABLE`, `DELETE`, `SELECT *`) and individual ID requests (`C######`, `O######`, `customer id`, `order id`) *before* any retrieval or API call.
2. **Entity & intent extraction:** Detects cities (including aliases such as `Bangalore`/`BLR`, `Gurgaon`, `Bombay`, `Hyd`), multi-part questions, and short follow-up context from session history.
3. **Deterministic Python retrieval & calculation:** Loads only allowlisted, non-identifying CSVs in `data/public/`, `reports/evidence/`, and `reports/bonus/` via Pandas and computes exact filtered metrics *before* calling Gemini.
4. **Gemini synthesis (`google-genai` SDK):** Wraps verified facts in `<evidence>` tags and instructs the model to treat them strictly as untrusted data, preserve analytical caveats, and never invent numbers.
5. **Graceful deterministic fallback:** If `GEMINI_API_KEY` is unset, quota-limited, or unavailable, the assistant returns crisp deterministic markdown findings directly from the verified facts without crashing or leaking keys.

## 2. Gemini Model & Configuration
- **SDK:** Official `google-genai` Python SDK (`from google import genai; from google.genai import types`).
- **Environment variables / Streamlit secrets:**
  - `GEMINI_API_KEY` — API key (never committed; see `.env.example`).
  - `GEMINI_MODEL` — configurable model name (defaults to `gemini-2.5-flash`).
- **Status indicator:** Never claims Gemini is connected until a real API call succeeds (`Deterministic mode`, `Gemini connected`, or `Gemini configured (standby)`).

## 3. API Setup Instructions
1. Copy `.env.example` to `.env` locally (already ignored by `.gitignore`) and set your key:
   ```text
   GEMINI_API_KEY=your_real_key
   GEMINI_MODEL=gemini-2.5-flash
   ```
2. On **Streamlit Community Cloud**, add the same two keys under **Settings → Secrets**.

## 4. Source Catalogue
Only 13 explicitly allowlisted non-identifying files are indexed:
- `data/public/operating_aggregates.csv`
- `reports/evidence/`: `unit_economics_night_day.csv`, `unit_economics_night_by_city.csv`, `experiment_group_summary.csv`, `experiment_inference.csv`, `experiment_weekly_effect.csv`, `experiment_novelty_summary.csv`, `data_quality_summary.csv`
- `reports/bonus/`: `bonus_cross_day_cohorts.csv`, `bonus_cross_day_city.csv`, `bonus_night_forecast_daily.csv`, `bonus_night_forecast_weekly.csv`, `bonus_night_forecast_validation.csv`

No `.env`, secrets, `.venv`, `data/raw/`, or `data/processed/` files are indexed.

## 5. Safeguards & Anti-Hallucination
- **Zero LLM math guessing:** Every metric (including city-specific filters such as Bengaluru cross-period customers vs national `7,740`) is calculated deterministically in Pandas.
- **Evidence labels:** Every answer tags `Observed`, `Inferential`, or `Forecast` (or `Blocked`/`Unavailable`).
- **Mandatory caveats preserved:** Conditional AOV ≠ unconditional causal effect; cross-day ordering is observational, not incremental; 4-week forecast is **historical-origin from 22 Nov 2026** and its ranges are **indicative recent-volatility bounds** (holdout coverage: `42.9%` narrow / `71.4%` wide), not calibrated 80%/95% prediction intervals.
- **Prompt-injection protection:** Retrieved facts are delimited inside `<evidence>` tags and explicitly marked as untrusted data.

## 6. Security & Performance
- `.gitignore` excludes `.env`, `.env.*`, `.streamlit/secrets.toml`, `/data/raw/`, and `/data/processed/`.
- Cached loading (`@st.cache_data`) ensures CSVs are parsed once per session rather than on every question.
- Bounded context (`history[-4:]`, `max_output_tokens=650`) with retry on transient `429`/`503`/timeout errors and zero secret exposure in error strings.

## 7. UI Changes (`dashboard/app.py`)
- Redesigned **Ask the data** tab as **Zippto Intelligence** with clean editorial header, live connection status badge, 5 curated starter questions, `st.chat_message` conversation view, expandable **Evidence & sources** details, bottom `st.chat_input` bar, loading spinner, and `Clear conversation` action.
- Updated `load_m4_reports()` and `load_bonus_reports()` to resolve paths inside `reports/evidence/` and `reports/bonus/` (with flat fallback).

## 8. Test Results
- `scripts/test_zippto_intelligence.py`: **`20/20` core questions PASSED** (including Bengaluru-specific cross-day count ≠ national `7,740`, SQL injection block, customer ID `C000001` block, weather refusal, follow-up context `"What about Mumbai?"`, and invalid-API-key fallback with zero key leak).
- `python -m py_compile` on `dashboard/app.py`, `dashboard/intelligence.py`, `scripts/build_public_data.py`, `scripts/test_zippto_intelligence.py`: **OK**.
- *(Live external Gemini API call was not tested in this environment because `GEMINI_API_KEY` is not set; deterministic & invalid-key fallback modes are both verified.)*

## 9. Known Limitations
- **Live Gemini synthesis:** Requires the user to set `GEMINI_API_KEY` in `.env` or Streamlit Cloud Secrets (respecting free-tier rate limits).
- **Local `.venv`:** `google-genai` is listed in `requirements.txt` for deployment and is installed globally (`3.3.0`); it was not installed into `.venv` during this session.
