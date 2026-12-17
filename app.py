"""
P28 Olympic History — Streamlit Dashboard
==========================================
Run:  streamlit run app.py
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats as scipy_stats
import os, json, warnings
warnings.filterwarnings("ignore")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="P28 · Olympic History",
    page_icon="🏅",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Theme state ───────────────────────────────────────────────────────────────
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

# ── Theme variables ───────────────────────────────────────────────────────────
if st.session_state.dark_mode:
    BG         = "#0f172a"
    BG2        = "#1e293b"
    SIDEBAR    = "#1e293b"
    BORDER     = "#334155"
    TEXT       = "#f1f5f9"
    TEXT_MUT   = "#94a3b8"
    ACCENT     = "#38bdf8"
    KPI_NUM    = "#38bdf8"
    TITLE_COL  = "#e2e8f0"
    BANNER_BG  = "#1e3a5f"
    BANNER_BR  = "#2563eb"
    BANNER_TX  = "#93c5fd"
    DIV_COLOR  = "#334155"
    TORCH_BG   = "rgba(15,23,42,.92)"
    TORCH_BR   = "#334155"
    TORCH_TX   = "#e2e8f0"
    BTN_BG     = "#38bdf8"
    BTN_TX     = "#0f172a"
    PLOT_TPL   = "plotly_dark"
    # alert colours — dark mode
    INFO_BG    = "#1e3a5f";  INFO_TX   = "#93c5fd"
    SUCCESS_BG = "#14532d";  SUCCESS_TX= "#86efac"
    WARN_BG    = "#451a03";  WARN_TX   = "#fde68a"
    ERR_BG     = "#450a0a";  ERR_TX    = "#fca5a5"
    INPUT_BG   = "#1e293b"
else:
    BG         = "#f8f9fb"
    BG2        = "#ffffff"
    SIDEBAR    = "#ffffff"
    BORDER     = "#e5e7eb"
    TEXT       = "#1f2328"
    TEXT_MUT   = "#6b7280"
    ACCENT     = "#3b82f6"
    KPI_NUM    = "#1e3a5f"
    TITLE_COL  = "#1e3a5f"
    BANNER_BG  = "#eff6ff"
    BANNER_BR  = "#bfdbfe"
    BANNER_TX  = "#1d4ed8"
    DIV_COLOR  = "#e5e7eb"
    TORCH_BG   = "rgba(255,255,255,.92)"
    TORCH_BR   = "#e5e7eb"
    TORCH_TX   = "#1e3a5f"
    BTN_BG     = "#1e3a5f"
    BTN_TX     = "#ffffff"
    PLOT_TPL   = "plotly_white"
    # alert colours — light mode
    INFO_BG    = "#eff6ff";  INFO_TX   = "#1d4ed8"
    SUCCESS_BG = "#f0fdf4";  SUCCESS_TX= "#15803d"
    WARN_BG    = "#fffbeb";  WARN_TX   = "#92400e"
    ERR_BG     = "#fef2f2";  ERR_TX    = "#b91c1c"
    INPUT_BG   = "#ffffff"

# ── Global CSS (theme-aware) ──────────────────────────────────────────────────
st.markdown(f"""
<style>

/* ══════════════════════════════════════════════
   BASE — backgrounds
══════════════════════════════════════════════ */
html, body {{ background:{BG} !important; }}

/* Main content area only — NOT the top header bar */
[data-testid="stMainBlockContainer"],
[data-testid="block-container"],
.main .block-container {{
    background:{BG} !important;
    color:{TEXT} !important;
    font-family: -apple-system,"Segoe UI",system-ui,sans-serif;
}}

/* Top header bar — keep it neutral so its own icons stay visible */
[data-testid="stHeader"],
[data-testid="stToolbar"],
header[data-testid="stHeader"] {{
    background:{BG} !important;
    border-bottom: 1px solid {BORDER} !important;
}}
/* Header icons / buttons — always visible */
[data-testid="stHeader"] button,
[data-testid="stHeader"] svg,
[data-testid="stToolbar"] button,
[data-testid="stToolbar"] svg {{
    color:{TEXT} !important;
    fill:{TEXT} !important;
}}

/* Sidebar */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {{
    background:{SIDEBAR} !important;
    border-right: 1px solid {BORDER} !important;
}}

/* ══════════════════════════════════════════════
   GLOBAL TEXT — main content only (NOT header toolbar)
══════════════════════════════════════════════ */
[data-testid="stMainBlockContainer"] h1,
[data-testid="stMainBlockContainer"] h2,
[data-testid="stMainBlockContainer"] h3,
[data-testid="stMainBlockContainer"] h4,
[data-testid="stMainBlockContainer"] h5,
[data-testid="stMainBlockContainer"] p,
[data-testid="stMainBlockContainer"] li,
[data-testid="stMainBlockContainer"] span:not(.torch-flame):not(.torch-label),
[data-testid="stMainBlockContainer"] label,
[data-testid="stMainBlockContainer"] .stMarkdown,
[data-testid="stMainBlockContainer"] .stMarkdown *,
[data-testid="stMainBlockContainer"] [data-testid="stText"],
[data-testid="stMainBlockContainer"] [data-testid="stCaptionContainer"] {{
    color:{TEXT} !important;
}}

/* Sidebar text — only direct content elements, not all divs */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span:not(.torch-flame):not(.torch-label),
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] .stMarkdown *,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] small {{
    color:{TEXT} !important;
    font-size:13.5px;
}}

/* ══════════════════════════════════════════════
   INPUTS — selectbox, text input, slider
══════════════════════════════════════════════ */
/* Selectbox trigger */
[data-testid="stSelectbox"] > div > div > div {{
    background:{BG2} !important;
    color:{TEXT} !important;
    border-color:{BORDER} !important;
}}
/* Selectbox dropdown option text */
[data-testid="stSelectbox"] span,
[data-testid="stSelectbox"] p {{
    color:{TEXT} !important;
}}
/* Text input */
[data-testid="stTextInput"] input,
[data-testid="stTextInput"] > div {{
    background:{INPUT_BG} !important;
    color:{TEXT} !important;
    border-color:{BORDER} !important;
}}
[data-testid="stTextInput"] input::placeholder {{
    color:{TEXT_MUT} !important;
}}
/* Multiselect box + tags */
[data-testid="stMultiSelect"] > div > div,
[data-testid="stMultiSelect"] > div > div > div {{
    background:{INPUT_BG} !important;
    color:{TEXT} !important;
    border-color:{BORDER} !important;
}}
[data-testid="stMultiSelect"] span {{
    color:{TEXT} !important;
}}
/* Selectbox inner value */
[data-testid="stSelectbox"] > div > div,
[data-testid="stSelectbox"] > div > div > div,
[data-testid="stSelectbox"] > div > div > div > div {{
    background:{INPUT_BG} !important;
    color:{TEXT} !important;
    border-color:{BORDER} !important;
}}
/* Slider track label */
[data-testid="stSlider"] p,
[data-testid="stSlider"] span,
[data-testid="stSlider"] [data-testid="stTickBarMin"],
[data-testid="stSlider"] [data-testid="stTickBarMax"] {{
    color:{TEXT} !important;
}}

/* ══════════════════════════════════════════════
   BUTTONS — standard st.button
══════════════════════════════════════════════ */
button[kind="secondary"],
button[kind="secondaryFormSubmit"],
[data-testid="baseButton-secondary"] {{
    background:{BG2} !important;
    color:{TEXT} !important;
    border:1px solid {BORDER} !important;
}}
button[kind="secondary"]:hover,
[data-testid="baseButton-secondary"]:hover {{
    background:{ACCENT} !important;
    color:#ffffff !important;
    border-color:{ACCENT} !important;
}}
button[kind="primary"],
[data-testid="baseButton-primary"] {{
    background:{ACCENT} !important;
    color:#ffffff !important;
    border:none !important;
}}
button[kind="primary"]:hover,
[data-testid="baseButton-primary"]:hover {{
    opacity:0.85 !important;
}}

/* ── Download button ── */
.stDownloadButton > button {{
    background:{BTN_BG} !important;
    color:{BTN_TX} !important;
    border:none !important;
    border-radius:7px !important;
    padding:8px 20px !important;
    font-size:13px !important;
    font-weight:600 !important;
}}
.stDownloadButton > button:hover {{
    opacity:.82 !important;
}}
.stDownloadButton > button * {{
    color:{BTN_TX} !important;
}}

/* ── Theme toggle (small emoji btn in sidebar top-right column) ── */
div[data-testid="stSidebar"] div[data-testid="column"]:last-child button {{
    background:{BG2} !important;
    color:{TEXT} !important;
    border:1px solid {BORDER} !important;
    border-radius:8px !important;
    font-size:18px !important;
    padding:4px !important;
    min-height:36px !important;
    transition:background .18s, transform .12s;
}}
div[data-testid="stSidebar"] div[data-testid="column"]:last-child button:hover {{
    background:{ACCENT} !important;
    color:#fff !important;
    border-color:{ACCENT} !important;
    transform:scale(1.1);
}}
div[data-testid="stSidebar"] div[data-testid="column"]:last-child button * {{
    color:{TEXT} !important;
}}
div[data-testid="stSidebar"] div[data-testid="column"]:last-child button:hover * {{
    color:#fff !important;
}}

/* ══════════════════════════════════════════════
   METRICS
══════════════════════════════════════════════ */
[data-testid="stMetricValue"]  {{ color:{ACCENT}   !important; }}
[data-testid="stMetricLabel"]  {{ color:{TEXT_MUT} !important; }}
[data-testid="stMetricDelta"]  {{ display:none; }}

/* ══════════════════════════════════════════════
   TABLES / DATAFRAMES
══════════════════════════════════════════════ */
[data-testid="stDataFrame"] {{
    border-radius:8px !important;
    background:{BG2} !important;
}}
[data-testid="stDataFrame"] th,
[data-testid="stDataFrame"] td {{
    color:{TEXT} !important;
    background:{BG2} !important;
}}

/* ══════════════════════════════════════════════
   TABS
══════════════════════════════════════════════ */
.stTabs [data-baseweb="tab"] {{
    font-size:13px; padding:8px 16px;
    color:{TEXT} !important;
}}
.stTabs [data-baseweb="tab-list"] {{
    background:{BG2} !important;
    border-bottom:1px solid {BORDER} !important;
}}
.stTabs [aria-selected="true"] {{
    color:{ACCENT} !important;
    border-bottom:2px solid {ACCENT} !important;
}}

/* ══════════════════════════════════════════════
   EXPANDERS
══════════════════════════════════════════════ */
[data-testid="stExpander"] {{
    background:{BG2} !important;
    border:1px solid {BORDER} !important;
    border-radius:8px;
}}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {{
    color:{TEXT} !important;
}}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] p,
[data-testid="stExpander"] [data-testid="stExpanderDetails"] span {{
    color:{TEXT} !important;
}}

/* ══════════════════════════════════════════════
   RADIO (Explore nav)
══════════════════════════════════════════════ */
[data-testid="stRadio"] label,
[data-testid="stRadio"] span {{
    color:{TEXT} !important;
}}
[data-testid="stRadio"] > div > label[data-baseweb="radio"] > div:first-child {{
    border-color:{ACCENT} !important;
}}

/* ══════════════════════════════════════════════
   ALERTS — info / success / warning / error
   Each has its own background+text so it stays
   readable in both light and dark mode.
══════════════════════════════════════════════ */
[data-testid="stAlert"] {{
    border-radius: 8px !important;
}}
/* info (st.info) */
[data-testid="stAlert"][data-baseweb="notification"][kind="info"],
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-info"]) {{
    background:{INFO_BG} !important;
    border-color:{INFO_TX} !important;
}}
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-info"]) p,
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-info"]) span {{
    color:{INFO_TX} !important;
}}
/* success (st.success) */
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-success"]) {{
    background:{SUCCESS_BG} !important;
    border-color:{SUCCESS_TX} !important;
}}
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-success"]) p,
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-success"]) span {{
    color:{SUCCESS_TX} !important;
}}
/* warning (st.warning) */
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-warning"]) {{
    background:{WARN_BG} !important;
    border-color:{WARN_TX} !important;
}}
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-warning"]) p,
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-warning"]) span {{
    color:{WARN_TX} !important;
}}
/* error (st.error) */
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-error"]) {{
    background:{ERR_BG} !important;
    border-color:{ERR_TX} !important;
}}
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-error"]) p,
div[data-testid="stAlert"]:has(svg[data-testid="stAlertIcon-error"]) span {{
    color:{ERR_TX} !important;
}}
/* Fallback: any alert text should not be invisible */
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div {{
    color: inherit !important;
}}

/* ══════════════════════════════════════════════
   CUSTOM COMPONENTS
══════════════════════════════════════════════ */
/* KPI cards */
.kpi-row {{ display:flex; gap:14px; margin-bottom:20px; }}
.kpi-card {{
    flex:1; background:{BG2}; border:1px solid {BORDER};
    border-radius:10px; padding:18px 20px 14px;
    box-shadow:0 1px 4px rgba(0,0,0,.1);
}}
.kpi-icon {{ font-size:22px; margin-bottom:4px; }}
.kpi-num  {{ font-size:28px; font-weight:800; color:{KPI_NUM} !important; line-height:1.1; }}
.kpi-lbl  {{ font-size:12px; color:{TEXT_MUT} !important; margin-top:3px; text-transform:uppercase; letter-spacing:.5px; }}

/* Page title */
.page-title {{
    font-size:22px; font-weight:700; color:{TITLE_COL} !important;
    margin-bottom:4px; letter-spacing:-0.4px;
}}

/* Sidebar brand */
.sidebar-brand {{
    font-size:17px !important; font-weight:700;
    color:{TITLE_COL} !important; padding:0 0 4px 0; letter-spacing:-0.3px;
}}
.sidebar-sub {{ font-size:11px; color:{TEXT_MUT} !important; margin-bottom:16px; }}

/* Filter section header */
.filter-header {{
    font-size:11px; font-weight:700; text-transform:uppercase;
    letter-spacing:1px; color:{TEXT_MUT} !important; margin:18px 0 6px 0;
}}

/* Info banner */
.info-banner {{
    background:{BANNER_BG}; border:1px solid {BANNER_BR};
    border-radius:8px; padding:10px 14px;
    font-size:13px; color:{BANNER_TX} !important; margin-bottom:14px;
}}
.info-banner, .info-banner * {{ color:{BANNER_TX} !important; }}

/* Section divider */
.section-divider {{ border:none; border-top:1px solid {DIV_COLOR}; margin:20px 0; }}

/* ══════════════════════════════════════════════
   ANIMATED TORCH (top-right badge)
══════════════════════════════════════════════ */
@keyframes flicker {{
  0%   {{ opacity:1;   transform:scale(1)   rotate(-2deg); }}
  25%  {{ opacity:.85; transform:scale(1.05) rotate(2deg);  }}
  50%  {{ opacity:1;   transform:scale(.97)  rotate(-1deg); }}
  75%  {{ opacity:.9;  transform:scale(1.03) rotate(1deg);  }}
  100% {{ opacity:1;   transform:scale(1)   rotate(-2deg); }}
}}
.torch-wrap {{
    position:fixed; top:12px; right:68px; z-index:9999;
    display:flex; align-items:center; gap:8px;
    background:{TORCH_BG}; border:1px solid {TORCH_BR};
    border-radius:30px; padding:5px 14px 5px 10px;
    box-shadow:0 2px 8px rgba(0,0,0,.14);
    pointer-events:none;
}}
.torch-flame {{ font-size:22px; animation:flicker 1.6s ease-in-out infinite; display:inline-block; }}
.torch-label {{ font-size:12px; font-weight:600; color:{TORCH_TX} !important; }}

</style>

<!-- Animated torch top-right -->
<div class="torch-wrap">
  <span class="torch-flame">🔥</span>
  <span class="torch-label">P28 · Olympic History</span>
</div>
""", unsafe_allow_html=True)

# ── Paths & data ─────────────────────────────────────────────────────────────
DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_data():
    df = pd.read_parquet(os.path.join(DIR, "athletes_clean.parquet"))
    df["Age_band"] = df["Age_band"].astype(str)
    return df

@st.cache_data
def load_agg():
    medals_cy   = pd.read_parquet(os.path.join(DIR, "medals_country_year.parquet"))
    leaderboard = pd.read_parquet(os.path.join(DIR, "medals_leaderboard.parquet"))
    women       = pd.read_parquet(os.path.join(DIR, "women_share_year.parquet"))
    bmi_sport   = pd.read_parquet(os.path.join(DIR, "bmi_sport.parquet"))
    phys_trend  = pd.read_parquet(os.path.join(DIR, "physical_trend.parquet"))
    india       = pd.read_parquet(os.path.join(DIR, "india_medals.parquet"))
    cs          = pd.read_parquet(os.path.join(DIR, "centre_spread.parquet"))
    return medals_cy, leaderboard, women, bmi_sport, phys_trend, india, cs

@st.cache_data
def load_insights():
    with open(os.path.join(DIR, "insights.json"), encoding="utf-8") as f:
        return json.load(f)

df = load_data()
medals_cy, leaderboard, women, bmi_sport, phys_trend, india, centre_spread = load_agg()
insights_data = load_insights()
MEDALS_COLORS = {"Gold":"#f59e0b","Silver":"#9ca3af","Bronze":"#b45309"}

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # ── Brand + theme toggle row ──────────────────────────────────────────────
    brand_col, toggle_col = st.columns([3, 1])
    with brand_col:
        st.markdown('<div class="sidebar-brand">🏅 P28 · Olympic History</div>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-sub">120 years · 1896 – 2016</div>', unsafe_allow_html=True)
    with toggle_col:
        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
        # Dark/Light toggle — rendered as a stylish button
        icon  = "🌙" if not st.session_state.dark_mode else "☀️"
        label = "Dark" if not st.session_state.dark_mode else "Light"
        if st.button(f"{icon}", help=f"Switch to {label} mode", key="theme_btn",
                     use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    st.markdown('<div class="filter-header">Filters</div>', unsafe_allow_html=True)

    # 1 Season
    sel_season = st.selectbox("🌍 Season", ["All","Summer","Winter"], key="season")

    # 2 Year range
    year_min, year_max = int(df["Year"].min()), int(df["Year"].max())
    sel_years = st.slider("📅 Year Range", year_min, year_max, (year_min, year_max), key="years")

    # 3 Sport
    sports_list = ["All"] + sorted(df["Sport"].unique().tolist())
    sel_sport = st.selectbox("🏃 Sport", sports_list, key="sport")

    # 4 Sex
    sel_sex_opt = st.selectbox("⚥ Sex", ["All","Male","Female"], key="sex")

    # 5 Country / NOC
    regions_list = ["All"] + sorted(df["region"].dropna().unique().tolist())
    sel_region = st.selectbox("🌐 Country / NOC", regions_list, key="region")

    st.markdown('<div class="filter-header">Explore</div>', unsafe_allow_html=True)
    page = st.radio(
        "navigate",
        ["🗂 Data Table", "📋 Profile", "📈 Distribution",
         "📐 Statistics", "🔗 Correlation", "📊 Visualisations",
         "💡 Insights", "🌍 Country", "🏅 Sport Explorer", "🔍 Athlete Search"],
        label_visibility="collapsed",
        key="page",
    )

    st.markdown("---")
    st.caption("Source: Kaggle — 120 Years of Olympic History  \nBuilt with IBM Bob 🤖")

# ── Filter helper ─────────────────────────────────────────────────────────────
def apply_filters(d: pd.DataFrame) -> pd.DataFrame:
    out = d.copy()
    if sel_season != "All":
        out = out[out["Season"] == sel_season]
    out = out[(out["Year"] >= sel_years[0]) & (out["Year"] <= sel_years[1])]
    if sel_sport != "All":
        out = out[out["Sport"] == sel_sport]
    if sel_sex_opt == "Male":
        out = out[out["Sex"] == "M"]
    elif sel_sex_opt == "Female":
        out = out[out["Sex"] == "F"]
    if sel_region != "All":
        out = out[out["region"] == sel_region]
    return out

dff = apply_filters(df)

# ── KPI row ───────────────────────────────────────────────────────────────────
def kpi_row(d: pd.DataFrame):
    athletes  = d["ID"].nunique()
    countries = d["NOC"].nunique()
    sports    = d["Sport"].nunique()
    medals    = d["Medal_won"].sum()
    st.markdown(f"""
    <div class="kpi-row">
      <div class="kpi-card">
        <div class="kpi-icon">🏃</div>
        <div class="kpi-num">{athletes:,}</div>
        <div class="kpi-lbl">Athletes</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-icon">🌍</div>
        <div class="kpi-num">{countries:,}</div>
        <div class="kpi-lbl">Countries</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-icon">🏃</div>
        <div class="kpi-num">{sports:,}</div>
        <div class="kpi-lbl">Sports</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-icon">🥇</div>
        <div class="kpi-num">{medals:,}</div>
        <div class="kpi-lbl">Medals</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Data Table
# ══════════════════════════════════════════════════════════════════════════════
if page == "🗂 Data Table":
    st.markdown('<div class="page-title">Data Table</div>', unsafe_allow_html=True)
    kpi_row(dff)

    st.markdown(
        '<div class="info-banner">ℹ️ One row represents one athlete competing in one Olympic event in one Games.</div>',
        unsafe_allow_html=True,
    )

    # Search bar
    search = st.text_input("🔍 Search athlete, team, sport or event", placeholder="e.g. Phelps, India, Swimming")

    TABLE_COLS = ["Name","Sex","Age","Height","Weight","Team","NOC","Games","Year","Season","City","Sport","Event"]
    display_df = dff[TABLE_COLS].copy().reset_index(drop=True)
    display_df.index += 1
    display_df.index.name = "Rank"

    if search:
        mask = display_df.apply(lambda col: col.astype(str).str.contains(search, case=False, na=False)).any(axis=1)
        display_df = display_df[mask]

    st.caption(f"Showing **{len(display_df):,}** rows")
    st.dataframe(display_df, use_container_width=True, height=460)

    # Download
    csv_bytes = display_df.reset_index().to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️  Download Filtered Data (CSV)",
        data=csv_bytes,
        file_name="olympic_filtered.csv",
        mime="text/csv",
    )

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Column Guide")
    col_guide = {
        "Name":"Full athlete name","Sex":"M or F","Age":"Age at Games (years)",
        "Height":"Height in cm","Weight":"Weight in kg","Team":"Country/team label",
        "NOC":"3-letter Olympic code","Games":"Year + Season","Year":"4-digit year",
        "Season":"Summer or Winter","City":"Host city","Sport":"Sport category",
        "Event":"Specific event",
    }
    st.table(pd.DataFrame(list(col_guide.items()), columns=["Column","Meaning"]))

    with st.expander("🗓 All Games & Host Cities"):
        games_list = df[["Year","Season","City"]].drop_duplicates().sort_values("Year")
        st.dataframe(games_list, use_container_width=True, height=420)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Profile
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Profile":
    st.markdown('<div class="page-title">Profile & Data Description</div>', unsafe_allow_html=True)
    kpi_row(dff)

    st.subheader("Column Profile")
    col_types = {
        "ID":"ID/key","Name":"free text","Sex":"categorical binary",
        "Age":"numeric continuous","Height":"numeric continuous","Weight":"numeric continuous",
        "Team":"categorical nominal","NOC":"categorical code","Games":"composite string",
        "Year":"numeric discrete","Season":"categorical binary","City":"categorical nominal",
        "Sport":"categorical nominal","Event":"categorical nominal",
        "Medal":"categorical ordinal","region":"categorical nominal",
        "BMI":"numeric continuous","Age_band":"ordinal band",
        "Medal_won":"binary flag","Medal_clean":"categorical nominal",
    }
    rows = []
    for col in dff.columns:
        try:
            miss = dff[col].isna().mean()*100
            uniq = dff[col].nunique(dropna=True)
            ex   = str(dff[col].dropna().iloc[0])[:30] if dff[col].notna().any() else "—"
            rows.append({"Column":col,"dtype":str(dff[col].dtype),
                         "Missing %":f"{miss:.1f}%","Unique":uniq,"Example":ex,
                         "Day-1 Type":col_types.get(col,"?")})
        except: pass
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Missing Values")
    miss_data = {c: dff[c].isna().mean()*100 for c in dff.columns if dff[c].isna().any()}
    miss_df = pd.DataFrame(list(miss_data.items()), columns=["Column","Missing %"]).sort_values("Missing %", ascending=False)
    fig = px.bar(miss_df, x="Column", y="Missing %", title="Missing % per Column",
                 color="Missing %", color_continuous_scale="Reds",
                 template=PLOT_TPL)
    fig.update_layout(height=320)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Numeric Summary")
        st.dataframe(dff[["Age","Height","Weight","BMI","Year"]].describe().T.round(2), use_container_width=True)
    with c2:
        st.subheader("Duplicate Check")
        exact = dff.duplicated().sum()
        id_ev = dff.duplicated(subset=["ID","Event","Year"]).sum()
        st.metric("Exact duplicate rows", f"{exact:,}")
        st.metric("Dups on (ID, Event, Year)", f"{id_ev:,}")

    st.subheader("Categorical Summary")
    st.dataframe(dff.select_dtypes("object").describe().T, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Distribution
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📈 Distribution":
    st.markdown('<div class="page-title">Distribution</div>', unsafe_allow_html=True)
    kpi_row(dff)

    num_col = st.selectbox("Select numeric column", ["Age","Height","Weight","BMI"])
    s = dff[num_col].dropna()

    sk = scipy_stats.skew(s)
    ku = scipy_stats.kurtosis(s)
    sk_label = "symmetric" if abs(sk)<0.5 else ("right-skewed" if sk>0 else "left-skewed")

    cs_cols = st.columns(7)
    for col_w, label, val in zip(cs_cols,
            ["Mean","Median","Std","IQR","Min","Max","Skew"],
            [s.mean(), s.median(), s.std(),
             s.quantile(.75)-s.quantile(.25),
             s.min(), s.max(), sk]):
        col_w.metric(label, f"{val:.1f}" if label != "Skew" else f"{val:.3f} ({sk_label})")

    fig = make_subplots(rows=1, cols=2, subplot_titles=["Histogram","Box Plot"])
    fig.add_trace(go.Histogram(x=s, nbinsx=50, name=num_col,
                               marker_color="#3b82f6", opacity=0.85), row=1, col=1)
    fig.add_vline(x=s.mean(), line_dash="dash", line_color="#1e3a5f",
                  annotation_text=f"Mean {s.mean():.1f}", row=1, col=1)
    fig.add_vline(x=s.median(), line_dash="dot", line_color="#ef4444",
                  annotation_text=f"Median {s.median():.1f}", row=1, col=1)
    fig.add_trace(go.Box(x=s, name=num_col, marker_color="#3b82f6", boxmean=True), row=1, col=2)
    fig.update_layout(title=f"{num_col} Distribution", showlegend=False, height=380, template=PLOT_TPL)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader(f"{num_col}: Medallists vs Non-Medallists")
    fig2 = go.Figure()
    fig2.add_trace(go.Histogram(x=dff[dff["Medal_won"]==0][num_col].dropna(),
                                name="No Medal", opacity=0.6, histnorm="probability density",
                                marker_color="#3b82f6"))
    fig2.add_trace(go.Histogram(x=dff[dff["Medal_won"]==1][num_col].dropna(),
                                name="Medallist", opacity=0.75, histnorm="probability density",
                                marker_color="#f97316"))
    fig2.update_layout(barmode="overlay", height=360, template=PLOT_TPL,
                       title=f"{num_col}: Medallists vs Non-Medallists")
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Outliers (IQR Rule)")
    q1,q3 = s.quantile(.25), s.quantile(.75)
    iqr = q3-q1
    base_cols = ["Name","Sex","Age","Height","Weight","Sport","Year"]
    extra = [num_col] if num_col not in base_cols else []
    outliers = dff[(dff[num_col]<q1-1.5*iqr)|(dff[num_col]>q3+1.5*iqr)][base_cols + extra]
    st.caption(f"{len(outliers):,} IQR outliers")
    st.dataframe(outliers.head(30), use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Categorical Distribution")
    cat_col = st.selectbox("Select categorical column",
                           ["Sex","Season","Medal_clean","Age_band","Sport"])
    vc = dff[cat_col].value_counts().reset_index()
    vc.columns = [cat_col,"Count"]
    vc["Pct"] = (vc["Count"]/vc["Count"].sum()*100).round(1)
    if len(vc) > 15:
        top15 = vc.head(15).copy()
        other_n = vc.iloc[15:]["Count"].sum()
        top15 = pd.concat([top15, pd.DataFrame([{cat_col:"Other","Count":other_n,"Pct":round(other_n/vc["Count"].sum()*100,1)}])])
        vc = top15
    fig3 = px.bar(vc, x=cat_col, y="Count", text="Pct", title=f"{cat_col} Distribution",
                  color="Count", color_continuous_scale="Blues", template=PLOT_TPL)
    fig3.update_traces(texttemplate="%{text}%", textposition="outside")
    fig3.update_layout(height=380)
    st.plotly_chart(fig3, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Statistics
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📐 Statistics":
    st.markdown('<div class="page-title">Statistics</div>', unsafe_allow_html=True)
    kpi_row(dff)

    st.subheader("Group Summary by Sex")
    grp = dff.groupby("Sex")[["Age","Height","Weight","BMI"]].agg(["mean","median","std","count"]).round(2)
    st.dataframe(grp, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("95% Confidence Interval — Mean Age")
    s_age = dff["Age"].dropna()
    if len(s_age) > 1:
        mean_a = s_age.mean()
        se_a   = scipy_stats.sem(s_age)
        ci     = scipy_stats.t.interval(0.95, df=len(s_age)-1, loc=mean_a, scale=se_a)
        c1,c2,c3 = st.columns(3)
        c1.metric("Mean Age", f"{mean_a:.2f}")
        c2.metric("95% CI Lower", f"{ci[0]:.3f}")
        c3.metric("95% CI Upper", f"{ci[1]:.3f}")

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("t-Test: Medallist vs Non-Medallist Height by Sport")
    sport_sel = st.selectbox("Sport", sorted(dff["Sport"].unique()), index=0, key="ttest_sport")
    sub_sport = dff[(dff["Sport"]==sport_sel) & dff["Height"].notna()]
    m_h  = sub_sport[sub_sport["Medal_won"]==1]["Height"]
    nm_h = sub_sport[sub_sport["Medal_won"]==0]["Height"]
    if len(m_h) > 10 and len(nm_h) > 10:
        t, p = scipy_stats.ttest_ind(m_h, nm_h, equal_var=False)
        d_eff = (m_h.mean()-nm_h.mean()) / np.sqrt((m_h.std()**2+nm_h.std()**2)/2)
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Medallist Height", f"{m_h.mean():.1f} cm")
        c2.metric("Non-medal Height", f"{nm_h.mean():.1f} cm")
        c3.metric("t / p-value", f"{t:.2f} / {p:.4f}")
        c4.metric("Cohen's d", f"{d_eff:.3f}")
        verdict = "Significant difference" if p < 0.05 else "No significant difference"
        st.info(f"**{verdict}** (p {'<' if p<0.05 else '>='} 0.05)")
    else:
        st.warning("Not enough medal rows for this sport with current filters.")

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Chi-Square: Sex vs Medal")
    ct = pd.crosstab(dff["Sex"], dff["Medal_won"])
    if ct.shape == (2,2):
        chi2, p_chi, dof, _ = scipy_stats.chi2_contingency(ct)
        n_tot = ct.values.sum()
        cv = np.sqrt(chi2/(n_tot*(min(ct.shape)-1)))
        c1,c2,c3 = st.columns(3)
        c1.metric("chi²", f"{chi2:.1f}")
        c2.metric("p-value", f"{p_chi:.2e}")
        c3.metric("Cramer's V", f"{cv:.4f} (weak)")
        st.dataframe(
            pd.crosstab(dff["Sex"], dff["Medal_won"], normalize="index").round(3)*100,
            use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Centre & Spread Table")
    st.dataframe(centre_spread, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Correlation
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔗 Correlation":
    st.markdown('<div class="page-title">Correlation</div>', unsafe_allow_html=True)
    kpi_row(dff)

    num_cols = ["Age","Height","Weight","BMI","Year","Medal_won"]
    sub = dff[num_cols].dropna()
    method = st.radio("Method", ["pearson","spearman"], horizontal=True)
    corr = sub.corr(method=method).round(3)

    fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1,
                    title=f"{method.capitalize()} Correlation Heatmap", aspect="auto",
                    template=PLOT_TPL)
    fig.update_layout(height=440)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 10 Pairs by |r|")
    pairs = []
    cols = corr.columns.tolist()
    for i in range(len(cols)):
        for j in range(i+1, len(cols)):
            r = corr.iloc[i,j]
            pairs.append({"Col1":cols[i],"Col2":cols[j],"r":r,"|r|":abs(r)})
    pairs_df = pd.DataFrame(pairs).sort_values("|r|", ascending=False)
    st.dataframe(pairs_df.head(10).round(3), use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Scatter Plot")
    c1,c2,c3 = st.columns(3)
    x_col     = c1.selectbox("X axis", num_cols, index=1)
    y_col     = c2.selectbox("Y axis", num_cols, index=2)
    color_col = c3.selectbox("Colour by", ["Sex","Season","Medal_clean"], index=0)
    sample_sc = dff[[x_col,y_col,color_col]].dropna().sample(min(3000,len(dff)), random_state=42)
    fig_sc = px.scatter(sample_sc, x=x_col, y=y_col, color=color_col,
                        opacity=0.4, trendline="ols",
                        title=f"{x_col} vs {y_col}",
                        template=PLOT_TPL)
    fig_sc.update_layout(height=420)
    st.plotly_chart(fig_sc, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Height vs Weight by Sport")
    sports_sel = st.multiselect("Sports", sorted(dff["Sport"].unique()),
                                default=["Athletics","Swimming","Gymnastics","Weightlifting"])
    sub_sp = dff[dff["Sport"].isin(sports_sel) & dff["Height"].notna() & dff["Weight"].notna()]
    fig_hw = px.scatter(sub_sp, x="Height", y="Weight", color="Sport",
                        opacity=0.4, facet_col="Sex", trendline="ols",
                        title="Height vs Weight by Sport & Sex",
                        template=PLOT_TPL)
    fig_hw.update_layout(height=440)
    st.plotly_chart(fig_hw, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Visualisations
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Visualisations":
    st.markdown('<div class="page-title">Visualisations</div>', unsafe_allow_html=True)
    kpi_row(dff)

    # 1 Women participation line
    st.subheader("Women's Participation Over Time (Summer Games)")
    summer_w = women[women["Season"]=="Summer"].copy()
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(x=summer_w["Year"], y=summer_w["Women_pct"],
                              mode="lines+markers", name="Women %",
                              line=dict(color="#f97316", width=3),
                              hovertemplate="Year: %{x}<br>Women: %{y}%"))
    fig1.add_hline(y=50, line_dash="dash", line_color="#9ca3af",
                   annotation_text="50% parity")
    fig1.update_layout(title="Women's Share of Summer Olympic Athletes (1896–2016)",
                       xaxis_title="Year", yaxis_title="% Female Athletes",
                       height=380, template=PLOT_TPL)
    st.plotly_chart(fig1, use_container_width=True)

    # 2 Physical trend
    st.subheader("Average Age, Height & Weight Trend (Summer Games)")
    summer_phys = phys_trend[phys_trend["Season"]=="Summer"]
    fig2 = make_subplots(rows=1, cols=3,
                         subplot_titles=["Mean Age","Mean Height (cm)","Mean Weight (kg)"])
    for col, row, c_idx in [("Mean_Age",1,1),("Mean_Height",1,2),("Mean_Weight",1,3)]:
        fig2.add_trace(go.Scatter(x=summer_phys["Year"], y=summer_phys[col],
                                  mode="lines+markers",
                                  line=dict(color="#3b82f6", width=2)), row=row, col=c_idx)
    fig2.update_layout(height=360, showlegend=False,
                       title="Physical Attributes of Summer Athletes Over Time",
                       template=PLOT_TPL)
    st.plotly_chart(fig2, use_container_width=True)

    # 3 Medal leaderboard
    st.subheader("Top 20 Countries — All-Time Medal Count")
    top20 = leaderboard.head(20)
    fig3 = go.Figure()
    for medal, color in [("Bronze","#b45309"),("Silver","#9ca3af"),("Gold","#f59e0b")]:
        fig3.add_trace(go.Bar(name=medal, x=top20["region"], y=top20[medal],
                              marker_color=color))
    fig3.update_layout(barmode="stack", title="Top 20 Countries — All-Time Medals",
                       xaxis_tickangle=-40, height=440, template=PLOT_TPL)
    st.plotly_chart(fig3, use_container_width=True)

    # 4 India medals bar
    st.subheader("India — Medals by Sport")
    india_sport = india.groupby(["Sport","Medal_clean"]).size().reset_index(name="Count")
    fig4 = px.bar(india_sport, x="Sport", y="Count", color="Medal_clean",
                  color_discrete_map=MEDALS_COLORS, barmode="stack",
                  title="India's Olympic Medals by Sport",
                  category_orders={"Medal_clean":["Gold","Silver","Bronze"]},
                  template=PLOT_TPL)
    fig4.update_layout(xaxis_tickangle=-40, height=420)
    st.plotly_chart(fig4, use_container_width=True)

    # 5 India trend
    st.subheader("India — Medal Trend by Games")
    india_yr = india.groupby("Year")["Medal_won"].sum().reset_index(name="Medals")
    fig5 = px.line(india_yr, x="Year", y="Medals", markers=True,
                   title="India's Total Medals per Games",
                   color_discrete_sequence=["#22c55e"], template=PLOT_TPL)
    fig5.update_layout(height=350)
    st.plotly_chart(fig5, use_container_width=True)

    # 6 BMI per sport
    st.subheader("BMI by Sport")
    fig6 = px.bar(bmi_sport.sort_values("Median_BMI", ascending=False).head(30),
                  x="Sport", y="Median_BMI", color="Median_BMI",
                  color_continuous_scale="RdYlGn_r",
                  title="Median BMI by Sport (Top 30)",
                  template=PLOT_TPL)
    fig6.update_layout(xaxis_tickangle=-50, height=440)
    st.plotly_chart(fig6, use_container_width=True)

    # 7 Medal trend by country
    st.subheader("Medal Trend by Country & Season")
    _country_opts = sorted(leaderboard["region"].head(20).tolist())
    _defaults = [c for c in ["USA","Russia","China","UK"] if c in _country_opts]
    sel_countries = st.multiselect("Countries", _country_opts, default=_defaults)
    sel_seas_viz = st.radio("Season ", ["Summer","Winter","Both"], horizontal=True)
    sub_trend = medals_cy[medals_cy["region"].isin(sel_countries)]
    if sel_seas_viz != "Both":
        sub_trend = sub_trend[sub_trend["Season"]==sel_seas_viz]
    fig7 = px.line(sub_trend, x="Year", y="Total", color="region",
                   facet_col="Season" if sel_seas_viz=="Both" else None,
                   markers=True, title="Medal Trend by Country",
                   labels={"Total":"Total Medals"}, template=PLOT_TPL)
    fig7.update_layout(height=420)
    st.plotly_chart(fig7, use_container_width=True)

    # 8 Height vs Weight scatter
    st.subheader("Height vs Weight — Interactive Scatter")
    sports_sc = st.multiselect("Filter sports",
                               sorted(dff["Sport"].unique()),
                               default=["Athletics","Swimming","Gymnastics"])
    sub8 = dff[dff["Sport"].isin(sports_sc) & dff["Height"].notna() & dff["Weight"].notna()]
    fig8 = px.scatter(sub8, x="Height", y="Weight", color="Sport",
                      facet_col="Sex", opacity=0.5,
                      hover_data=["Name","Age","Medal_clean"],
                      title="Height vs Weight by Sport",
                      template=PLOT_TPL)
    fig8.update_layout(height=460)
    st.plotly_chart(fig8, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Insights
# ══════════════════════════════════════════════════════════════════════════════
elif page == "💡 Insights":
    st.markdown('<div class="page-title">Insights & Conclusion</div>', unsafe_allow_html=True)
    kpi_row(dff)

    for ins in insights_data["insights"]:
        with st.expander(f"#{ins['rank']}  {ins['title']}  —  {ins['number']}", expanded=True):
            st.markdown(f"**Detail:** {ins['detail']}")
            st.success(f"**So what?** {ins['so_what']}")

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Answer to Project Question")
    st.info(insights_data["conclusion"]["answer_to_project_question"])
    st.subheader("Most Important Factor")
    st.warning(insights_data["conclusion"]["single_most_important_factor"])
    st.subheader("Recommendations")
    for r in insights_data["conclusion"]["recommendations"]:
        st.markdown(f"- {r}")
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Limitations")
    for l in insights_data["limitations"]:
        st.markdown(f"- {l}")
    st.subheader("Next Steps")
    for n in insights_data["next_steps"]:
        st.markdown(f"- {n}")
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.subheader("Plain-English Conclusion")
    st.markdown(insights_data["conclusion"]["plain_english"])

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Country
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🌍 Country":
    st.markdown('<div class="page-title">Country Explorer</div>', unsafe_allow_html=True)

    country = st.selectbox("Select Country", sorted(leaderboard["region"].tolist()), index=0)
    sub_c   = dff[dff["region"]==country]
    sub_c_m = sub_c[sub_c["Medal_won"]==1].drop_duplicates(subset=["ID","Event","Year"])

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Entries",   f"{len(sub_c):,}")
    c2.metric("Unique Athletes", f"{sub_c['ID'].nunique():,}")
    c3.metric("Total Medals",    f"{len(sub_c_m):,}")
    if len(sub_c) > 0:
        c4.metric("Medal Rate",  f"{len(sub_c_m)/max(len(sub_c),1)*100:.1f}%")

    if len(sub_c_m) > 0:
        sport_m = sub_c_m.groupby(["Sport","Medal_clean"]).size().reset_index(name="Count")
        fig_c1 = px.bar(sport_m, x="Sport", y="Count", color="Medal_clean",
                        color_discrete_map=MEDALS_COLORS, barmode="stack",
                        title=f"{country} — Medals by Sport", template=PLOT_TPL)
        fig_c1.update_layout(xaxis_tickangle=-40, height=420)
        st.plotly_chart(fig_c1, use_container_width=True)

        yr_m = sub_c_m.groupby("Year")["Medal_won"].sum().reset_index(name="Medals")
        fig_c2 = px.line(yr_m, x="Year", y="Medals", markers=True,
                         title=f"{country} — Medals per Games", template=PLOT_TPL)
        st.plotly_chart(fig_c2, use_container_width=True)

        st.subheader("Top Athletes")
        top_ath = (sub_c_m.groupby("Name")["Medal_won"].sum()
                   .reset_index().sort_values("Medal_won", ascending=False).head(10))
        st.dataframe(top_ath, use_container_width=True)
    else:
        st.info("No medals found for this country with current filters.")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Sport Explorer
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏅 Sport Explorer":
    st.markdown('<div class="page-title">Sport Explorer</div>', unsafe_allow_html=True)

    sport = st.selectbox("Select Sport", sorted(dff["Sport"].unique()))
    sub_s = dff[dff["Sport"]==sport]

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Entries",    f"{len(sub_s):,}")
    c2.metric("Athletes",   f"{sub_s['ID'].nunique():,}")
    c3.metric("Countries",  f"{sub_s['NOC'].nunique():,}")
    c4.metric("Events",     f"{sub_s['Event'].nunique():,}")

    st.subheader("Physique by Sex")
    st.dataframe(sub_s.groupby("Sex")[["Age","Height","Weight","BMI"]].describe().T.round(2),
                 use_container_width=True)

    sub_hw = sub_s.dropna(subset=["Height","Weight"])
    fig_s = px.scatter(sub_hw, x="Height", y="Weight", color="Sex",
                       opacity=0.5, trendline="ols",
                       hover_data=["Name","Age","Medal_clean"],
                       title=f"{sport} — Height vs Weight",
                       color_discrete_map={"M":"#3b82f6","F":"#f97316"},
                       template=PLOT_TPL)
    st.plotly_chart(fig_s, use_container_width=True)

    yr_s = sub_s.drop_duplicates(subset=["ID","Year"]).groupby(["Year","Sex"]).size().reset_index(name="Athletes")
    fig_st = px.line(yr_s, x="Year", y="Athletes", color="Sex", markers=True,
                     title=f"{sport} — Athletes per Games",
                     color_discrete_map={"M":"#3b82f6","F":"#f97316"},
                     template=PLOT_TPL)
    st.plotly_chart(fig_st, use_container_width=True)

    st.subheader("Top Countries by Medals")
    sport_country = (sub_s[sub_s["Medal_won"]==1]
                     .drop_duplicates(subset=["ID","Event","Year"])
                     .groupby("region")["Medal_won"].sum()
                     .reset_index().sort_values("Medal_won", ascending=False).head(15))
    fig_sc2 = px.bar(sport_country, x="region", y="Medal_won",
                     title=f"Top Countries — {sport} Medals",
                     labels={"Medal_won":"Medals"},
                     color="Medal_won", color_continuous_scale="Blues",
                     template=PLOT_TPL)
    st.plotly_chart(fig_sc2, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE — Athlete Search
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔍 Athlete Search":
    st.markdown('<div class="page-title">Athlete Search</div>', unsafe_allow_html=True)

    name_query = st.text_input("🔍 Search athlete name", placeholder="e.g. Phelps, Bindra, Saina")
    if name_query:
        results = df[df["Name"].str.contains(name_query, case=False, na=False)]
        st.caption(f"Found **{results['ID'].nunique():,}** athletes matching '{name_query}'")
        st.dataframe(
            results[["ID","Name","Sex","Age","Height","Weight","Team",
                      "Year","Season","Sport","Event","Medal_clean","region"]],
            use_container_width=True, height=360)
        if len(results) > 0:
            athlete_name = st.selectbox("Select athlete for details", results["Name"].unique())
            athlete_rows = df[df["Name"]==athlete_name]
            st.subheader(f"Career: {athlete_name}")
            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Country", athlete_rows["region"].iloc[0])
            c2.metric("Sex",     athlete_rows["Sex"].iloc[0])
            c3.metric("Games",   athlete_rows["Year"].nunique())
            c4.metric("Medals",  int(athlete_rows["Medal_won"].sum()))
            st.dataframe(
                athlete_rows[["Year","City","Sport","Event","Medal_clean","Age","Height","Weight"]]
                .sort_values("Year"),
                use_container_width=True)
    else:
        st.markdown(
            '<div class="info-banner">ℹ️ Type an athlete name above — e.g. <b>Phelps</b>, <b>Bindra</b>, <b>Usain Bolt</b></div>',
            unsafe_allow_html=True)
