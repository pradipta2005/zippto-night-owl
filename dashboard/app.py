from __future__ import annotations

import html
import re
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except ImportError:
    pass

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st


# -----------------------------------------------------------------------------
# Page setup & constants
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Zippto | Night Owl",
    page_icon="◒",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parents[1]
import json
PUBLIC_DIR = ROOT / "data" / "public"
OP_AGG_PATH = PUBLIC_DIR / "operating_aggregates.csv"
REPEAT_PATH = PUBLIC_DIR / "repeat_buyer_summary.csv"
EXP_CITY_PATH = PUBLIC_DIR / "experiment_city_summary.csv"
EXP_WEEK_PATH = PUBLIC_DIR / "experiment_city_week.csv"
META_PATH = PUBLIC_DIR / "metadata.json"
DEMO_ORDERS_PATH = PUBLIC_DIR / "demo_orders_synthetic.csv"
REPORTS_DIR = ROOT / "reports"

LAUNCH_DATE = pd.Timestamp("2026-09-28")

# Palette — warm editorial foundation
PAPER = "#F5F4EF"
SURFACE = "#FFFFFF"
SIDEBAR_BG = "#EEEDE7"
INK = "#1F2A27"
MUTED = "#6C756F"
SUBTLE = "#858C86"
LINE = "#E2E0D7"
NIGHT = "#C96F4C"
NIGHT_DEEP = "#A95232"
DAY = "#5E8070"
DAY_DEEP = "#3D6954"
EARLY = "#B4A17D"
LATE = "#969A93"
CONTROL = "#64748B"
TREATMENT = "#C96F4C"

BAND_ORDER = ["Night (00–03)", "Early (04–05)", "Day (06–21)", "Late (22–23)", "Unknown"]
BAND_COLORS = {
    "Night (00–03)": NIGHT,
    "Early (04–05)": EARLY,
    "Day (06–21)": DAY,
    "Late (22–23)": LATE,
    "Unknown": "#B8BBB5",
}


# -----------------------------------------------------------------------------
# Visual system — restrained, editorial, high-contrast
# -----------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

  :root {
    --paper: #F5F4EF;
    --surface: #FFFFFF;
    --sidebar: #EEEDE7;
    --ink: #1F2A27;
    --muted: #6C756F;
    --subtle: #858C86;
    --line: #E2E0D7;
    --accent: #C96F4C;
    --accent-deep: #A95232;
    --green: #5E8070;
    --green-deep: #3D6954;
  }

  html, body, [class*="css"] {
    font-family: 'DM Sans', 'Segoe UI', system-ui, sans-serif;
    color: var(--ink);
  }

  [data-testid="stAppViewContainer"] {
    background: var(--paper);
  }

  [data-testid="stHeader"] {
    background: var(--paper);
    border-bottom: 1px solid rgba(226, 224, 215, 0.55);
  }

  [data-testid="stSidebar"] {
    background: var(--sidebar);
    border-right: 1px solid var(--line);
  }

  [data-testid="stSidebar"] > div:first-child {
    padding-top: 1.25rem;
  }

  /* Ensure light-editorial inputs & selects everywhere regardless of OS dark mode */
  [data-baseweb="select"] > div,
  [data-baseweb="input"] > div,
  [data-testid="stTextInput"] input {
    background-color: #FFFFFF !important;
    border: 1px solid #D4D1C7 !important;
    border-radius: 8px !important;
    color: var(--ink) !important;
  }

  [data-baseweb="select"] span,
  [data-baseweb="select"] input,
  [data-baseweb="input"] input,
  [data-testid="stTextInput"] input::placeholder {
    color: var(--ink) !important;
  }

  [data-testid="stTextInput"] input::placeholder {
    color: #858C86 !important;
  }

  [data-baseweb="tag"] {
    background-color: #E7E5DC !important;
    color: var(--ink) !important;
    border: 1px solid #D5D2C8 !important;
    border-radius: 5px !important;
  }

  [data-baseweb="tag"] span {
    color: var(--ink) !important;
    font-size: 0.74rem !important;
    font-weight: 600 !important;
  }

  [data-baseweb="tag"] svg,
  [data-baseweb="select"] svg {
    color: #5C6560 !important;
    fill: #5C6560 !important;
  }

  [data-testid="stCaptionContainer"],
  [data-testid="stCaptionContainer"] p {
    color: #545E58 !important;
    font-size: 0.78rem !important;
  }

  /* Keep main content safely below Streamlit's 60px top header bar */
  .block-container {
    max-width: 1480px;
    padding-top: 4.5rem;
    padding-bottom: 2.8rem;
  }

  h1, h2, h3 {
    color: var(--ink);
    font-family: 'Manrope', 'Segoe UI', sans-serif;
    letter-spacing: -0.03em;
  }

  /* Tabs */
  [data-testid="stTabs"] [role="tablist"] {
    gap: 1.25rem;
    border-bottom: 1px solid var(--line);
    margin-bottom: 1rem;
  }

  [data-testid="stTabs"] button {
    font-family: 'Manrope', 'DM Sans', sans-serif;
    font-weight: 700;
    font-size: 0.88rem;
    color: var(--muted);
    padding: 0.55rem 0.1rem;
  }

  [data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--ink);
  }

  [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    background: var(--accent);
    height: 2.5px;
  }

  /* Inputs */
  [data-testid="stSelectbox"] label,
  [data-testid="stMultiSelect"] label,
  [data-testid="stTextInput"] label {
    color: #4B544F;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.01em;
  }

  /* Bordered chart containers */
  [data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface);
    border: 1px solid #E5E3DA;
    border-radius: 10px;
    padding: 1rem 1.05rem 0.75rem;
    box-shadow: 0 1px 4px rgba(31, 42, 39, 0.03);
  }

  /* Dataframes */
  [data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 8px;
    overflow: hidden;
  }

  /* Buttons */
  div.stButton > button,
  div.stDownloadButton > button {
    border-radius: 8px;
    border: 1px solid #D4D1C7;
    background: var(--surface);
    color: var(--ink);
    font-weight: 600;
    font-size: 0.82rem;
    min-height: 2.5rem;
    transition: border-color 0.15s ease, color 0.15s ease, background 0.15s ease;
  }

  div.stButton > button:hover,
  div.stDownloadButton > button:hover {
    border-color: var(--accent);
    color: var(--accent-deep);
    background: #FFFDFB;
  }

  /* Expander */
  [data-testid="stExpander"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 10px;
  }

  [data-testid="stExpander"] summary {
    font-family: 'Manrope', 'DM Sans', sans-serif;
    font-weight: 700;
    font-size: 0.9rem;
    color: var(--ink);
  }

  /* Masthead */
  .masthead {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
    padding: 0 0 1rem 0;
    margin: 0 0 1.4rem 0;
    border-bottom: 1px solid var(--line);
  }

  .brand {
    display: inline-flex;
    align-items: center;
    gap: 0.7rem;
    min-width: 0;
  }

  .brand-mark {
    width: 34px;
    height: 34px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--ink);
    color: #F7F5EE;
    border-radius: 8px;
    font-family: 'Manrope', sans-serif;
    font-size: 1rem;
    font-weight: 800;
    line-height: 1;
    flex-shrink: 0;
  }

  .brand-text {
    font-family: 'Manrope', 'DM Sans', sans-serif;
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: var(--ink);
    line-height: 1.25;
    white-space: nowrap;
  }

  .brand-sep {
    color: #B4B3AA;
    font-weight: 400;
    margin: 0 0.3rem;
  }

  .period-pill {
    display: inline-flex;
    align-items: center;
    padding: 0.42rem 0.85rem;
    border: 1px solid #D8D5CB;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.72);
    color: #545E58;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    line-height: 1.3;
    text-transform: uppercase;
    white-space: nowrap;
  }

  /* Hero */
  .hero {
    background: var(--ink);
    border-radius: 12px;
    padding: 1.75rem 2rem 1.4rem;
    color: #F7F5EE;
    margin-bottom: 1.25rem;
  }

  .eyebrow {
    text-transform: uppercase;
    letter-spacing: 0.13em;
    font-size: 0.66rem;
    color: var(--muted);
    font-weight: 700;
  }

  .hero .eyebrow {
    color: #C9BFB0;
  }

  .hero-title {
    font-family: 'Manrope', 'Segoe UI', sans-serif;
    font-size: clamp(1.6rem, 2.7vw, 2.25rem);
    line-height: 1.16;
    letter-spacing: -0.04em;
    font-weight: 800;
    color: #FBFAF6;
    margin: 0.55rem 0 0.55rem;
  }

  .hero-copy {
    color: #D2D6CF;
    font-size: 0.9rem;
    max-width: 720px;
    line-height: 1.62;
    margin: 0;
  }

  .hero-foot {
    border-top: 1px solid rgba(255, 255, 255, 0.14);
    margin-top: 1.2rem;
    padding-top: 0.8rem;
    color: #B6BFB7;
    font-size: 0.69rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    display: flex;
    justify-content: space-between;
    gap: 0.75rem;
    flex-wrap: wrap;
  }

  /* Section headings */
  .section-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 0.75rem;
    flex-wrap: wrap;
    margin: 0.35rem 0 0.65rem;
  }

  .section-title {
    color: var(--ink);
    font-family: 'Manrope', 'Segoe UI', sans-serif;
    font-weight: 800;
    font-size: 1.04rem;
    letter-spacing: -0.025em;
  }

  .section-note {
    color: var(--muted);
    font-size: 0.73rem;
  }

  /* KPI cards */
  .metric-card {
    background: var(--surface);
    border: 1px solid #E5E3DA;
    border-radius: 10px;
    padding: 0.95rem 1.05rem 0.88rem;
    min-height: 104px;
    box-shadow: 0 1px 4px rgba(31, 42, 39, 0.025);
    margin-bottom: 0.55rem;
  }

  .metric-card.tone-pos {
    border-top: 2.5px solid var(--green);
  }

  .metric-card.tone-neg {
    border-top: 2.5px solid var(--accent);
  }

  .metric-card.tone-neutral {
    border-top: 2.5px solid #D3D1C7;
  }

  .metric-label {
    color: var(--muted);
    font-size: 0.67rem;
    letter-spacing: 0.08em;
    font-weight: 700;
    text-transform: uppercase;
    line-height: 1.3;
  }

  .metric-value {
    color: var(--ink);
    font-family: 'Manrope', 'Segoe UI', sans-serif;
    font-size: 1.38rem;
    font-weight: 800;
    letter-spacing: -0.035em;
    font-variant-numeric: tabular-nums;
    margin-top: 0.38rem;
    line-height: 1.2;
  }

  .metric-value.tone-pos { color: var(--green-deep); }
  .metric-value.tone-neg { color: var(--accent-deep); }

  /* Paired comparison card — keeps sign, currency and value together */
  .pair-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.65rem;
    margin-top: 0.42rem;
    align-items: end;
  }

  .pair-cell {
    min-width: 0;
  }

  .pair-cell + .pair-cell {
    border-left: 1px solid #ECEAE3;
    padding-left: 0.65rem;
  }

  .pair-tag {
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--subtle);
    line-height: 1.2;
    margin-bottom: 0.14rem;
    white-space: nowrap;
  }

  .pair-val {
    font-family: 'Manrope', 'Segoe UI', sans-serif;
    font-size: 1.12rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    font-variant-numeric: tabular-nums;
    line-height: 1.2;
    white-space: nowrap;
    color: var(--ink);
  }

  .pair-val.tone-pos { color: var(--green-deep); }
  .pair-val.tone-neg { color: var(--accent-deep); }

  .num-nowrap {
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }

  .metric-note {
    color: var(--subtle);
    font-size: 0.69rem;
    margin-top: 0.35rem;
    line-height: 1.4;
  }

  /* Compact secondary KPI row */
  .mini-stat {
    background: rgba(255, 255, 255, 0.68);
    border: 1px solid #E5E3DA;
    border-radius: 8px;
    padding: 0.65rem 0.9rem;
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 0.75rem;
    margin: 0.25rem 0 0.7rem;
  }

  .mini-stat-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--muted);
  }

  .mini-stat-value {
    font-family: 'Manrope', sans-serif;
    font-size: 0.98rem;
    font-weight: 800;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
  }

  /* Insight & callout boxes */
  .insight {
    border: 1px solid #E5DDD2;
    background: #FBF8F3;
    border-left: 3.5px solid var(--accent);
    padding: 0.85rem 1.05rem;
    border-radius: 8px;
    margin: 0.5rem 0 0.95rem;
    color: #36403B;
    font-size: 0.84rem;
    line-height: 1.6;
  }

  .insight.neutral {
    border-color: #DCDFD9;
    background: #F7F8F5;
    border-left-color: var(--green);
  }

  .insight strong {
    color: var(--ink);
  }

  .scope-banner {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #515B55;
    background: #EAE8DF;
    border: 1px solid #DCDAD0;
    border-radius: 5px;
    padding: 0.24rem 0.6rem;
    margin-bottom: 0.55rem;
  }

  /* Panel headings */
  .panel-title {
    font-family: 'Manrope', 'Segoe UI', sans-serif;
    color: var(--ink);
    font-weight: 800;
    letter-spacing: -0.02em;
    font-size: 0.96rem;
    margin-bottom: 0.14rem;
  }

  .panel-subtitle {
    color: var(--muted);
    font-size: 0.72rem;
    margin-bottom: 0.65rem;
    line-height: 1.4;
  }

  /* Sidebar */
  .sidebar-brand {
    padding: 0.1rem 0 0.9rem;
    border-bottom: 1px solid #D8D6CC;
    margin-bottom: 0.85rem;
  }

  .sidebar-title {
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
    color: var(--ink);
    font-size: 1.02rem;
    letter-spacing: -0.03em;
  }

  .sidebar-caption {
    color: var(--muted);
    font-size: 0.71rem;
    margin-top: 0.12rem;
  }

  .sidebar-section {
    color: #69726B;
    font-size: 0.65rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.13em;
    margin: 0.9rem 0 0.35rem;
  }

  .footnote {
    color: var(--subtle);
    font-size: 0.7rem;
    line-height: 1.52;
  }

  .footer-bar {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
    border-top: 1px solid var(--line);
    margin-top: 1.9rem;
    padding-top: 0.85rem;
    color: var(--subtle);
    font-size: 0.68rem;
    letter-spacing: 0.03em;
  }

  .chart-takeaway {
    font-size: 0.74rem;
    color: #535D57;
    line-height: 1.5;
    border-top: 1px solid #EFEDE7;
    margin-top: 0.45rem;
    padding-top: 0.55rem;
  }

  .chart-takeaway strong {
    color: var(--ink);
  }

  .mgmt-box {
    background: var(--surface);
    border: 1px solid #DCD9CE;
    border-top: 3px solid var(--ink);
    border-radius: 10px;
    padding: 1.15rem 1.3rem 1.05rem;
    margin: 0.7rem 0 1.1rem;
    box-shadow: 0 2px 6px rgba(31, 42, 39, 0.03);
  }

  .mgmt-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1.1rem;
    margin-top: 0.7rem;
  }

  .mgmt-col-label {
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: var(--accent-deep);
    margin-bottom: 0.28rem;
  }

  .mgmt-col-label.sage {
    color: var(--green-deep);
  }

  .mgmt-col-label.ink {
    color: var(--ink);
  }

  .mgmt-text {
    font-size: 0.81rem;
    color: #36403B;
    line-height: 1.55;
  }

  .active-filters-bar {
    font-size: 0.73rem;
    color: var(--muted);
    background: rgba(255, 255, 255, 0.72);
    border: 1px solid #E2E0D7;
    border-radius: 7px;
    padding: 0.45rem 0.8rem;
    margin-bottom: 0.75rem;
  }

  .active-filters-bar strong {
    color: var(--ink);
  }

  /* Responsive */
  @media (max-width: 1220px) {
    .pair-val {
      font-size: 0.95rem;
    }
    .pair-grid {
      gap: 0.45rem;
    }
    .pair-cell + .pair-cell {
      padding-left: 0.45rem;
    }
  }

  @media (max-width: 960px) {
    .mgmt-grid {
      grid-template-columns: 1fr;
      gap: 0.85rem;
    }
  }

  @media (max-width: 860px) {
    .block-container {
      padding-top: 4.25rem;
      padding-left: 1rem;
      padding-right: 1rem;
    }

    .masthead {
      flex-direction: column;
      align-items: flex-start;
      gap: 0.65rem;
    }

    .period-pill {
      white-space: normal;
      text-align: left;
    }

    .hero {
      padding: 1.25rem 1.2rem 1.1rem;
    }

    .hero-title {
      font-size: 1.55rem;
    }

    .metric-value {
      font-size: 1.22rem;
    }
  }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Pure utility & formatting helpers
# -----------------------------------------------------------------------------
def normalise_columns(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out.columns = [
        re.sub(r"[^a-z0-9]+", "_", str(col).strip().lower()).strip("_")
        for col in out.columns
    ]
    return out


def first_existing(frame: pd.DataFrame, candidates: list[str]) -> str | None:
    for name in candidates:
        if name in frame.columns:
            return name
    return None


def clean_city(value: object) -> str:
    if pd.isna(value):
        return "Unknown"
    raw = str(value).strip()
    mapping = {
        "blr": "Bengaluru",
        "bangalore": "Bengaluru",
        "bengaluru": "Bengaluru",
        "bombay": "Mumbai",
        "mumbai": "Mumbai",
        "gurgaon": "Gurugram",
        "gurugram": "Gurugram",
        "hyd": "Hyderabad",
        "hyderabad": "Hyderabad",
    }
    return mapping.get(raw.lower(), raw.title())


def clean_group(value: object) -> str:
    if pd.isna(value):
        return "Unassigned"
    key = re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")
    if "control" in key:
        return "control"
    if "free" in key or "treat" in key or key in {"test", "variant_b"}:
        return "free_delivery"
    return key or "Unassigned"


def as_bool(series: pd.Series) -> pd.Series:
    """Convert common boolean encodings while preserving missing/unknown as NA."""
    truthy = {"true", "1", "yes", "y", "t", "on_time", "ontime"}
    falsy = {"false", "0", "no", "n", "f", "late", "delayed", "not_on_time"}

    def convert(value: object):
        if pd.isna(value):
            return pd.NA
        if isinstance(value, (bool, np.bool_)):
            return bool(value)
        if isinstance(value, (int, float, np.integer, np.floating)):
            if value == 1:
                return True
            if value == 0:
                return False
            return pd.NA
        token = str(value).strip().lower()
        if token in truthy:
            return True
        if token in falsy:
            return False
        return pd.NA

    return series.map(convert).astype("boolean")


def money(value: float, decimals: int = 0, signed: bool = False) -> str:
    if pd.isna(value):
        return "—"
    if signed:
        sign = "+" if value > 0 else ("−" if value < 0 else "")
        return f"{sign}₹{abs(value):,.{decimals}f}"
    sign = "−" if value < 0 else ""
    return f"{sign}₹{abs(value):,.{decimals}f}"


def money_compact(value: float) -> str:
    if pd.isna(value):
        return "—"
    abs_val = abs(value)
    sign = "−" if value < 0 else ""
    if abs_val >= 10_000_000:
        return f"{sign}₹{abs_val / 10_000_000:.2f} Cr"
    if abs_val >= 1_000_000:
        return f"{sign}₹{abs_val / 1_000_000:.2f}m"
    if abs_val >= 1_000:
        return f"{sign}₹{abs_val / 1_000:.1f}k"
    return f"{sign}₹{abs_val:,.0f}"


def percent(value: float, decimals: int = 1, signed: bool = False) -> str:
    if pd.isna(value):
        return "—"
    if signed:
        sign = "+" if value > 0 else ("−" if value < 0 else "")
        return f"{sign}{abs(value):.{decimals}%}"
    return f"{value:.{decimals}%}"


def fmt_pvalue(value: float) -> str:
    if pd.isna(value):
        return "—"
    if value < 1e-4:
        return f"{value:.2e}"
    return f"{value:.4f}"


def metric_card(
    label: str,
    value: str,
    note: str,
    tone: str = "neutral",
) -> str:
    tone_cls = f"tone-{tone}" if tone in {"pos", "neg", "neutral"} else "tone-neutral"
    val_cls = f" tone-{tone}" if tone in {"pos", "neg"} else ""
    return (
        f'<div class="metric-card {tone_cls}">'
        f'<div class="metric-label">{html.escape(label)}</div>'
        f'<div class="metric-value{val_cls}"><span class="num-nowrap">{html.escape(value)}</span></div>'
        f'<div class="metric-note">{html.escape(note)}</div>'
        "</div>"
    )


def pair_metric_card(
    label: str,
    left_tag: str,
    left_value: str,
    right_tag: str,
    right_value: str,
    note: str,
    tone: str = "neutral",
    left_tone: str = "neutral",
    right_tone: str = "neutral",
) -> str:
    """Render two labeled, non-breaking comparison values inside one KPI card."""
    tone_cls = f"tone-{tone}" if tone in {"pos", "neg", "neutral"} else "tone-neutral"
    l_cls = f" tone-{left_tone}" if left_tone in {"pos", "neg"} else ""
    r_cls = f" tone-{right_tone}" if right_tone in {"pos", "neg"} else ""
    return (
        f'<div class="metric-card {tone_cls}">'
        f'<div class="metric-label">{html.escape(label)}</div>'
        '<div class="pair-grid">'
        '<div class="pair-cell">'
        f'<div class="pair-tag">{html.escape(left_tag)}</div>'
        f'<div class="pair-val{l_cls}">{html.escape(left_value)}</div>'
        '</div>'
        '<div class="pair-cell">'
        f'<div class="pair-tag">{html.escape(right_tag)}</div>'
        f'<div class="pair-val{r_cls}">{html.escape(right_value)}</div>'
        '</div>'
        '</div>'
        f'<div class="metric-note">{html.escape(note)}</div>'
        '</div>'
    )


def mini_stat(label: str, value: str) -> str:
    return (
        '<div class="mini-stat">'
        f'<span class="mini-stat-label">{html.escape(label)}</span>'
        f'<span class="mini-stat-value">{html.escape(value)}</span>'
        "</div>"
    )


def section_header(title: str, note: str = "", margin_top: str = "0.35rem") -> None:
    note_html = f'<div class="section-note">{html.escape(note)}</div>' if note else ""
    st.markdown(
        f'<div class="section-head" style="margin-top:{margin_top}">'
        f'<div class="section-title">{html.escape(title)}</div>'
        f"{note_html}</div>",
        unsafe_allow_html=True,
    )


def panel_heading(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="panel-title">{html.escape(title)}</div>'
        f'<div class="panel-subtitle">{html.escape(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def style_figure(fig: go.Figure, height: int = 330) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, Segoe UI, sans-serif", color=INK, size=11),
        margin=dict(l=8, r=12, t=18, b=8),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=10, color=MUTED),
            title=None,
        ),
        hoverlabel=dict(
            bgcolor=INK,
            bordercolor=INK,
            font=dict(color="#FFFFFF", family="DM Sans, sans-serif", size=11),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=LINE,
        tickfont=dict(color=MUTED, size=10),
        title_font=dict(color=MUTED, size=10),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#ECEAE3",
        zeroline=True,
        zerolinecolor="#BDBBB1",
        zerolinewidth=1,
        tickfont=dict(color=MUTED, size=10),
        title_font=dict(color=MUTED, size=10),
    )
    return fig


# -----------------------------------------------------------------------------
# Data loading, preparation & M4 report ingestion
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading cleaned order data…")
# -----------------------------------------------------------------------------
# Public-safe aggregated data loading (NO data/raw/ or data/processed/ access)
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading public aggregated data…")
def load_public_data() -> tuple[dict[str, pd.DataFrame], dict[str, object]]:
    required = [OP_AGG_PATH, REPEAT_PATH, EXP_CITY_PATH, EXP_WEEK_PATH, META_PATH]
    missing = [p.name for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing public data files in data/public/: "
            + ", ".join(missing)
            + ". Run `python scripts/build_public_data.py` locally to generate them."
        )

    op_agg = pd.read_csv(OP_AGG_PATH)
    op_agg["is_night"] = op_agg["is_night"].astype(bool)
    op_agg["hour"] = op_agg["hour"].astype(int)
    op_agg["week_num"] = op_agg["week_num"].astype(int)

    repeat_df = pd.read_csv(REPEAT_PATH)
    exp_city = pd.read_csv(EXP_CITY_PATH)
    exp_week = pd.read_csv(EXP_WEEK_PATH)
    exp_week["week_num"] = exp_wk_int = exp_week["week_num"].astype(int)

    demo_df = pd.DataFrame()
    if DEMO_ORDERS_PATH.exists():
        demo_df = pd.read_csv(DEMO_ORDERS_PATH)
        if "order_datetime" in demo_df.columns:
            demo_df["order_datetime"] = pd.to_datetime(demo_df["order_datetime"], errors="coerce")

    metadata = json.loads(META_PATH.read_text(encoding="utf-8"))
    return (
        {
            "op_agg": op_agg,
            "repeat": repeat_df,
            "exp_city": exp_city,
            "exp_week": exp_week,
            "demo": demo_df,
        },
        metadata,
    )


def _resolve_report_path(subdir: str, filename: str) -> Path:
    organised = REPORTS_DIR / subdir / filename
    return organised if organised.exists() else (REPORTS_DIR / filename)


@st.cache_data(show_spinner=False)
def load_m4_reports() -> dict[str, pd.DataFrame]:
    """Load precomputed pooled M4 experiment outputs as the single source of truth."""
    files = {
        "group_summary": "experiment_group_summary.csv",
        "inference": "experiment_inference.csv",
        "weekly_effect": "experiment_weekly_effect.csv",
        "novelty_model": "experiment_novelty_model.csv",
        "novelty_summary": "experiment_novelty_summary.csv",
        "randomization": "experiment_randomization_checks.csv",
        "preperiod": "experiment_preperiod_balance.csv",
    }
    loaded: dict[str, pd.DataFrame] = {}
    for key, filename in files.items():
        path = _resolve_report_path("evidence", filename)
        if path.exists():
            frame = pd.read_csv(path)
            if key == "novelty_model" and frame.columns[0].startswith("Unnamed"):
                frame = frame.rename(columns={frame.columns[0]: "term"})
            loaded[key] = frame
        else:
            loaded[key] = pd.DataFrame()
    return loaded


def lookup_repeat_rate(
    repeat_df: pd.DataFrame,
    selected_cities: list[str],
    all_cities: list[str],
    selected_hours: list[str],
    all_hours: list[str],
    selected_weeks: list[str],
    all_weeks: list[str],
    selected_groups: list[str],
    all_groups: list[str],
) -> tuple[float, str]:
    """Return exact precomputed repeat buyer rate only for supported aggregate slices."""
    if repeat_df.empty:
        return np.nan, "Precomputed repeat summary unavailable"

    full_weeks = set(selected_weeks) == set(all_weeks)
    full_groups = set(selected_groups) == set(all_groups)
    if not (full_weeks and full_groups):
        return np.nan, "Unavailable for week/group slice (aggregated public data)"

    city_match: str | None = None
    if set(selected_cities) == set(all_cities):
        city_match = "ALL"
    elif len(selected_cities) == 1:
        city_match = selected_cities[0]

    if city_match is None:
        return np.nan, "Select all cities or a single city for exact repeat rate"

    hour_set = set(selected_hours)
    all_hour_set = set(all_hours)
    day_hour_set = all_hour_set - {"Night (00–03)"}

    if hour_set == all_hour_set:
        period_match = "ALL"
    elif hour_set == {"Night (00–03)"}:
        period_match = "Night"
    elif hour_set == day_hour_set and bool(day_hour_set):
        period_match = "Day"
    else:
        return np.nan, "Unavailable for custom hour-band slice (aggregated public data)"

    row = repeat_df[(repeat_df["city_clean"] == city_match) & (repeat_df["period"] == period_match)]
    if row.empty:
        return np.nan, "Unavailable for current slice"
    r = row.iloc[0]
    return float(r["repeat_rate"]), f"{int(r['repeat_buyers']):,} / {int(r['unique_buyers']):,} buyers"


def reset_filters() -> None:
    st.session_state["filter_city"] = st.session_state["_all_cities"]
    st.session_state["filter_hour"] = st.session_state["_all_hours"]
    st.session_state["filter_week"] = st.session_state["_all_weeks"]
    st.session_state["filter_group"] = st.session_state["_all_groups"]


def chart_takeaway(text_html: str) -> None:
    st.markdown(f'<div class="chart-takeaway">{text_html}</div>', unsafe_allow_html=True)


def safe_div(num: float, den: float) -> float:
    return float(num / den) if den else np.nan


def summarise_agg(frame: pd.DataFrame) -> dict[str, float]:
    """Compute exact weighted metrics from additive public aggregate sums."""
    orders = float(frame["orders"].sum())
    gmv = float(frame["gmv_sum"].sum())
    sla_valid = float(frame["sla_valid_orders"].sum())
    return {
        "orders": orders,
        "gmv": gmv,
        "net_gmv": float(frame["net_gmv_sum"].sum()),
        "net_revenue": float(frame["net_revenue_sum"].sum()),
        "refund_gmv": float(frame["refund_gmv_sum"].sum()),
        "rider_cost": float(frame["rider_cost_sum"].sum()),
        "packaging_cost": float(frame["packaging_cost_sum"].sum()),
        "night_store_cost": float(frame["night_store_cost_sum"].sum()),
        "cm_total": float(frame["contribution_margin_sum"].sum()),
        "aov": safe_div(gmv, orders),
        "cm_order": safe_div(float(frame["contribution_margin_sum"].sum()), orders),
        "net_rev_order": safe_div(float(frame["net_revenue_sum"].sum()), orders),
        "rider_order": safe_div(float(frame["rider_cost_sum"].sum()), orders),
        "pkg_order": safe_div(float(frame["packaging_cost_sum"].sum()), orders),
        "store_order": safe_div(float(frame["night_store_cost_sum"].sum()), orders),
        "refund_rate": safe_div(float(frame["refund_gmv_sum"].sum()), gmv),
        "on_time_rate": safe_div(float(frame["on_time_orders"].sum()), sla_valid),
        "night_share": safe_div(float(frame.loc[frame["is_night"], "orders"].sum()), orders),
    }


# -----------------------------------------------------------------------------
# Tab renderers
# -----------------------------------------------------------------------------
def render_overview(view: pd.DataFrame, hour_options: list[str], m4: dict[str, pd.DataFrame]) -> None:
    night_df = view[view["is_night"]]
    day_df = view[~view["is_night"]]

    # A. Night vs Day diagnostic comparison
    if not night_df.empty and not day_df.empty:
        ns = summarise_agg(night_df)
        ds = summarise_agg(day_df)
        n_cm, d_cm = ns["cm_order"], ds["cm_order"]
        n_aov, d_aov = ns["aov"], ds["aov"]
        n_ref, d_ref = ns["refund_rate"], ds["refund_rate"]
        n_ot, d_ot = ns["on_time_rate"], ds["on_time_rate"]

        section_header(
            "Night vs day economics",
            "Side-by-side comparison within the current filters",
            margin_top="0.1rem",
        )
        nd_cols = st.columns(4, gap="small")
        nd_cards = [
            (
                "Contribution / order",
                "Night", money(n_cm, 2, signed=True), "neg" if pd.notna(n_cm) and n_cm < 0 else "pos",
                "Day", money(d_cm, 2, signed=True), "pos" if pd.notna(d_cm) and d_cm >= 0 else "neg",
                f"Gap: {money(n_cm - d_cm, 2, signed=True)} per order",
                "neg" if pd.notna(n_cm) and n_cm < 0 else "pos",
            ),
            (
                "Average order value",
                "Night", money(n_aov, 2), "neutral",
                "Day", money(d_aov, 2), "neutral",
                f"Night baskets are {money(d_aov - n_aov, 2)} smaller" if pd.notna(d_aov) and pd.notna(n_aov) else "Gross GMV / order",
                "neutral",
            ),
            (
                "Refund rate",
                "Night", percent(n_ref, 2), "neg" if pd.notna(n_ref) and pd.notna(d_ref) and n_ref > d_ref else "neutral",
                "Day", percent(d_ref, 2), "neutral",
                f"+{(n_ref - d_ref) * 100:.2f} pp higher at night" if pd.notna(n_ref) and pd.notna(d_ref) and n_ref > d_ref else "Linked refunds / gross GMV",
                "neg" if pd.notna(n_ref) and pd.notna(d_ref) and n_ref > d_ref else "neutral",
            ),
            (
                "On-time delivery",
                "Night", percent(n_ot, 1), "pos" if pd.notna(n_ot) and pd.notna(d_ot) and n_ot >= d_ot else "neutral",
                "Day", percent(d_ot, 1), "neutral",
                "Night SLA beats daytime" if pd.notna(n_ot) and pd.notna(d_ot) and n_ot >= d_ot else "Delivered within promise",
                "pos" if pd.notna(n_ot) and pd.notna(d_ot) and n_ot >= d_ot else "neutral",
            ),
        ]
        for col, (lbl, l_tag, l_val, l_tone, r_tag, r_val, r_tone, note, tone) in zip(nd_cols, nd_cards):
            with col:
                st.markdown(
                    pair_metric_card(
                        lbl, l_tag, l_val, r_tag, r_val, note,
                        tone=tone, left_tone=l_tone, right_tone=r_tone,
                    ),
                    unsafe_allow_html=True,
                )

    # B. City diverging bar + Cost structure breakdown
    top_left, top_right = st.columns([1.05, 0.95], gap="medium")

    with top_left:
        with st.container(border=True):
            city_metric = st.selectbox(
                "City view",
                ["Night CM / order (diverging)", "CM / order by hour band", "Order volume", "On-time rate"],
                key="city_metric",
            )
            subtitles = {
                "Night CM / order (diverging)": "Fully loaded contribution margin per night order (₹), sorted worst to best",
                "CM / order by hour band": "Average fully loaded contribution per delivered order (₹)",
                "Order volume": "Total cleaned delivered orders by city and hour band",
                "On-time rate": "Share of orders with valid SLA delivered within promised minutes",
            }
            panel_heading("Where does margin break down?", subtitles[city_metric])

            if city_metric == "Night CM / order (diverging)":
                if night_df.empty:
                    st.info("Select Night (00–03) to view night-time city profitability.")
                else:
                    nc = night_df.groupby("city_clean", as_index=False).agg(
                        orders=("orders", "sum"),
                        total_cm=("contribution_margin_sum", "sum"),
                    )
                    nc["cm_order"] = np.where(nc["orders"] > 0, nc["total_cm"] / nc["orders"], np.nan)
                    nc = nc.sort_values("cm_order", ascending=True)
                    fig_nc = go.Figure(
                        go.Bar(
                            y=nc["city_clean"],
                            x=nc["cm_order"],
                            orientation="h",
                            marker_color=[NIGHT if v < 0 else DAY for v in nc["cm_order"]],
                            text=nc["cm_order"].map(lambda v: money(v, 2, signed=True)),
                            textposition="outside",
                            cliponaxis=False,
                            customdata=np.column_stack([nc["orders"], nc["total_cm"]]),
                            hovertemplate=(
                                "<b>%{y}</b><br>Night CM / order: ₹%{x:.2f}<br>"
                                "Night orders: %{customdata[0]:,.0f}<br>"
                                "Total night CM: ₹%{customdata[1]:,.0f}<extra></extra>"
                            ),
                        )
                    )
                    fig_nc.add_vline(x=0, line_color="#7E827B", line_width=1.2)
                    x_min = min(nc["cm_order"].min() * 1.25, -10)
                    x_max = max(nc["cm_order"].max() * 1.25, 8)
                    fig_nc.update_xaxes(title_text="Contribution margin / night order (₹)", tickprefix="₹", range=[x_min, x_max])
                    fig_nc.update_yaxes(showgrid=False, categoryorder="array", categoryarray=nc["city_clean"].tolist())
                    fig_nc.update_layout(showlegend=False)
                    style_figure(fig_nc, 275)
                    st.plotly_chart(fig_nc, use_container_width=True, config={"displayModeBar": False})
                    worst = nc.iloc[0]
                    best = nc.iloc[-1]
                    chart_takeaway(
                        f"<strong>Takeaway:</strong> Every night market in this selection loses money on a fully loaded basis. "
                        f"<strong>{html.escape(worst['city_clean'])}</strong> ({money(worst['cm_order'], 2)}/order across {int(worst['orders']):,} orders) "
                        f"carries the heaviest per-order drag, while <strong>{html.escape(best['city_clean'])}</strong> ({money(best['cm_order'], 2)}/order) is closest to breakeven."
                    )
            else:
                grp = view.groupby(["city_clean", "hour_band"], as_index=False).agg(
                    orders=("orders", "sum"),
                    cm_sum=("contribution_margin_sum", "sum"),
                    on_time_orders=("on_time_orders", "sum"),
                    sla_valid_orders=("sla_valid_orders", "sum"),
                )
                if city_metric == "CM / order by hour band":
                    grp["value"] = np.where(grp["orders"] > 0, grp["cm_sum"] / grp["orders"], np.nan)
                    y_title = "Contribution / order (₹)"
                    hover_tpl = "<b>%{x}</b> · %{fullData.name}<br>CM / order: ₹%{y:.2f}<br>Orders: %{customdata[0]:,.0f}<extra></extra>"
                    custom = ["orders"]
                elif city_metric == "Order volume":
                    grp["value"] = grp["orders"]
                    y_title = "Delivered orders"
                    hover_tpl = "<b>%{x}</b> · %{fullData.name}<br>Orders: %{y:,.0f}<extra></extra>"
                    custom = None
                else:
                    grp = grp[grp["sla_valid_orders"] > 0].copy()
                    grp["value"] = grp["on_time_orders"] / grp["sla_valid_orders"]
                    y_title = "On-time rate"
                    hover_tpl = "<b>%{x}</b> · %{fullData.name}<br>On-time: %{y:.1%}<br>Orders: %{customdata[0]:,.0f}<extra></extra>"
                    custom = ["orders"]

                if grp.empty:
                    st.info("No data matches this comparison.")
                else:
                    city_order = (
                        grp.groupby("city_clean")["value"].sum().sort_values(ascending=False).index.tolist()
                        if city_metric == "Order volume"
                        else sorted(grp["city_clean"].unique().tolist())
                    )
                    fig_city = px.bar(
                        grp,
                        x="city_clean",
                        y="value",
                        color="hour_band",
                        barmode="group",
                        color_discrete_map=BAND_COLORS,
                        category_orders={"hour_band": hour_options, "city_clean": city_order},
                        labels={"city_clean": "", "value": y_title, "hour_band": "Hour band"},
                        custom_data=custom,
                    )
                    fig_city.update_traces(hovertemplate=hover_tpl)
                    if city_metric == "On-time rate":
                        fig_city.update_yaxes(tickformat=".0%", range=[0, 1.06])
                    elif city_metric == "CM / order by hour band":
                        fig_city.update_yaxes(tickprefix="₹")
                        fig_city.add_hline(y=0, line_color="#8C8E87", line_width=1)
                    else:
                        fig_city.update_yaxes(tickformat=",.0f")
                    style_figure(fig_city, 275)
                    st.plotly_chart(fig_city, use_container_width=True, config={"displayModeBar": False})
                    chart_takeaway(
                        "<strong>Takeaway:</strong> Compare city performance within each hour band — daytime orders subsidise after-hours operations across all markets."
                    )

    with top_right:
        with st.container(border=True):
            panel_heading(
                "Why night loses money: unit economics",
                "Average per-order revenue vs cost stack (₹ / delivered order)",
            )
            stack_rows = []
            for label, sub in [("Night (00–03)", night_df), ("Day & Late", day_df)]:
                if sub.empty:
                    continue
                s = summarise_agg(sub)
                stack_rows.append(
                    {
                        "Period": label,
                        "Net revenue": s["net_rev_order"],
                        "Rider cost": -s["rider_order"],
                        "Packaging": -s["pkg_order"],
                        "Night store": -s["store_order"],
                        "CM / order": s["cm_order"],
                    }
                )
            if not stack_rows:
                st.info("No rows available for cost breakdown.")
            else:
                sdf = pd.DataFrame(stack_rows)
                fig_cost = go.Figure()
                for col_name, color in [
                    ("Net revenue", DAY),
                    ("Rider cost", "#C96F4C"),
                    ("Packaging", EARLY),
                    ("Night store", "#6E473B"),
                ]:
                    fig_cost.add_trace(
                        go.Bar(
                            x=sdf["Period"],
                            y=sdf[col_name],
                            name=col_name,
                            marker_color=color,
                            hovertemplate=f"<b>%{{x}}</b><br>{col_name}: ₹%{{y:.2f}}/order<extra></extra>",
                        )
                    )
                fig_cost.add_trace(
                    go.Scatter(
                        x=sdf["Period"],
                        y=sdf["CM / order"],
                        name="Net CM / order",
                        mode="markers+text",
                        marker=dict(size=10, color=INK, symbol="diamond"),
                        text=sdf["CM / order"].map(lambda v: money(v, 2, signed=True)),
                        textposition=["bottom center" if v < 0 else "top center" for v in sdf["CM / order"]],
                        textfont=dict(size=11, color=INK, family="Manrope, sans-serif"),
                        hovertemplate="<b>%{x}</b><br>CM / order: ₹%{y:.2f}<extra></extra>",
                    )
                )
                fig_cost.update_layout(barmode="relative")
                fig_cost.add_hline(y=0, line_color="#7E827B", line_width=1.1)
                fig_cost.update_yaxes(title_text="₹ / delivered order", tickprefix="₹")
                style_figure(fig_cost, 340)
                st.plotly_chart(fig_cost, use_container_width=True, config={"displayModeBar": False})
                if len(stack_rows) == 2:
                    n_r, _ = stack_rows[0], stack_rows[1]
                    chart_takeaway(
                        f"<strong>Takeaway:</strong> Night orders generate <strong>{money(n_r['Net revenue'], 2)}</strong> net revenue vs "
                        f"<strong>{money(abs(n_r['Rider cost']), 2)}</strong> rider cost and <strong>{money(abs(n_r['Night store']), 2)}</strong> "
                        f"allocated fixed store cost — leaving <strong>{money(n_r['CM / order'], 2)}/order</strong>."
                    )

    # C. 24-hour shape & Weekly trend
    mid_left, mid_right = st.columns([1.05, 0.95], gap="medium")

    with mid_left:
        with st.container(border=True):
            panel_heading(
                "The 24-hour demand & margin profile",
                "Delivered orders (bars) vs fully loaded CM / order (line) by IST hour",
            )
            hourly = view.groupby("hour", as_index=False).agg(
                orders=("orders", "sum"),
                cm_sum=("contribution_margin_sum", "sum"),
            )
            hourly["cm_order"] = np.where(hourly["orders"] > 0, hourly["cm_sum"] / hourly["orders"], np.nan)
            hourly = pd.DataFrame({"hour": range(24)}).merge(hourly, on="hour", how="left")
            hourly["orders"] = hourly["orders"].fillna(0)

            bar_colors = [
                NIGHT if 0 <= h <= 3 else EARLY if 4 <= h <= 5 else DAY if 6 <= h <= 21 else LATE
                for h in hourly["hour"]
            ]
            fig_hour = make_subplots(specs=[[{"secondary_y": True}]])
            fig_hour.add_vrect(
                x0=-0.5, x1=3.5,
                fillcolor="rgba(201,111,76,0.08)",
                line_width=0,
                annotation_text="Night",
                annotation_position="top left",
                annotation_font=dict(size=9, color=NIGHT_DEEP),
            )
            fig_hour.add_trace(
                go.Bar(
                    x=hourly["hour"],
                    y=hourly["orders"],
                    name="Orders",
                    marker_color=bar_colors,
                    opacity=0.86,
                    hovertemplate="%{x:02d}:00 IST<br>Orders: %{y:,.0f}<extra></extra>",
                ),
                secondary_y=False,
            )
            fig_hour.add_trace(
                go.Scatter(
                    x=hourly["hour"],
                    y=hourly["cm_order"],
                    name="CM / order",
                    mode="lines+markers",
                    line=dict(color=INK, width=2.1),
                    marker=dict(size=4.5, color=INK),
                    hovertemplate="%{x:02d}:00 IST<br>CM / order: ₹%{y:.2f}<extra></extra>",
                ),
                secondary_y=True,
            )
            fig_hour.update_xaxes(
                tickmode="array",
                tickvals=list(range(0, 24, 3)),
                ticktext=[f"{h:02d}:00" for h in range(0, 24, 3)],
            )
            fig_hour.update_yaxes(title_text="Orders", secondary_y=False, showgrid=True, gridcolor="#ECEAE3")
            fig_hour.update_yaxes(
                title_text="CM / order (₹)",
                secondary_y=True,
                showgrid=False,
                zeroline=True,
                zerolinecolor="#9E9F98",
                tickprefix="₹",
            )
            style_figure(fig_hour, 320)
            st.plotly_chart(fig_hour, use_container_width=True, config={"displayModeBar": False})
            chart_takeaway(
                "<strong>Takeaway:</strong> Profitability flips sharply negative at <strong>00:00–03:59 IST</strong> due to lower order density, ₹58 rider payouts, and fixed night-store overhead."
            )

    with mid_right:
        with st.container(border=True):
            trend_metric = st.selectbox(
                "Weekly metric",
                ["Orders", "Net GMV", "Contribution / order"],
                key="weekly_metric",
            )
            trend_sub = {
                "Orders": "Weekly delivered orders from launch (28 Sep 2026)",
                "Net GMV": "Weekly net GMV after linked refunds (₹)",
                "Contribution / order": "Weekly fully loaded contribution margin per order (₹)",
            }
            panel_heading("Weekly operating trend", trend_sub[trend_metric])

            weekly = view.groupby(["week_num", "week_label"], as_index=False).agg(
                orders=("orders", "sum"),
                net_gmv_sum=("net_gmv_sum", "sum"),
                cm_sum=("contribution_margin_sum", "sum"),
            ).sort_values("week_num")

            if trend_metric == "Orders":
                weekly["value"] = weekly["orders"]
                ytitle, tick, prefix, htpl = (
                    "Delivered orders", ",.0f", "", "<b>%{x}</b><br>Orders: %{y:,.0f}<extra></extra>"
                )
            elif trend_metric == "Net GMV":
                weekly["value"] = weekly["net_gmv_sum"]
                ytitle, tick, prefix, htpl = (
                    "Net GMV (₹)", ",.0f", "₹", "<b>%{x}</b><br>Net GMV: ₹%{y:,.0f}<extra></extra>"
                )
            else:
                weekly["value"] = np.where(weekly["orders"] > 0, weekly["cm_sum"] / weekly["orders"], np.nan)
                ytitle, tick, prefix, htpl = (
                    "CM / order (₹)", ".2f", "₹", "<b>%{x}</b><br>CM / order: ₹%{y:.2f}<extra></extra>"
                )

            if weekly.empty:
                st.info("No weekly data matches the current selection.")
            else:
                fig_week = px.line(
                    weekly, x="week_label", y="value", markers=True,
                    labels={"week_label": "", "value": ytitle},
                )
                fig_week.update_traces(
                    line=dict(color=NIGHT, width=2.5),
                    marker=dict(size=6.5, color=NIGHT),
                    fill="tozeroy" if trend_metric != "Contribution / order" else None,
                    fillcolor="rgba(201,111,76,0.08)",
                    hovertemplate=htpl,
                )
                fig_week.update_yaxes(tickformat=tick, tickprefix=prefix)
                if trend_metric == "Contribution / order":
                    fig_week.add_hline(y=0, line_color="#8C8E87", line_width=1)
                style_figure(fig_week, 255)
                st.plotly_chart(fig_week, use_container_width=True, config={"displayModeBar": False})
                if len(weekly) >= 2 and weekly["value"].iloc[0]:
                    delta_pct = weekly["value"].iloc[-1] / weekly["value"].iloc[0] - 1
                    chart_takeaway(
                        f"<strong>Takeaway:</strong> {weekly['week_label'].iloc[0]} → {weekly['week_label'].iloc[-1]} change: "
                        f"<strong>{percent(delta_pct, 1, signed=True)}</strong> ({trend_metric.lower()})."
                    )

    # D. Management readout — grounded in actual M1–M4 evidence
    inf = m4.get("inference", pd.DataFrame())
    full_cm_diff_txt = "−₹19.17"
    var_cm_diff_txt = "−₹12.48"
    freq_lift_txt = "+14.85%"
    if not inf.empty:
        rf = inf[inf["metric"].str.lower().str.startswith("night orders per assigned user")]
        rv = inf[inf["metric"].str.lower().str.startswith("variable cm per assigned user")]
        rc = inf[inf["metric"].str.lower().str.startswith("fully loaded cm per assigned user")]
        if not rf.empty and rf.iloc[0]["control"]:
            freq_lift_txt = percent(rf.iloc[0]["difference"] / rf.iloc[0]["control"], 2, signed=True)
        if not rv.empty:
            var_cm_diff_txt = money(rv.iloc[0]["difference"], 2, signed=True)
        if not rc.empty:
            full_cm_diff_txt = money(rc.iloc[0]["difference"], 2, signed=True)

    st.markdown(
        f"""
        <div class="mgmt-box">
          <div class="eyebrow">Management readout · Decision brief</div>
          <div class="mgmt-grid">
            <div>
              <div class="mgmt-col-label">Core finding</div>
              <div class="mgmt-text">
                Late-night demand is real (<strong>16.89%</strong> of orders) with an
                <strong>80.31%</strong> on-time delivery rate (13.73 pp above daytime), but structurally
                unprofitable at <strong>−₹21.52/order</strong> fully loaded. Hyderabad
                (<strong>−₹52.14/order</strong>) and Gurugram (<strong>−₹50.65/order</strong>) drive the steepest losses.
              </div>
            </div>
            <div>
              <div class="mgmt-col-label ink">Commercial implication</div>
              <div class="mgmt-text">
                Free delivery lifted night-order frequency by <strong>{freq_lift_txt}</strong> overall,
                yet reduced variable CM by <strong>{var_cm_diff_txt}/user</strong> and fully loaded CM by
                <strong>{full_cm_diff_txt}/user</strong> — with Week 8 lift fading to
                <strong>~0%</strong>. Broad fee waivers subsidise repeat orders without fixing unit economics.
              </div>
            </div>
            <div>
              <div class="mgmt-col-label sage">Recommended action</div>
              <div class="mgmt-text">
                <strong>Measured:</strong> End blanket free-delivery promotions at night immediately.<br>
                <strong>Test next (hypothesis):</strong> Pilot minimum-order thresholds (₹550–₹600) or
                store-consolidation hours in low-density Hyderabad &amp; Gurugram zones to raise AOV above
                the fixed-cost breakeven.
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="footnote" style="margin-top:0.35rem">'
        "Public dashboard powered by aggregated, non-identifying summaries in <code>data/public/</code>. "
        "Economics follow the M2 pipeline: net revenue = 22% × (GMV − discount) + delivery fee; "
        "net GMV = GMV − linked refunds; fully loaded contribution margin deducts rider cost, "
        "packaging (₹7/order) and allocated night-store cost (₹2,300/store-night across all night-enabled stores)."
        "</div>",
        unsafe_allow_html=True,
    )


def render_experiment(
    exp_city: pd.DataFrame,
    exp_week: pd.DataFrame,
    selected_cities: list[str],
    all_cities: list[str],
    m4: dict[str, pd.DataFrame],
) -> None:
    city_is_filtered = set(selected_cities) != set(all_cities)
    city_scope_label = (
        f"Filtered to: {', '.join(selected_cities)}" if city_is_filtered else "All 4 cities"
    )

    section_header(
        "Did free delivery change night behaviour?",
        "Intention-to-treat analysis · 8-week night window (00:00–03:59 IST)",
        margin_top="0.1rem",
    )

    st.markdown(
        '<div class="insight neutral">'
        "<strong>Filter scope:</strong> The descriptive comparison below uses pre-aggregated "
        "<strong>city × week × experiment-group</strong> summaries keeping every assigned customer "
        "in the denominator (including zero-order users). It responds only to the <strong>City</strong> filter. "
        "The <strong>M4 statistical evidence, novelty model and randomisation checks</strong> further down "
        "are <strong>pooled, full-sample, all-city</strong> results loaded directly from the M4 report files."
        "</div>",
        unsafe_allow_html=True,
    )

    # A. Descriptive ITT Summary (aggregated city-level)
    st.markdown(
        f'<div class="scope-banner">Descriptive view · {html.escape(city_scope_label)} · W1–W8 Night</div>',
        unsafe_allow_html=True,
    )

    if exp_city.empty:
        st.warning("Aggregated city experiment summary unavailable.")
    else:
        ec = exp_city[exp_city["city_clean"].isin(selected_cities)].copy()
        ew = exp_week[exp_week["city_clean"].isin(selected_cities)].copy()

        agg_city = ec.groupby("experiment_group", as_index=False).agg(
            assigned_users=("assigned_users", "sum"),
            night_buyers=("night_buyers", "sum"),
            night_orders=("night_orders", "sum"),
            gmv_sum=("gmv_sum", "sum"),
            delivery_fee_sum=("delivery_fee_sum", "sum"),
            variable_cm_sum=("variable_cm_sum", "sum"),
            fully_loaded_cm_sum=("fully_loaded_cm_sum", "sum"),
        )
        known_groups = [g for g in ["control", "free_delivery"] if g in agg_city["experiment_group"].values]
        agg_city = agg_city[agg_city["experiment_group"].isin(known_groups)].copy()

        if agg_city.empty:
            st.info("No assigned customers match the selected city filter.")
        else:
            agg_city["Night conversion"] = np.where(agg_city["assigned_users"] > 0, agg_city["night_buyers"] / agg_city["assigned_users"], np.nan)
            agg_city["Orders / assigned user"] = np.where(agg_city["assigned_users"] > 0, agg_city["night_orders"] / agg_city["assigned_users"], np.nan)
            agg_city["AOV"] = np.where(agg_city["night_orders"] > 0, agg_city["gmv_sum"] / agg_city["night_orders"], np.nan)
            agg_city["Variable CM / user"] = np.where(agg_city["assigned_users"] > 0, agg_city["variable_cm_sum"] / agg_city["assigned_users"], np.nan)
            agg_city["Fully loaded CM / user"] = np.where(agg_city["assigned_users"] > 0, agg_city["fully_loaded_cm_sum"] / agg_city["assigned_users"], np.nan)
            agg_city["Delivery fee / order"] = np.where(agg_city["night_orders"] > 0, agg_city["delivery_fee_sum"] / agg_city["night_orders"], np.nan)

            ctrl_df = agg_city[agg_city["experiment_group"] == "control"]
            treat_df = agg_city[agg_city["experiment_group"] == "free_delivery"]
            if not ctrl_df.empty and not treat_df.empty:
                c, t = ctrl_df.iloc[0], treat_df.iloc[0]
                freq_lift = (t["Orders / assigned user"] / c["Orders / assigned user"] - 1) if c["Orders / assigned user"] else np.nan
                var_cm_diff = t["Variable CM / user"] - c["Variable CM / user"]
                full_cm_diff = t["Fully loaded CM / user"] - c["Fully loaded CM / user"]

                cols = st.columns(4, gap="small")
                with cols[0]:
                    st.markdown(
                        metric_card(
                            "Observed freq. lift",
                            percent(freq_lift, 2, signed=True),
                            f"{city_scope_label} · orders / user",
                            tone="pos" if pd.notna(freq_lift) and freq_lift > 0 else "neutral",
                        ),
                        unsafe_allow_html=True,
                    )
                with cols[1]:
                    st.markdown(
                        pair_metric_card(
                            "Night conversion",
                            "Free del.", percent(t["Night conversion"], 1),
                            "Control", percent(c["Night conversion"], 1),
                            "Assigned users with ≥1 night order",
                            tone="neutral",
                        ),
                        unsafe_allow_html=True,
                    )
                with cols[2]:
                    st.markdown(
                        metric_card(
                            "Variable CM / user diff.",
                            money(var_cm_diff, 2, signed=True),
                            "Excludes fixed store overhead",
                            tone="neg" if pd.notna(var_cm_diff) and var_cm_diff < 0 else "pos",
                        ),
                        unsafe_allow_html=True,
                    )
                with cols[3]:
                    st.markdown(
                        metric_card(
                            "Fully loaded CM / user diff.",
                            money(full_cm_diff, 2, signed=True),
                            "Includes allocated store cost",
                            tone="neg" if pd.notna(full_cm_diff) and full_cm_diff < 0 else "pos",
                        ),
                        unsafe_allow_html=True,
                    )

            with st.container(border=True):
                panel_heading(
                    "Weekly night orders per assigned user",
                    f"{city_scope_label} · zero-order users retained in denominator",
                )
                grp_week = ew.groupby(["experiment_group", "week_num", "week_label"], as_index=False).agg(
                    orders=("night_orders", "sum"),
                    assigned_users=("assigned_users", "sum"),
                ).sort_values(["experiment_group", "week_num"])
                grp_week["orders_per_user"] = np.where(
                    grp_week["assigned_users"] > 0,
                    grp_week["orders"] / grp_week["assigned_users"],
                    np.nan,
                )
                grp_week["arm_label"] = grp_week["experiment_group"].map(
                    {"control": "Control", "free_delivery": "Free delivery"}
                ).fillna(grp_week["experiment_group"])

                fig_exp = px.line(
                    grp_week,
                    x="week_label",
                    y="orders_per_user",
                    color="arm_label",
                    markers=True,
                    color_discrete_map={"Control": CONTROL, "Free delivery": TREATMENT},
                    labels={"week_label": "", "orders_per_user": "Orders / assigned user", "arm_label": "Arm"},
                    custom_data=["orders", "assigned_users"],
                )
                fig_exp.update_traces(
                    line=dict(width=2.5),
                    marker=dict(size=6.5),
                    hovertemplate=(
                        "<b>%{x}</b> · %{fullData.name}<br>"
                        "Orders / user: %{y:.4f}<br>"
                        "Orders: %{customdata[0]:,.0f} / %{customdata[1]:,.0f} users<extra></extra>"
                    ),
                )
                style_figure(fig_exp, 285)
                st.plotly_chart(fig_exp, use_container_width=True, config={"displayModeBar": False})
                chart_takeaway(
                    "<strong>Takeaway:</strong> Free delivery jumps ahead sharply in Week 1, then converges toward control by Week 8."
                )

            with st.container(border=True):
                panel_heading(
                    "Arm-level ITT summary",
                    f"{city_scope_label} · night orders (W1–W8) · all assigned users retained in denominator",
                )
                disp_tbl = pd.DataFrame(
                    {
                        "Experiment arm": agg_city["experiment_group"].map(
                            {"control": "Control", "free_delivery": "Free Delivery"}
                        ).fillna(agg_city["experiment_group"]),
                        "Assigned users": agg_city["assigned_users"].astype(int),
                        "Night buyers": agg_city["night_buyers"].astype(int),
                        "Night conversion": agg_city["Night conversion"].map(lambda x: percent(x, 2)),
                        "Night orders": agg_city["night_orders"].astype(int),
                        "Orders / assigned user": agg_city["Orders / assigned user"].map(lambda x: f"{x:.4f}" if pd.notna(x) else "—"),
                        "AOV": agg_city["AOV"].map(lambda x: money(x, 2)),
                        "Variable CM / user": agg_city["Variable CM / user"].map(lambda x: money(x, 2)),
                        "Fully loaded CM / user": agg_city["Fully loaded CM / user"].map(lambda x: money(x, 2)),
                        "Delivery fee / order": agg_city["Delivery fee / order"].map(lambda x: money(x, 2)),
                    }
                )
                st.dataframe(disp_tbl, use_container_width=True, hide_index=True, height=120)
                st.markdown(
                    '<div class="footnote" style="margin-top:0.45rem">'
                    "AOV and delivery fee per order are conditional on placed night orders. "
                    "Conversion, order frequency and contribution margin per user use all assigned customers."
                    "</div>",
                    unsafe_allow_html=True,
                )

    # B. Pooled M4 Statistical Evidence (always full-sample, all-city)
    inf = m4.get("inference", pd.DataFrame())
    grp_m4 = m4.get("group_summary", pd.DataFrame())
    wk_eff = m4.get("weekly_effect", pd.DataFrame())
    nov_model = m4.get("novelty_model", pd.DataFrame())
    nov_sum = m4.get("novelty_summary", pd.DataFrame())
    rand_df = m4.get("randomization", pd.DataFrame())
    pre_df = m4.get("preperiod", pd.DataFrame())

    section_header(
        "Statistical evidence (M4 readout)",
        "Pooled full-sample · all 4 cities · 42,000 assigned users · does not change with City filter",
        margin_top="1.55rem",
    )
    st.markdown(
        '<div class="scope-banner">Pooled inferential results · All cities (fixed) · Source: reports/experiment_inference.csv</div>',
        unsafe_allow_html=True,
    )

    if city_is_filtered:
        st.caption(
            f"Note: City filter is set to **{', '.join(selected_cities)}** for the descriptive section above. "
            "All statistical tests, confidence intervals and novelty estimates below remain the pooled 4-city M4 results."
        )

    if inf.empty:
        st.warning("Could not load reports/experiment_inference.csv.")
    else:
        def get_row(prefix: str) -> pd.Series | None:
            match = inf[inf["metric"].str.lower().str.startswith(prefix.lower())]
            return match.iloc[0] if not match.empty else None

        r_freq = get_row("Night orders per assigned user")
        r_conv = get_row("Conversion difference")
        r_aov = get_row("AOV per night order")
        r_var = get_row("Variable CM per assigned user")
        r_full = get_row("Fully loaded CM per assigned user")

        cards_row1 = []
        if r_freq is not None and r_freq["control"]:
            rel_lift = r_freq["difference"] / r_freq["control"]
            cards_row1.append((
                "Night order frequency lift",
                percent(rel_lift, 2, signed=True),
                f"Δ {r_freq['difference']:+.4f} orders/user (95% CI: {r_freq['ci_lower']:.4f} to {r_freq['ci_upper']:.4f}) · p = {fmt_pvalue(r_freq['p_value'])}",
                "pos",
            ))
        if r_conv is not None:
            cards_row1.append((
                "Night conversion difference",
                f"{r_conv['difference']:+.2f} pp",
                f"95% CI: {r_conv['ci_lower']:+.2f} to {r_conv['ci_upper']:+.2f} pp · p = {fmt_pvalue(r_conv['p_value'])} (not sig.)",
                "neutral",
            ))
        if r_aov is not None:
            cards_row1.append((
                "AOV difference (conditional)",
                money(r_aov["difference"], 2, signed=True),
                f"95% CI: {money(r_aov['ci_lower'], 2)} to {money(r_aov['ci_upper'], 2)} · p = {fmt_pvalue(r_aov['p_value'])} (not sig.)",
                "neutral",
            ))

        if cards_row1:
            c_top = st.columns(len(cards_row1), gap="small")
            for col, (lbl, val, note, tone) in zip(c_top, cards_row1):
                with col:
                    st.markdown(metric_card(lbl, val, note, tone=tone), unsafe_allow_html=True)

        cards_row2 = []
        if r_var is not None:
            cards_row2.append((
                "Variable CM / assigned user",
                money(r_var["difference"], 2, signed=True),
                f"Treatment {money(r_var['treatment'], 2)} vs Control {money(r_var['control'], 2)} · 95% CI: {money(r_var['ci_lower'], 2)} to {money(r_var['ci_upper'], 2)} · p = {fmt_pvalue(r_var['p_value'])}",
                "neg",
            ))
        if r_full is not None:
            cards_row2.append((
                "Fully loaded CM / assigned user",
                money(r_full["difference"], 2, signed=True),
                f"Treatment {money(r_full['treatment'], 2)} vs Control {money(r_full['control'], 2)} · 95% CI: {money(r_full['ci_lower'], 2)} to {money(r_full['ci_upper'], 2)} · p = {fmt_pvalue(r_full['p_value'])}",
                "neg",
            ))

        if cards_row2:
            c_bot = st.columns(len(cards_row2), gap="small")
            for col, (lbl, val, note, tone) in zip(c_bot, cards_row2):
                with col:
                    st.markdown(metric_card(lbl, val, note, tone=tone), unsafe_allow_html=True)

        if r_full is not None and r_var is not None and r_freq is not None:
            rel_lift = r_freq["difference"] / r_freq["control"] if r_freq["control"] else np.nan
            st.markdown(
                f"""
                <div class="insight">
                  <div class="eyebrow">Commercial interpretation</div>
                  <div style="margin-top:0.35rem">
                    Free delivery drove a statistically significant <strong>{percent(rel_lift, 2, signed=True)}</strong>
                    increase in night-order frequency, but did <strong>not</strong> produce a statistically significant
                    change in night conversion or AOV. The incremental orders failed to recover the waived delivery fee:
                    variable contribution margin fell by <strong>{money(abs(r_var['difference']), 2)} per assigned user</strong>
                    and fully loaded contribution margin fell by <strong>{money(abs(r_full['difference']), 2)} per assigned user</strong>.
                    <strong>More orders did not translate into profitable growth.</strong>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # C. Novelty Effect
    section_header(
        "Does the treatment effect last?",
        "Pooled full-sample · observed weekly lift vs Poisson regression interaction ratios",
        margin_top="1.4rem",
    )

    nov_left, nov_right = st.columns([1.0, 1.0], gap="medium")

    with nov_left:
        with st.container(border=True):
            panel_heading(
                "Observed weekly lift (raw ITT)",
                "Free delivery vs control night orders per assigned user · % relative lift",
            )
            if wk_eff.empty:
                st.info("Could not load reports/experiment_weekly_effect.csv.")
            else:
                wk = wk_eff.copy()
                wk["week_label"] = wk["week"].map(lambda w: f"W{int(w)}")
                fig_obs = go.Figure(
                    go.Bar(
                        x=wk["week_label"],
                        y=wk["lift_pct"],
                        marker_color=[DAY if v > 0 else NIGHT for v in wk["lift_pct"]],
                        text=wk["lift_pct"].map(lambda v: f"{v:+.1f}%"),
                        textposition="outside",
                        cliponaxis=False,
                        customdata=np.column_stack([wk["free_orders"], wk["control_orders"]]),
                        hovertemplate=(
                            "<b>%{x}</b><br>Observed lift: %{y:+.2f}%<br>"
                            "Free-delivery orders: %{customdata[0]:,.0f}<br>"
                            "Control orders: %{customdata[1]:,.0f}<extra></extra>"
                        ),
                    )
                )
                fig_obs.add_hline(y=0, line_color="#8C8E87", line_width=1)
                fig_obs.update_layout(showlegend=False, bargap=0.36)
                fig_obs.update_yaxes(
                    title_text="Relative lift (%)",
                    ticksuffix="%",
                    range=[min(-6, wk["lift_pct"].min() - 4), wk["lift_pct"].max() + 7],
                )
                style_figure(fig_obs, 300)
                st.plotly_chart(fig_obs, use_container_width=True, config={"displayModeBar": False})
                w1 = wk[wk["week"] == 1]["lift_pct"].iloc[0] if (wk["week"] == 1).any() else np.nan
                w8 = wk[wk["week"] == 8]["lift_pct"].iloc[0] if (wk["week"] == 8).any() else np.nan
                chart_takeaway(
                    f"<strong>Takeaway:</strong> Raw observed lift drops from <strong>{w1:+.1f}%</strong> in Week 1 to "
                    f"<strong>{w8:+.1f}%</strong> in Week 8 — classic novelty decay."
                )

    with nov_right:
        with st.container(border=True):
            panel_heading(
                "Poisson model: decay vs Week 1",
                "Treatment × week interaction IRR (95% robust CI) · below 1.0 means weaker effect than W1",
            )
            if nov_model.empty or "term" not in nov_model.columns:
                st.info("Could not load reports/experiment_novelty_model.csv.")
            else:
                inter = nov_model[nov_model["term"].str.startswith("treatment_week_")].copy()
                inter["week_num"] = inter["term"].str.extract(r"(\d+)").astype(int)
                inter["week_label"] = inter["week_num"].map(lambda w: f"W{w}")
                inter = inter.sort_values("week_num")

                ref = pd.DataFrame(
                    [{
                        "week_num": 1,
                        "week_label": "W1 (ref)",
                        "incidence_rate_ratio": 1.0,
                        "irr_ci_lower": 1.0,
                        "irr_ci_upper": 1.0,
                        "p_value": np.nan,
                    }]
                )
                plot_df = pd.concat([ref, inter], ignore_index=True).sort_values("week_num")

                fig_mod = go.Figure()
                fig_mod.add_hline(y=1.0, line_dash="dot", line_color="#8C8E87", line_width=1.2)
                fig_mod.add_trace(
                    go.Scatter(
                        x=plot_df["week_label"],
                        y=plot_df["incidence_rate_ratio"],
                        mode="lines+markers",
                        name="Effect ratio vs W1",
                        line=dict(color=INK, width=2.0),
                        marker=dict(size=7, color=[MUTED if w == 1 else NIGHT for w in plot_df["week_num"]]),
                        error_y=dict(
                            type="data",
                            symmetric=False,
                            array=plot_df["irr_ci_upper"] - plot_df["incidence_rate_ratio"],
                            arrayminus=plot_df["incidence_rate_ratio"] - plot_df["irr_ci_lower"],
                            color="#8E948F",
                            thickness=1.4,
                            width=4,
                        ),
                        customdata=np.column_stack([
                            plot_df["irr_ci_lower"],
                            plot_df["irr_ci_upper"],
                            plot_df["p_value"].fillna(-1),
                        ]),
                        hovertemplate=(
                            "<b>%{x}</b><br>IRR vs W1: %{y:.3f}<br>"
                            "95% CI: %{customdata[0]:.3f} to %{customdata[1]:.3f}<extra></extra>"
                        ),
                    )
                )
                fig_mod.update_layout(showlegend=False)
                fig_mod.update_yaxes(title_text="Interaction IRR (vs W1)", range=[0.6, 1.12])
                style_figure(fig_mod, 300)
                st.plotly_chart(fig_mod, use_container_width=True, config={"displayModeBar": False})
                chart_takeaway(
                    "<strong>Takeaway:</strong> Confidence intervals for W3–W8 lie entirely below 1.0, confirming statistically significant decay relative to Week 1."
                )

    if not nov_sum.empty:
        ns_cols = st.columns(3, gap="small")
        for col, (_, row) in zip(ns_cols, nov_sum.iterrows()):
            label = str(row["comparison"]).replace("treatment vs control", "(T vs C)").replace(
                "treatment effect relative to week 1", "decay vs W1"
            )
            tone = "pos" if "Week 1" in label else ("neg" if "decay" in label else "neutral")
            with col:
                st.markdown(
                    metric_card(
                        label,
                        f"{row['rate_ratio']:.4f}×",
                        f"95% CI: {row['ci_lower']:.4f}–{row['ci_upper']:.4f} · p = {fmt_pvalue(row['p_value'])}",
                        tone=tone,
                    ),
                    unsafe_allow_html=True,
                )

    # D. Randomisation checks & methodology
    with st.expander("Randomisation checks, pre-period balance & statistical notes", expanded=False):
        rc_rows = []
        if not rand_df.empty:
            for _, r in rand_df.iterrows():
                p = float(r["p_value"])
                rc_rows.append(
                    {
                        "Check": r["check"],
                        "Comparison / SMD": "Chi-square / binomial",
                        "p-value": fmt_pvalue(p),
                        "Status": "Balanced (p ≥ 0.05)" if p >= 0.05 else "Imbalance detected",
                    }
                )
        if not pre_df.empty:
            for _, r in pre_df.iterrows():
                p = float(r["p_value"])
                name = "Pre-period orders / user" if "order" in str(r["metric"]).lower() else "Pre-period GMV / user"
                rc_rows.append(
                    {
                        "Check": name,
                        "Comparison / SMD": (
                            f"T {r['free_delivery_mean']:,.2f} vs C {r['control_mean']:,.2f} "
                            f"(SMD {r['standardized_mean_difference']:+.4f})"
                        ),
                        "p-value": fmt_pvalue(p),
                        "Status": "Balanced (p ≥ 0.05)" if p >= 0.05 else "Imbalance detected",
                    }
                )
        if rc_rows:
            st.dataframe(pd.DataFrame(rc_rows), use_container_width=True, hide_index=True)

        if not grp_m4.empty:
            st.markdown("**Full-sample M4 group summary (reference)**")
            st.dataframe(grp_m4, use_container_width=True, hide_index=True)

        st.markdown(
            """
            **Methodological notes**
            - **Intention-to-treat (ITT):** All 42,000 assigned customers (21,098 free delivery, 20,902 control) remain in the denominator, including zero-order users.
            - **Conditional AOV:** Computed among customers who placed night orders; it is descriptive and must not be interpreted as an unconditional causal effect.
            - **Variable vs fully loaded CM:** Variable CM excludes allocated fixed night-store overhead (`₹2,300/store-night`) and reflects direct promotion economics; fully loaded CM reflects accounting profitability.
            - **Novelty model:** Poisson regression with customer-clustered robust standard errors. Week 2–8 interaction IRRs measure each week's treatment effect relative to Week 1 (`1.0`).
            """
        )


def render_explorer(
    demo_df: pd.DataFrame,
    selected_cities: list[str],
    selected_hours: list[str],
    selected_weeks: list[str],
    selected_groups: list[str],
) -> None:
    section_header(
        "Order explorer (synthetic demonstration)",
        "Interactive preview using fabricated DEMO-* records only — no real competition transactions",
        margin_top="0.1rem",
    )
    st.markdown(
        '<div class="insight neutral">'
        "<strong>Synthetic demonstration data:</strong> To keep this public dashboard safe for GitHub and "
        "Streamlit Community Cloud, this tab displays <strong>250 randomly generated sample orders</strong> "
        "(<code>DEMO-ORD-*</code>, <code>DEMO-CUST-*</code>, <code>DEMO-STORE-*</code>) from "
        "<code>data/public/demo_orders_synthetic.csv</code>. No real competition records or customer IDs are exposed here."
        "</div>",
        unsafe_allow_html=True,
    )

    if demo_df.empty:
        st.info("Synthetic demo file not found. Run `python scripts/build_public_data.py` to generate it.")
        return

    filtered = demo_df[
        demo_df["city_clean"].isin(selected_cities)
        & demo_df["hour_band"].isin(selected_hours)
        & demo_df["week_label"].isin(selected_weeks)
        & demo_df["experiment_group"].isin(selected_groups)
    ].copy()

    st.markdown(
        f'<div class="active-filters-bar">'
        f'<strong>Demo scope:</strong> {len(filtered):,} of {len(demo_df):,} synthetic rows &nbsp;·&nbsp; '
        f'Cities: {html.escape(", ".join(selected_cities))} &nbsp;·&nbsp; '
        f'Bands: {html.escape(", ".join(selected_hours))}'
        f'</div>',
        unsafe_allow_html=True,
    )

    search_col, row_col = st.columns([0.74, 0.26], gap="medium")
    with search_col:
        search_text = st.text_input(
            "Search synthetic Order ID, Customer ID, Store ID or City",
            placeholder="e.g. DEMO-ORD-0001, DEMO-CUST-0042, Bengaluru…",
            key="order_search",
        )
    with row_col:
        row_limit = st.selectbox("Rows to display", [50, 100, 250, "All"], index=1, key="order_row_limit")

    detail = filtered
    term = search_text.strip().lower()
    if term:
        fields = [c for c in ["order_id", "customer_id", "store_id", "city_clean"] if c in detail.columns]
        mask = pd.Series(False, index=detail.index)
        for field in fields:
            mask = mask | detail[field].astype("string").str.lower().str.contains(re.escape(term), na=False)
        detail = detail[mask]

    if detail.empty:
        st.info("No synthetic demo rows match your search and active filter selection.")
        return

    preferred = [
        "order_id", "customer_id", "store_id", "city_clean", "order_datetime", "hour",
        "hour_band", "week_label", "experiment_group", "gmv", "discount", "delivery_fee",
        "refund_gmv", "net_gmv", "net_revenue", "rider_cost", "packaging_cost",
        "night_store_cost", "contribution_margin", "promised_minutes", "delivered_minutes", "on_time",
    ]
    shown_cols = [c for c in preferred if c in detail.columns]
    export_df = detail.sort_values("order_datetime", ascending=False)[shown_cols].copy()

    rename_map = {
        "order_id": "Demo Order ID",
        "customer_id": "Demo Customer ID",
        "store_id": "Demo Store ID",
        "city_clean": "City",
        "order_datetime": "Order time (IST)",
        "hour": "Hour",
        "hour_band": "Hour band",
        "week_label": "Week",
        "experiment_group": "Experiment group",
        "gmv": "GMV (₹)",
        "discount": "Discount (₹)",
        "delivery_fee": "Delivery fee (₹)",
        "refund_gmv": "Refund (₹)",
        "net_gmv": "Net GMV (₹)",
        "net_revenue": "Net revenue (₹)",
        "rider_cost": "Rider cost (₹)",
        "packaging_cost": "Packaging (₹)",
        "night_store_cost": "Store cost (₹)",
        "contribution_margin": "CM (₹)",
        "promised_minutes": "Promised (min)",
        "delivered_minutes": "Delivered (min)",
        "on_time": "On time",
    }
    display_df = export_df.rename(columns=rename_map)
    shown_df = display_df if row_limit == "All" else display_df.head(int(row_limit))

    st.caption(f"**{len(detail):,}** matching synthetic rows · displaying **{len(shown_df):,}** rows")

    col_cfg = {
        "Order time (IST)": st.column_config.DatetimeColumn(format="DD MMM YYYY, HH:mm"),
        "Hour": st.column_config.NumberColumn(format="%02d"),
        "GMV (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Discount (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Delivery fee (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Refund (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Net GMV (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Net revenue (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Rider cost (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Packaging (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Store cost (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "CM (₹)": st.column_config.NumberColumn(format="₹%.2f"),
        "Promised (min)": st.column_config.NumberColumn(format="%.0f"),
        "Delivered (min)": st.column_config.NumberColumn(format="%.0f"),
        "On time": st.column_config.CheckboxColumn(),
    }
    st.dataframe(shown_df, use_container_width=True, hide_index=True, height=440, column_config=col_cfg)

    csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
    dl_col, info_col = st.columns([0.3, 0.7], gap="small")
    with dl_col:
        st.download_button(
            f"Export {len(detail):,} synthetic rows (CSV)",
            data=csv_bytes,
            file_name="zippto_night_owl_synthetic_demo.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with info_col:
        st.markdown(
            '<div class="footnote" style="padding:0.5rem 0">'
            "Exports synthetic demonstration rows only — safe for public viewing."
            "</div>",
            unsafe_allow_html=True,
        )


# -----------------------------------------------------------------------------
# Main application flow (public-safe aggregated mode)
# -----------------------------------------------------------------------------
try:
    pub, meta = load_public_data()
    m4_reports = load_m4_reports()
except Exception as exc:
    st.error(f"Could not load public dashboard data: {exc}")
    st.info("Ensure `data/public/` files exist (run `python scripts/build_public_data.py`).")
    st.stop()

op_agg = pub["op_agg"]
repeat_df = pub["repeat"]
exp_city = pub["exp_city"]
exp_week = pub["exp_week"]
demo_df = pub["demo"]

start_dt = pd.Timestamp(str(meta["start_date"]))
end_dt = pd.Timestamp(str(meta["end_date"]))
start_date_str = start_dt.strftime("%d %b %Y")
end_date_str = end_dt.strftime("%d %b %Y")
hero_range_str = f"{start_dt.strftime('%d %b').upper()} — {end_dt.strftime('%d %b %Y').upper()}"

city_options = sorted(op_agg["city_clean"].dropna().unique().tolist())
hour_options = [h for h in BAND_ORDER if h in op_agg["hour_band"].unique()]
week_options = sorted(
    op_agg["week_label"].dropna().unique().tolist(),
    key=lambda x: int(x[1:]) if x.startswith("W") and x[1:].isdigit() else 999,
)
group_options = sorted(op_agg["experiment_group"].dropna().unique().tolist())

st.session_state["_all_cities"] = city_options
st.session_state["_all_hours"] = hour_options
st.session_state["_all_weeks"] = week_options
st.session_state["_all_groups"] = group_options

st.sidebar.markdown(
    '<div class="sidebar-brand">'
    '<div class="sidebar-title">Night Owl</div>'
    '<div class="sidebar-caption">Zippto · Operating Intelligence</div>'
    "</div>",
    unsafe_allow_html=True,
)
st.sidebar.markdown('<div class="sidebar-section">Filters</div>', unsafe_allow_html=True)

selected_cities = st.sidebar.multiselect("City", city_options, default=city_options, key="filter_city")
selected_hours = st.sidebar.multiselect("Hour band", hour_options, default=hour_options, key="filter_hour")
selected_weeks = st.sidebar.multiselect("Week", week_options, default=week_options, key="filter_week")
selected_groups = st.sidebar.multiselect("Experiment group", group_options, default=group_options, key="filter_group")

st.sidebar.button("Reset filters", on_click=reset_filters, use_container_width=True)

st.sidebar.markdown('<div class="sidebar-section">Definitions</div>', unsafe_allow_html=True)
st.sidebar.markdown(
    "<div class='footnote'>"
    "<strong>Mode:</strong> Public aggregated data<br>"
    "<strong>Night:</strong> 00:00–03:59 IST<br>"
    "<strong>Launch:</strong> 28 Sep 2026<br>"
    "<strong>Window:</strong> " + html.escape(start_date_str) + " – " + html.escape(end_date_str)
    + "</div>",
    unsafe_allow_html=True,
)

# Masthead & Hero (dynamic dates from metadata.json)
st.markdown(
    f"""
    <div class="masthead">
      <div class="brand">
        <div class="brand-mark">Z</div>
        <div class="brand-text">ZIPTTO<span class="brand-sep">/</span>NIGHT OWL</div>
      </div>
      <div class="period-pill">
        Operating review &nbsp;·&nbsp; {html.escape(start_date_str)} — {html.escape(end_date_str)}
      </div>
    </div>

    <div class="hero">
      <div class="eyebrow">Strategy &amp; Commercial Finance · India</div>
      <div class="hero-title">The night shift has a margin problem.</div>
      <p class="hero-copy">
        Late-night demand is established, but unit profitability is not yet there.
        This operating review evaluates after-hours economics, delivery reliability across
        four cities, and whether free delivery creates durable, profitable customer behaviour.
      </p>
      <div class="hero-foot">
        <span>{html.escape(hero_range_str)} &nbsp;·&nbsp; IST</span>
        <span>Aggregated public dataset &nbsp;·&nbsp; M1–M4 verified</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Filter aggregated data
view = op_agg[
    op_agg["city_clean"].isin(selected_cities)
    & op_agg["hour_band"].isin(selected_hours)
    & op_agg["week_label"].isin(selected_weeks)
    & op_agg["experiment_group"].isin(selected_groups)
].copy()

if view.empty:
    st.warning("No aggregated data matches the current filter combination. Widen one or more filters or click **Reset filters**.")
    st.stop()

stats = summarise_agg(view)
repeat_rate, repeat_note = lookup_repeat_rate(
    repeat_df,
    selected_cities, city_options,
    selected_hours, hour_options,
    selected_weeks, week_options,
    selected_groups, group_options,
)

section_header(
    "Operating snapshot",
    "All figures update with the sidebar filters",
    margin_top="0.2rem",
)

kpis = [
    ("Delivered orders", f"{stats['orders']:,.0f}", "Cleaned delivered orders in selection", "neutral"),
    ("Gross GMV", money_compact(stats["gmv"]), "Before refunds and discounts", "neutral"),
    ("Net GMV", money_compact(stats["net_gmv"]), "After linked refund deductions", "neutral"),
    ("AOV", money(stats["aov"], 0), "Gross GMV per delivered order", "neutral"),
    (
        "Contribution / order",
        money(stats["cm_order"], 2),
        "Fully loaded (incl. night-store cost)",
        "neg" if pd.notna(stats["cm_order"]) and stats["cm_order"] < 0 else "pos",
    ),
    ("On-time delivery", percent(stats["on_time_rate"], 1), "Within promised SLA minutes", "neutral"),
]

for start_idx in (0, 3):
    cols = st.columns(3, gap="small")
    for col, (lbl, val, note, tone) in zip(cols, kpis[start_idx : start_idx + 3]):
        with col:
            st.markdown(metric_card(lbl, val, note, tone=tone), unsafe_allow_html=True)

# Secondary context strip
repeat_display = percent(repeat_rate, 1) if pd.notna(repeat_rate) else "N/A (slice)"
sec_cols = st.columns(3, gap="small")
with sec_cols[0]:
    st.markdown(mini_stat("Night order mix (00–03 IST)", percent(stats["night_share"], 2)), unsafe_allow_html=True)
with sec_cols[1]:
    st.markdown(mini_stat("Repeat buyer rate (≥2 orders)", repeat_display), unsafe_allow_html=True)
with sec_cols[2]:
    st.markdown(mini_stat("Refunds / gross GMV", percent(stats["refund_rate"], 2)), unsafe_allow_html=True)

if pd.isna(repeat_rate):
    st.caption(f"Repeat buyer rate note: {repeat_note}.")

# Dynamic business observation
night_view = view[view["is_night"]]
if not night_view.empty:
    ns = summarise_agg(night_view)
    city_tbl = night_view.groupby("city_clean", as_index=False).agg(
        orders=("orders", "sum"), cm_sum=("contribution_margin_sum", "sum")
    )
    city_tbl["cm_order"] = np.where(city_tbl["orders"] > 0, city_tbl["cm_sum"] / city_tbl["orders"], np.nan)
    city_tbl = city_tbl.sort_values("cm_order")
    weak_city, weak_val = city_tbl.iloc[0]["city_clean"], city_tbl.iloc[0]["cm_order"]
    best_city, best_val = city_tbl.iloc[-1]["city_clean"], city_tbl.iloc[-1]["cm_order"]
    if ns["cm_order"] < 0:
        obs_html = (
            f"Night orders in this selection average <strong>{money(ns['cm_order'], 2)} contribution per order</strong> "
            f"fully loaded. <strong>{html.escape(weak_city)}</strong> is the weakest night market "
            f"({money(weak_val, 2)}/order); <strong>{html.escape(best_city)}</strong> is closest to breakeven "
            f"({money(best_val, 2)}/order)."
        )
    else:
        obs_html = (
            f"Night orders in this selection contribute <strong>{money(ns['cm_order'], 2)} per order</strong> "
            f"fully loaded. The lowest-margin night market is <strong>{html.escape(weak_city)}</strong> "
            f"({money(weak_val, 2)}/order)."
        )
else:
    obs_html = "The active filters exclude the night window (00:00–03:59 IST). Select <strong>Night (00–03)</strong> to evaluate after-hours profitability."

st.markdown(
    f'<div class="insight">'
    f'<div class="eyebrow">Key observation</div>'
    f'<div style="margin-top:0.28rem">{obs_html}</div>'
    f"</div>",
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Bonus loaders & renderers (aggregated CSVs only; zero raw IDs)
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_bonus_reports() -> dict[str, pd.DataFrame]:
    files = {
        "cohorts": "bonus_cross_day_cohorts.csv",
        "city_cohorts": "bonus_cross_day_city.csv",
        "fc_daily": "bonus_night_forecast_daily.csv",
        "fc_weekly": "bonus_night_forecast_weekly.csv",
        "fc_val": "bonus_night_forecast_validation.csv",
    }
    loaded: dict[str, pd.DataFrame] = {}
    for key, fname in files.items():
        path = _resolve_report_path("bonus", fname)
        loaded[key] = pd.read_csv(path) if path.exists() else pd.DataFrame()
    return loaded


def render_bonus_analysis(bonus: dict[str, pd.DataFrame]) -> None:
    cohorts = bonus.get("cohorts", pd.DataFrame())
    city_cohorts = bonus.get("city_cohorts", pd.DataFrame())
    fc_daily = bonus.get("fc_daily", pd.DataFrame())
    fc_weekly = bonus.get("fc_weekly", pd.DataFrame())
    fc_val = bonus.get("fc_val", pd.DataFrame())

    # ---- BONUS 1: Cross-day customer cohorts ----
    section_header(
        "Bonus 1 — Cross-day behaviour of night users",
        "Post-launch window (28 Sep – 22 Nov 2026, IST) · mutually exclusive customer cohorts · descriptive",
        margin_top="0.1rem",
    )
    if cohorts.empty:
        st.info("Cross-day cohort files not found. Run `python src/06_bonus_cross_day.py`.")
    else:
        c_map = cohorts.set_index("cohort")
        cross_c = int(c_map.loc["Cross-period", "customers"])
        night_only_c = int(c_map.loc["Night-only", "customers"])
        day_only_c = int(c_map.loc["Day-only", "customers"])
        total_c = cross_c + night_only_c + day_only_c
        night_buyers = cross_c + night_only_c
        cross_share_night = cross_c / night_buyers if night_buyers else np.nan
        pre_night_pct = (
            (c_map.loc["Cross-period", "prelaunch_active_customers"] + c_map.loc["Night-only", "prelaunch_active_customers"])
            / night_buyers
            if night_buyers
            else np.nan
        )

        bc = st.columns(4, gap="small")
        b_cards = [
            ("Cross-period share of night buyers", percent(cross_share_night, 2), f"{cross_c:,} of {night_buyers:,} night buyers", "pos"),
            ("Cross-period customers", f"{cross_c:,}", f"{cross_c / total_c:.1%} of {total_c:,} active customers", "neutral"),
            ("Night-only customers", f"{night_only_c:,}", f"{night_only_c / total_c:.2%} of active customers", "neutral"),
            ("Pre-launch active (night buyers)", percent(pre_night_pct, 2), "Ordered before 28 Sep 2026", "neutral"),
        ]
        for col, (lbl, val, note, tone) in zip(bc, b_cards):
            with col:
                st.markdown(metric_card(lbl, val, note, tone=tone), unsafe_allow_html=True)

        bl, br = st.columns([1.05, 0.95], gap="medium")
        with bl:
            with st.container(border=True):
                panel_heading("Cohort mix by city", "Customer count by mutually exclusive cohort")
                if not city_cohorts.empty:
                    fig_cc = px.bar(
                        city_cohorts,
                        x="city_clean",
                        y="customers",
                        color="cohort",
                        barmode="stack",
                        color_discrete_map={"Cross-period": NIGHT, "Day-only": DAY, "Night-only": EARLY},
                        labels={"city_clean": "", "customers": "Unique customers", "cohort": "Cohort"},
                    )
                    fig_cc.update_yaxes(tickformat=",.0f")
                    style_figure(fig_cc, 285)
                    st.plotly_chart(fig_cc, use_container_width=True, config={"displayModeBar": False})
                    chart_takeaway("<strong>Takeaway:</strong> Across all four cities, most night buyers are also daytime Zippto customers—not an isolated segment.")
        with br:
            with st.container(border=True):
                panel_heading("Cohort economics summary", "Orders, average GMV and cumulative CM per customer")
                disp_c = pd.DataFrame(
                    {
                        "Cohort": cohorts["cohort"],
                        "Customers": cohorts["customers"].map(lambda x: f"{int(x):,}"),
                        "% Active": cohorts["customer_share_pct"].map(lambda x: f"{x:.2f}%"),
                        "Night ord.": cohorts["night_orders"].map(lambda x: f"{int(x):,}"),
                        "Day ord.": cohorts["day_orders"].map(lambda x: f"{int(x):,}"),
                        "Avg GMV/cust": cohorts["avg_gmv_per_cust_inr"].map(lambda x: money(x, 0)),
                        "Avg CM/cust": cohorts["avg_cm_per_cust_inr"].map(lambda x: money(x, 2, signed=True)),
                    }
                )
                st.dataframe(disp_c, use_container_width=True, hide_index=True, height=160)
                st.markdown(
                    '<div class="footnote" style="margin-top:0.5rem">'
                    "Descriptive observational analysis only—does not prove incremental demand due to selection bias. "
                    "Source: <code>reports/bonus_cross_day_cohorts.csv</code>."
                    "</div>",
                    unsafe_allow_html=True,
                )

    # ---- BONUS 2: Four-week night demand forecast ----
    section_header(
        "Bonus 2 — Four-week night demand forecast (historical-origin)",
        "23 Nov – 20 Dec 2026 (28 days from 22 Nov 2026 data cutoff) · 42-day train / 14-day holdout validation",
        margin_top="1.5rem",
    )
    if fc_daily.empty or fc_val.empty:
        st.info("Forecast files not found. Run `python src/07_bonus_night_forecast.py`.")
    else:
        best_row = fc_val.iloc[0]
        tot_base = float(fc_daily["base_forecast"].sum())
        tot_low80 = float(fc_weekly["low_80_orders"].sum()) if not fc_weekly.empty else np.nan
        tot_high80 = float(fc_weekly["high_80_orders"].sum()) if not fc_weekly.empty else np.nan

        fc_cols = st.columns(3, gap="small")
        fc_cards = [
            ("4-week base forecast", f"{tot_base:,.0f}", f"~{tot_base / 28:.1f} night orders / day", "neutral"),
            ("Selected model", str(best_row["model"]), f"Test WAPE {best_row['wape_pct']:.2f}% · MAE {best_row['mae_orders_per_day']:.2f}/day", "pos"),
            ("Weekly base orders", f"{tot_base / 4:,.0f}", f"Indicative range (FW1–FW4): {fc_weekly['low_80_orders'].iloc[0]:,.0f}–{fc_weekly['high_80_orders'].iloc[0]:,.0f}/wk", "neutral"),
        ]
        for col, (lbl, val, note, tone) in zip(fc_cols, fc_cards):
            with col:
                st.markdown(metric_card(lbl, val, note, tone=tone), unsafe_allow_html=True)

        fl, fr = st.columns([1.15, 0.85], gap="medium")
        with fl:
            with st.container(border=True):
                panel_heading("Daily night order forecast (indicative recent-volatility ranges)", "Non-negative ranges from 7-day sample std · not calibrated PIs · 23 Nov – 20 Dec 2026")
                fig_fc = go.Figure()
                fig_fc.add_trace(go.Scatter(x=fc_daily["forecast_date"], y=fc_daily["high_95"], line=dict(width=0), showlegend=False, hoverinfo="skip"))
                fig_fc.add_trace(go.Scatter(x=fc_daily["forecast_date"], y=fc_daily["low_95"], fill="tonexty", fillcolor="rgba(201,111,76,0.10)", line=dict(width=0), name="Indicative wide range"))
                fig_fc.add_trace(go.Scatter(x=fc_daily["forecast_date"], y=fc_daily["high_80"], line=dict(width=0), showlegend=False, hoverinfo="skip"))
                fig_fc.add_trace(go.Scatter(x=fc_daily["forecast_date"], y=fc_daily["low_80"], fill="tonexty", fillcolor="rgba(201,111,76,0.20)", line=dict(width=0), name="Indicative narrow range"))
                fig_fc.add_trace(go.Scatter(x=fc_daily["forecast_date"], y=fc_daily["base_forecast"], mode="lines+markers", line=dict(color=NIGHT_DEEP, width=2.2), marker=dict(size=4.5, color=NIGHT_DEEP), name="Base forecast", hovertemplate="%{x}<br>Base: %{y:.1f} orders<extra></extra>"))
                fig_fc.update_yaxes(title_text="Night orders / day", range=[0, max(fc_daily["high_95"].max() * 1.12, 600)])
                style_figure(fig_fc, 290)
                st.plotly_chart(fig_fc, use_container_width=True, config={"displayModeBar": False})
                chart_takeaway(
                    "<strong>Takeaway:</strong> Shaded bands are <strong>indicative recent-volatility ranges</strong> (7-day sample std; "
                    "14-day holdout coverage was below nominal expectations: 42.9% narrow / 71.4% wide), not calibrated 80%/95% prediction intervals. "
                    "Ending blanket free delivery may also shift realised demand below trend."
                )
        with fr:
            with st.container(border=True):
                panel_heading("Model validation (14-day holdout)", "Lower MAE & WAPE indicate better accuracy")
                st.dataframe(
                    fc_val.rename(
                        columns={
                            "model": "Model",
                            "mae_orders_per_day": "MAE / day",
                            "wape_pct": "WAPE (%)",
                            "rmse_orders_per_day": "RMSE / day",
                        }
                    )[["Model", "MAE / day", "WAPE (%)", "RMSE / day"]],
                    use_container_width=True,
                    hide_index=True,
                    height=175,
                )
                if not fc_weekly.empty:
                    st.markdown('<div class="panel-title" style="margin-top:0.75rem;font-size:0.86rem">Weekly aggregated forecast</div>', unsafe_allow_html=True)
                    st.dataframe(
                        pd.DataFrame(
                            {
                                "Week": fc_weekly["forecast_week"],
                                "Dates": fc_weekly["start_date"] + " → " + fc_weekly["end_date"],
                                "Base": fc_weekly["base_orders"].map(lambda x: f"{x:,.0f}"),
                                "Indicative narrow range": fc_weekly.apply(lambda r: f"{r['low_80_orders']:,.0f}–{r['high_80_orders']:,.0f}", axis=1),
                            }
                        ),
                        use_container_width=True,
                        hide_index=True,
                        height=175,
                    )


def answer_data_question(
    question: str,
    op_agg: pd.DataFrame,
    m4: dict[str, pd.DataFrame],
    bonus: dict[str, pd.DataFrame],
) -> tuple[str, str, str]:
    """Controlled, allowlisted rule-based analytical Q&A (no SQL exec, no API, no IDs)."""
    q = question.strip().lower()
    if not q:
        return ("Please enter a business question.", "Help", "—")

    night = op_agg[op_agg["is_night"]]
    day = op_agg[~op_agg["is_night"]]
    ns = summarise_agg(night)
    ds = summarise_agg(day)
    inf = m4.get("inference", pd.DataFrame())
    nov = m4.get("novelty_summary", pd.DataFrame())
    wk_eff = m4.get("weekly_effect", pd.DataFrame())
    cohorts = bonus.get("cohorts", pd.DataFrame())
    fc_daily = bonus.get("fc_daily", pd.DataFrame())
    fc_val = bonus.get("fc_val", pd.DataFrame())

    # 1. Worst night city
    if ("city" in q) and any(k in q for k in ["worst", "weakest", "most negative", "lowest", "loses the most", "most money", "biggest loss", "highest loss"]):
        ct = night.groupby("city_clean", as_index=False).agg(orders=("orders", "sum"), cm=("contribution_margin_sum", "sum"))
        ct["cm_order"] = ct["cm"] / ct["orders"]
        ct = ct.sort_values("cm_order")
        w, g = ct.iloc[0], ct.sort_values("cm").iloc[0]
        return (
            f"**{w['city_clean']}** has the most negative night contribution margin per order at "
            f"**{money(w['cm_order'], 2)}/order** ({int(w['orders']):,} orders; {money(w['cm'], 0)} total). "
            f"**{g['city_clean']}** has the largest total rupee loss ({money(g['cm'], 0)}).",
            "Observed · Post-launch",
            "data/public/operating_aggregates.csv (reconciled to M2 Q7)",
        )

    # 2. Forecast / next four weeks
    if any(k in q for k in ["forecast", "next four", "next 4", "expected night", "predict", "upcoming"]):
        if fc_daily.empty or fc_val.empty:
            return ("Forecast data is not currently loaded.", "Unavailable", "—")
        tot = float(fc_daily["base_forecast"].sum())
        best = fc_val.iloc[0]
        return (
            f"The **historical-origin forecast** from the 22 Nov 2026 data cutoff for **23 Nov – 20 Dec 2026 (28 days)** "
            f"is **{tot:,.0f} night orders** (~{tot / 28:.1f}/day; ~{tot / 4:,.0f}/week). Selected model: **{best['model']}** "
            f"(14-day chronological holdout **WAPE = {best['wape_pct']:.2f}%**, MAE = {best['mae_orders_per_day']:.2f}/day). "
            f"*Ranges shown in the dashboard are indicative recent-volatility ranges (7-day sample std; holdout coverage was below nominal expectations at 42.9% narrow / 71.4% wide), not calibrated prediction intervals.*"
            f" *Assumes stable pricing/store policies, not guaranteed demand.*",
            "Forecast · Bonus 2 (historical-origin)",
            "reports/bonus_night_forecast_daily.csv; bonus_night_forecast_validation.csv",
        )

    # 3. Cross-day / both night and day
    if any(k in q for k in ["both", "cross-day", "cross day", "cross-period", "night and day customer", "also order"]):
        if cohorts.empty:
            return ("Cross-day cohort data is not currently loaded.", "Unavailable", "—")
        cm = cohorts.set_index("cohort")
        cross_c = int(cm.loc["Cross-period", "customers"])
        no_c = int(cm.loc["Night-only", "customers"])
        do_c = int(cm.loc["Day-only", "customers"])
        nb = cross_c + no_c
        return (
            f"**{cross_c:,} customers** ordered both at night and during the day during the 8-week post-launch window—"
            f"representing **{100 * cross_c / nb:.2f}%** of all {nb:,} night buyers. "
            f"Only **{no_c:,}** were night-only, while **{do_c:,}** were day-only. "
            f"*Descriptive observational finding—does not imply incremental demand.*",
            "Observed · Bonus 1",
            "reports/bonus_cross_day_cohorts.csv",
        )

    # 4. Novelty / week 8 / over eight weeks
    if any(k in q for k in ["novelty", "week 8", "fade", "last", "eight weeks", "8 weeks", "decay"]):
        if wk_eff.empty or nov.empty:
            return ("Novelty output is not currently loaded.", "Unavailable", "—")
        w1 = float(wk_eff.loc[wk_eff["week"] == 1, "lift_pct"].iloc[0])
        w8 = float(wk_eff.loc[wk_eff["week"] == 8, "lift_pct"].iloc[0])
        nr1, nr8, nri = nov.iloc[0], nov.iloc[1], nov.iloc[2]
        return (
            f"Observed free-delivery frequency lift faded from **{w1:+.2f}% in Week 1** to **{w8:+.2f}% in Week 8**. "
            f"Poisson model (customer-clustered robust SEs): Week 1 IRR = **{nr1['rate_ratio']:.4f}** (p = {fmt_pvalue(nr1['p_value'])}), "
            f"Week 8 IRR = **{nr8['rate_ratio']:.4f}** (p = {fmt_pvalue(nr8['p_value'])}), "
            f"Week 8 vs Week 1 interaction = **{nri['rate_ratio']:.4f}** (p = {fmt_pvalue(nri['p_value'])}).",
            "Inferential · M4",
            "reports/experiment_weekly_effect.csv; reports/experiment_novelty_summary.csv",
        )

    # 5. Free delivery conversion
    if "conversion" in q and any(k in q for k in ["free", "delivery", "experiment", "improve"]):
        r = inf[inf["metric"].str.lower().str.startswith("conversion")].iloc[0]
        return (
            f"No statistically significant conversion lift was detected. Free delivery converted at **{r['treatment']:.2f}%** vs "
            f"**{r['control']:.2f}%** control (**{r['difference']:+.4f} pp**, 95% CI: {r['ci_lower']:.2f} to +{r['ci_upper']:.2f} pp, "
            f"**p = {fmt_pvalue(r['p_value'])}**). Denominator retains all 42,000 assigned users.",
            "Inferential · M4",
            "reports/experiment_inference.csv",
        )

    # 6. Experiment CM / frequency lift / free delivery overall
    if any(k in q for k in ["free delivery", "experiment", "lift", "promotion", "variable cm"]):
        rf = inf[inf["metric"].str.lower().str.startswith("night orders")].iloc[0]
        rv = inf[inf["metric"].str.lower().str.startswith("variable cm")].iloc[0]
        rc = inf[inf["metric"].str.lower().str.startswith("fully loaded cm")].iloc[0]
        lift = rf["difference"] / rf["control"] * 100
        return (
            f"Free delivery lifted night order frequency by **+{lift:.2f}%** ({rf['difference']:+.4f} orders/user, p = {fmt_pvalue(rf['p_value'])}) "
            f"but **reduced variable CM by {money(rv['difference'], 2)}/user** (p = {fmt_pvalue(rv['p_value'])}) and "
            f"**fully loaded CM by {money(rc['difference'], 2)}/user** (p = {fmt_pvalue(rc['p_value'])}).",
            "Inferential · M4",
            "reports/experiment_inference.csv",
        )

    # 7. AOV comparison
    if "aov" in q or "average order value" in q or "basket" in q:
        return (
            f"Night AOV is **{money(ns['aov'], 2)}** vs daytime AOV of **{money(ds['aov'], 2)}**—"
            f"a difference of **{money(ns['aov'] - ds['aov'], 2, signed=True)}** per order "
            f"(gross GMV ÷ delivered orders, post-launch window).",
            "Observed · Post-launch",
            "data/public/operating_aggregates.csv (reconciled to M2 Q4)",
        )

    # 8. Refund rate
    if "refund" in q:
        return (
            f"Night refund rate is **{percent(ns['refund_rate'], 2)}** vs daytime **{percent(ds['refund_rate'], 2)}** "
            f"(+{(ns['refund_rate'] - ds['refund_rate']) * 100:.2f} pp higher at night). "
            f"Definition: linked refund value ÷ gross GMV.",
            "Observed · Post-launch",
            "data/public/operating_aggregates.csv (reconciled to M2 Q9)",
        )

    # 9. On-time / SLA
    if "on-time" in q or "on time" in q or "sla" in q:
        return (
            f"Night on-time delivery is **{percent(ns['on_time_rate'], 2)}** vs daytime **{percent(ds['on_time_rate'], 2)}** "
            f"(+{(ns['on_time_rate'] - ds['on_time_rate']) * 100:.2f} pp higher at night). "
            f"*No contractual SLA target is included in the dataset.*",
            "Observed · Post-launch",
            "data/public/operating_aggregates.csv (reconciled to M2 Q5)",
        )

    # 10. Night loss / contribution margin per order
    if any(k in q for k in ["lose", "loss", "margin", "profit", "profitable", "cm"]):
        return (
            f"Night Owl loses **{money(ns['cm_order'], 2)}/order** on a fully loaded basis "
            f"(**{money(ns['cm_total'], 0)}** total across {int(ns['orders']):,} orders), compared with "
            f"**{money(ds['cm_order'], 2, signed=True)}/order** during daytime. "
            f"Night variable CM before fixed store cost (`₹2,300/store-night`) is positive at **+₹48.71/order**.",
            "Observed · Post-launch",
            "data/public/operating_aggregates.csv (reconciled to M2 Q6)",
        )

    return (
        "I can only answer verified questions supported by the project's aggregated outputs (no arbitrary SQL or invented estimates). "
        "Try asking about: **worst night city**, **night loss per order**, **night vs day AOV**, **refund rate**, "
        "**on-time delivery**, **free-delivery conversion**, **Week 8 novelty decay**, **cross-day customers**, or the **4-week night forecast**.",
        "Unsupported question",
        "—",
    )


def render_ask_data(op_agg: pd.DataFrame, m4: dict[str, pd.DataFrame], bonus: dict[str, pd.DataFrame]) -> None:
    import sys as _sys
    _dash_dir = str(Path(__file__).resolve().parent)
    if _dash_dir not in _sys.path:
        _sys.path.insert(0, _dash_dir)
    from intelligence import ask_zippto_intelligence, load_evidence_bundle, _resolve_api_config

    bundle = _get_cached_intelligence_bundle(load_evidence_bundle)
    secrets_obj = st.secrets if hasattr(st, "secrets") else None
    api_key, model_name = _resolve_api_config(secrets_obj)

    if "zi_history" not in st.session_state:
        st.session_state["zi_history"] = []
    if "zi_gemini_verified" not in st.session_state:
        st.session_state["zi_gemini_verified"] = False

    if st.session_state["zi_gemini_verified"]:
        status_text = f"Gemini connected · {model_name}"
        status_color = "#3D6954"
        status_bg = "#EEF3F0"
    elif api_key:
        status_text = f"Gemini configured (standby) · {model_name}"
        status_color = "#6E5A36"
        status_bg = "#F7F3EA"
    else:
        status_text = "Deterministic mode · verified evidence only"
        status_color = "#535D57"
        status_bg = "#ECEAE2"

    st.markdown(
        f'<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:0.75rem;'
        f'padding:0.2rem 0 0.85rem;border-bottom:1px solid #E2E0D7;margin-bottom:0.9rem">'
        f'<div>'
        f'<div style="font-family:Manrope,sans-serif;font-size:1.25rem;font-weight:800;color:#1F2A27;letter-spacing:-0.03em">Zippto Intelligence</div>'
        f'<div style="font-size:0.8rem;color:#6C756F;margin-top:0.12rem">Your conversational business analytics assistant · Data cutoff: 22 Nov 2026 (IST)</div>'
        f'</div>'
        f'<div style="font-size:0.69rem;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;'
        f'color:{status_color};background:{status_bg};border:1px solid #D8D6CC;border-radius:6px;padding:0.32rem 0.65rem">'
        f'{html.escape(status_text)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    suggestions = [
        "Where is Night Owl losing money?",
        "Do night buyers also order during the day?",
        "Did free delivery improve profitability?",
        "What is the four-week demand forecast?",
        "What should management prioritise?",
    ]

    pending_q: str | None = None
    if not st.session_state["zi_history"]:
        st.caption("Suggested questions:")
        s_cols = st.columns(len(suggestions), gap="small")
        for idx, sq in enumerate(suggestions):
            if s_cols[idx].button(sq, key=f"zi_sug_{idx}", use_container_width=True):
                pending_q = sq

    # Render conversation history
    for turn_idx, item in enumerate(st.session_state["zi_history"]):
        with st.chat_message("user"):
            st.markdown(item["q"])
        with st.chat_message("assistant"):
            st.markdown(item["a"])
            meta_badges = " · ".join(item.get("labels", [])) or "Observed"
            with st.expander(f"Evidence & sources ({meta_badges})", expanded=False):
                if item.get("sources"):
                    st.markdown("**Sources:** " + ", ".join(f"`{s}`" for s in item["sources"]))
                if item.get("coverage"):
                    st.markdown(f"**Coverage:** {item['coverage']}")
                if item.get("definition"):
                    st.markdown(f"**Definitions:** {item['definition']}")
                mode_note = (
                    f"Synthesized by `{item.get('model_name', '')}` from verified Python evidence."
                    if item.get("mode") == "gemini"
                    else "Deterministic response from verified aggregated outputs."
                )
                st.caption(mode_note)
                st.code(item["a"], language="markdown")

    # Input bar
    typed_q = st.chat_input("Ask anything about Night Owl's performance, customers, cities or experiments...")
    if typed_q and typed_q.strip():
        pending_q = typed_q.strip()

    if pending_q:
        with st.spinner("Retrieving verified evidence…"):
            resp = ask_zippto_intelligence(
                pending_q,
                bundle,
                history=st.session_state["zi_history"],
                secrets=secrets_obj,
            )
        if resp.mode == "gemini":
            st.session_state["zi_gemini_verified"] = True
        st.session_state["zi_history"].append(
            {
                "q": pending_q,
                "a": resp.answer_markdown,
                "labels": resp.evidence_labels,
                "sources": resp.sources,
                "coverage": resp.coverage,
                "definition": resp.definition,
                "mode": resp.mode,
                "model_name": resp.model_name,
            }
        )
        st.rerun()

    if st.session_state["zi_history"]:
        c_l, _ = st.columns([0.2, 0.8])
        with c_l:
            if st.button("Clear conversation", key="clear_zi", use_container_width=True):
                st.session_state["zi_history"] = []
                st.rerun()


@st.cache_data(show_spinner=False)
def _get_cached_intelligence_bundle(_loader_fn):
    return _loader_fn()


# Tabs
overview_tab, experiment_tab, bonus_tab, ask_tab, explorer_tab = st.tabs(
    ["Overview", "Experiment readout", "Bonus analysis", "Ask the data", "Order explorer (demo)"]
)

bonus_reports = load_bonus_reports()

with overview_tab:
    render_overview(view, hour_options, m4_reports)

with experiment_tab:
    render_experiment(exp_city, exp_week, selected_cities, city_options, m4_reports)

with bonus_tab:
    render_bonus_analysis(bonus_reports)

with ask_tab:
    render_ask_data(op_agg, m4_reports, bonus_reports)

with explorer_tab:
    render_explorer(demo_df, selected_cities, selected_hours, selected_weeks, selected_groups)

# Footer (dynamic date)
st.markdown(
    f'<div class="footer-bar">'
    f"<span>ZIPTTO · NIGHT OWL · PUBLIC OPERATING REVIEW</span>"
    f"<span>Aggregated non-identifying summaries · IST · Data through {html.escape(end_date_str)}</span>"
    f"</div>",
    unsafe_allow_html=True,
)
