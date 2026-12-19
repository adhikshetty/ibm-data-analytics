"""
P28 Olympic History — Streamlit Dashboard
==========================================
Run:  streamlit run app.py
"""
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats as scipy_stats
import base64
import os, json, warnings
warnings.filterwarnings("ignore")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="P28 · Olympic History",
    page_icon="🏅",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sports theme ──────────────────────────────────────────────────────────────
BG = "#eaf5fa"
BG2 = "#ffffff"
SIDEBAR = "#f4f7fb"
SIDEBAR_TEXT = "#172b43"
SIDEBAR_MUTED = "#738397"
BORDER = "#d5e5ee"
TEXT = "#17314a"
TEXT_MUT = "#627b8c"
ACCENT = "#1684a5"
GOLD = "#e4b64d"
KPI_NUM = "#102a43"
TITLE_COL = "#102a43"
BANNER_BG = "#e3f3f9"
BANNER_BR = "#b8dce9"
BANNER_TX = "#24536a"
DIV_COLOR = "#d5e5ee"
BTN_BG = "#145f7a"
BTN_TX = "#ffffff"
PLOT_TPL = "plotly_white"
INFO_BG = "#eaf5fb"; INFO_TX = "#24536a"
SUCCESS_BG = "#edf8f0"; SUCCESS_TX = "#23623a"
WARN_BG = "#fff7e2"; WARN_TX = "#765411"
ERR_BG = "#fff0ef"; ERR_TX = "#8b2f2c"
INPUT_BG = "#ffffff"

# ── Global CSS (theme-aware) ──────────────────────────────────────────────────
st.markdown(f"""
<style>

/* ══════════════════════════════════════════════
   BASE — backgrounds
══════════════════════════════════════════════ */
.stApp {{
    --primary-color:{ACCENT};
    --dashboard-header-height:140px;
    color-scheme:light;
    background:{BG} !important;
    color:{TEXT} !important;
}}
html, body {{ background:{BG} !important; }}

/* Main content area only — NOT the top header bar */
[data-testid="stMainBlockContainer"],
[data-testid="block-container"],
.main .block-container {{
    background:{BG} !important;
    color:{TEXT} !important;
    font-family: -apple-system,"Segoe UI",system-ui,sans-serif;
    max-width: 1500px;
}}
[data-testid="stMainBlockContainer"] {{
    padding-top:calc(var(--dashboard-header-height) - 16px) !important;
}}

/* Top header bar — keep it neutral so its own icons stay visible */
[data-testid="stHeader"],
header[data-testid="stHeader"] {{
    position:fixed !important;
    top:12px !important;
    left:24px !important;
    right:24px !important;
    width:auto !important;
    height:124px !important;
    z-index:1000 !important;
    box-sizing:border-box;
    background:linear-gradient(110deg, #ffffff 0%, #f4f8fc 100%) !important;
    border:1px solid #d8e2ec !important;
    border-radius:16px !important;
    box-shadow:0 10px 24px rgba(16,42,67,.12) !important;
    transition:transform .28s ease, opacity .28s ease !important;
}}
html.dashboard-header-hidden [data-testid="stHeader"] {{
    transform:translateY(-160px) !important;
    opacity:0 !important;
    pointer-events:none !important;
}}
[data-testid="stHeader"]::before {{
    content:"";
    position:absolute;
    top:0;
    left:0;
    right:0;
    height:6px;
    border-radius:16px 16px 0 0;
    background:linear-gradient(90deg, #0789c8 0 20%, #f6b93b 20% 40%, #101820 40% 60%, #078d59 60% 80%, #e63754 80% 100%);
    pointer-events:none;
}}
[data-testid="stToolbar"] {{
    position:absolute !important;
    top:0 !important;
    left:0 !important;
    right:0 !important;
    width:auto !important;
    background:transparent !important;
    height:56px !important;
}}
[data-testid="stThemeSwitcher"] {{
    display:none !important;
}}
/* Header icons / buttons — always visible */
[data-testid="stHeader"] button,
[data-testid="stHeader"] svg,
[data-testid="stToolbar"] button,
[data-testid="stToolbar"] svg {{
    color:{TEXT} !important;
    fill:{TEXT} !important;
}}
.app-header-brand {{
    position:fixed;
    top:42px;
    left:42px;
    right:260px;
    z-index:1001;
    display:flex;
    align-items:center;
    gap:18px;
    height:72px;
    pointer-events:none;
    transition:transform .28s ease, opacity .28s ease;
}}
html.dashboard-header-hidden .app-header-brand {{
    transform:translateY(-180px);
    opacity:0;
}}
.app-header-brand img {{
    display:block;
    width:112px;
    height:68px;
    flex:0 0 auto;
    object-fit:contain;
}}
.app-header-copy {{
    min-width:0;
}}
.app-header-title {{
    overflow:hidden;
    color:{TITLE_COL} !important;
    font-size:clamp(21px, 2.4vw, 28px);
    font-weight:800;
    letter-spacing:-.6px;
    line-height:1.2;
    text-overflow:ellipsis;
    white-space:nowrap;
}}
.app-header-subtitle {{
    margin-top:5px;
    overflow:hidden;
    color:{TEXT_MUT} !important;
    font-size:15px;
    line-height:1.35;
    text-overflow:ellipsis;
    white-space:nowrap;
}}
.app-header-period {{
    position:fixed;
    top:78px;
    right:48px;
    z-index:1001;
    display:flex;
    align-items:center;
    gap:8px;
    padding:9px 14px;
    border-radius:999px;
    background:#111827;
    color:#ffffff !important;
    font-size:12px;
    font-weight:700;
    letter-spacing:.2px;
    white-space:nowrap;
    pointer-events:none;
    transition:transform .28s ease, opacity .28s ease;
}}
html.dashboard-header-hidden .app-header-period {{
    transform:translateY(-180px);
    opacity:0;
}}
.app-header-period svg {{
    width:16px;
    height:16px;
    flex:0 0 auto;
}}

/* Sidebar */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {{
    background:{SIDEBAR} !important;
    color:{SIDEBAR_TEXT} !important;
    border-right: 1px solid {BORDER} !important;
}}
[data-testid="stSidebar"] {{
    top:var(--dashboard-header-height) !important;
    height:calc(100vh - var(--dashboard-header-height)) !important;
    transition:top .28s ease, height .28s ease;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] {{
    left:12px !important;
    top:0 !important;
    height:100vh !important;
    width:96px !important;
    min-width:96px !important;
    max-width:96px !important;
    background:transparent !important;
    border:0 !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] {{
    position:fixed !important;
    left:12px !important;
    right:auto !important;
    top:var(--dashboard-header-height) !important;
    height:calc(100vh - var(--dashboard-header-height)) !important;
    width:96px !important;
    min-width:96px !important;
    max-width:96px !important;
    transform:none !important;
    background:transparent !important;
    border:0 !important;
    z-index:999 !important;
}}
html.dashboard-header-hidden:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] {{
    top:0 !important;
    height:100vh !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] > div:first-child {{
    width:96px !important;
    min-width:96px !important;
    max-width:96px !important;
    position:relative !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stMain"] {{
    width:calc(100% - 108px) !important;
    margin-left:108px !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) button[data-testid="stExpandSidebarButton"] {{
    display:none !important;
}}
[data-testid="stSidebarUserContent"] {{
    transform:translateY(-60px);
}}
[data-testid="stSidebarHeader"] {{
    position:relative !important;
    z-index:3 !important;
}}
.st-key-expand_icon_rail {{
    display:none !important;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] > div:first-child,
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] > div:first-child {{
    overflow:hidden !important;
    border:1px solid rgba(48,204,105,.72) !important;
    border-radius:24px !important;
    background:rgba(16,21,22,.94) !important;
    box-shadow:0 12px 30px rgba(0,0,0,.32), inset 0 0 18px rgba(255,255,255,.035),
        0 0 14px rgba(48,204,105,.10) !important;
    backdrop-filter:blur(14px);
}}
html.dashboard-header-hidden [data-testid="stSidebarUserContent"],
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebarUserContent"] {{
    overflow-x:hidden !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebarUserContent"] {{
    width:100% !important;
    min-width:0 !important;
    height:calc(100% - 16px) !important;
    max-height:calc(100% - 16px) !important;
    overflow-y:auto !important;
    scrollbar-width:none;
}}
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebarUserContent"]::-webkit-scrollbar {{
    display:none;
}}
html.dashboard-header-hidden [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"],
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {{
    align-items:center !important;
    gap:10px !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {{
    gap:6px !important;
}}
html.dashboard-header-hidden [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] > :not([class*="st-key-nav_"]):not([class*="st-key-expand_icon_rail"]):not(:has(.explore-nav-heading)),
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] > :not([class*="st-key-nav_"]):not([class*="st-key-expand_icon_rail"]):not(:has(.explore-nav-heading)) {{
    display:none !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) .st-key-expand_icon_rail {{
    display:flex !important;
    justify-content:center !important;
    width:100% !important;
    margin-top:10px !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) .st-key-expand_icon_rail button {{
    display:flex !important;
    align-items:center !important;
    justify-content:center !important;
    width:36px !important;
    min-width:36px !important;
    max-width:36px !important;
    min-height:36px !important;
    padding:0 !important;
    border:0 !important;
    border-radius:10px !important;
    background:transparent !important;
    box-shadow:none !important;
    color:#d5dfd9 !important;
    font-size:15px !important;
    font-weight:800 !important;
    letter-spacing:-2px !important;
    transition:transform .16s ease, background .16s ease, color .16s ease !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) .st-key-expand_icon_rail button:hover {{
    transform:translateX(1px);
    background:rgba(48,204,105,.14) !important;
    color:#39d979 !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) .st-key-expand_icon_rail button:active {{
    transform:scale(.94);
}}
html:has(button[data-testid="stExpandSidebarButton"]) .st-key-expand_icon_rail button:focus-visible {{
    outline:2px solid #39d979 !important;
    outline-offset:2px !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) .st-key-expand_icon_rail button p {{
    margin:0 !important;
    color:#d5dfd9 !important;
    font-size:15px !important;
    font-weight:800 !important;
    letter-spacing:-2px !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] > div:first-child::before {{
    position:absolute;
    top:14px;
    left:calc(50% - 17px);
    z-index:2;
    width:7px;
    height:7px;
    border-radius:50%;
    background:#f87171;
    box-shadow:20px 0 #facc15, 40px 0 #35d879;
    content:"";
    pointer-events:none;
}}
html.dashboard-header-hidden .explore-nav-heading,
html:has(button[data-testid="stExpandSidebarButton"]) .explore-nav-heading {{
    justify-content:center;
    margin:10px 0 18px;
}}
html:has(button[data-testid="stExpandSidebarButton"]) .explore-nav-heading {{
    margin-top:12px;
}}
html.dashboard-header-hidden .explore-nav-heading img,
html:has(button[data-testid="stExpandSidebarButton"]) .explore-nav-heading img {{
    width:48px;
    height:34px;
}}
html.dashboard-header-hidden .explore-nav-heading span,
html:has(button[data-testid="stExpandSidebarButton"]) .explore-nav-heading span {{
    display:none;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] [class*="st-key-nav_"],
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] {{
    display:flex !important;
    justify-content:center !important;
    width:100% !important;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] [class*="st-key-nav_"] button,
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] button {{
    position:relative !important;
    display:flex !important;
    align-items:center !important;
    justify-content:center !important;
    width:54px !important;
    min-width:54px !important;
    max-width:54px !important;
    min-height:48px !important;
    padding:0 !important;
    gap:0 !important;
    border:1px solid transparent !important;
    border-radius:15px !important;
    background:transparent !important;
    box-shadow:none !important;
    color:#d5dfd9 !important;
}}
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] button {{
    min-height:40px !important;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] [class*="st-key-nav_"] button [data-testid="stMarkdownContainer"],
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] button [data-testid="stMarkdownContainer"] {{
    display:none !important;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] [class*="st-key-nav_"] button [data-testid="stIconMaterial"],
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] button [data-testid="stIconMaterial"] {{
    width:23px !important;
    height:23px !important;
    font-size:23px !important;
    color:#d5dfd9 !important;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] [class*="st-key-nav_"] button span,
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] button span {{
    color:#d5dfd9 !important;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"],
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] {{
    border-color:rgba(48,204,105,.32) !important;
    background:rgba(48,204,105,.14) !important;
    box-shadow:0 0 18px rgba(48,204,105,.13) !important;
    color:#39d979 !important;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] span,
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] span {{
    color:#39d979 !important;
}}
html.dashboard-header-hidden [data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"]::before,
html:has(button[data-testid="stExpandSidebarButton"]) [data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"]::before {{
    position:absolute;
    top:50%;
    left:-10px;
    width:3px;
    height:24px;
    border-radius:999px;
    background:#39d979;
    box-shadow:0 0 10px rgba(57,217,121,.7);
    content:"";
    transform:translateY(-50%);
}}

/* Keep the sidebar collapse control clear and easy to reach */
[data-testid="stSidebarCollapseButton"] {{
    display:flex !important;
    visibility:visible !important;
    opacity:1 !important;
}}
[data-testid="stSidebarCollapseButton"] button {{
    display:flex !important;
    align-items:center !important;
    justify-content:center !important;
    width:36px !important;
    height:36px !important;
    min-width:36px !important;
    padding:0 !important;
    border:1px solid rgba(255,255,255,.28) !important;
    border-radius:11px !important;
    background:linear-gradient(145deg,{ACCENT},#0f617d) !important;
    box-shadow:0 5px 13px rgba(16,42,67,.24) !important;
    color:#ffffff !important;
    font-size:0 !important;
    font-weight:900 !important;
    line-height:1 !important;
    transition:transform .16s ease, box-shadow .16s ease, background .16s ease !important;
}}
[data-testid="stSidebarCollapseButton"] button svg {{
    display:none !important;
}}
html [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button [data-testid="stIconMaterial"] {{
    display:inline-flex !important;
    align-items:center !important;
    justify-content:center !important;
    width:24px !important;
    height:24px !important;
    color:#ffffff !important;
    font-size:23px !important;
    line-height:1 !important;
}}
[data-testid="stSidebarCollapseButton"] button:hover {{
    transform:translateY(-1px) scale(1.04);
    background:linear-gradient(145deg,#168caf,#0f6885) !important;
    box-shadow:0 8px 18px rgba(16,42,67,.28) !important;
}}
[data-testid="stSidebarCollapseButton"] button:active {{
    transform:scale(.95);
    box-shadow:0 2px 6px rgba(16,42,67,.22) !important;
}}
[data-testid="stSidebarCollapseButton"] button:focus-visible {{
    outline:3px solid rgba(22,132,165,.35) !important;
    outline-offset:2px !important;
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
    color:{SIDEBAR_TEXT} !important;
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
    border-radius:10px !important;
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
[data-testid="stSidebar"] [data-testid="stSliderThumbValue"] {{
    padding:3px 8px !important;
    border-radius:8px !important;
    background:#e2f1fb !important;
    color:{ACCENT} !important;
    font-weight:700 !important;
}}
[data-testid="stSidebar"] [data-testid="stSlider"] [role="slider"] {{
    background:#ffffff !important;
    border:2px solid {ACCENT} !important;
    box-shadow:0 1px 5px rgba(13,116,172,.2) !important;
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

/* Project details card in the sidebar */
[data-testid="stSidebar"] [data-testid="stExpander"] {{
    background:linear-gradient(145deg, rgba(255,255,255,.92), rgba(255,255,255,.68)) !important;
    border:1px solid rgba(20,83,111,.16) !important;
    border-radius:14px !important;
    box-shadow:0 8px 20px rgba(16,71,96,.08);
    overflow:hidden;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary {{
    padding:13px 14px !important;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary > span {{
    display:flex !important;
    width:100%;
    align-items:center;
    justify-content:space-between;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary > span > span:first-child {{
    order:2;
    margin-left:auto;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary > span > div {{
    order:1;
    flex:1;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary,
[data-testid="stSidebar"] [data-testid="stExpander"] summary p,
[data-testid="stSidebar"] [data-testid="stExpander"] summary span,
[data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {{
    color:{SIDEBAR_TEXT} !important;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary p {{
    font-size:12px !important;
    font-weight:800 !important;
    letter-spacing:.8px;
    text-transform:uppercase;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] details[open] summary {{
    padding:7px 12px 0 !important;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] details[open] summary > span > div {{
    position:absolute !important;
    width:1px !important;
    height:1px !important;
    margin:-1px !important;
    padding:0 !important;
    overflow:hidden !important;
    clip:rect(0,0,0,0) !important;
    white-space:nowrap !important;
    border:0 !important;
}}
[data-testid="stSidebar"] [data-testid="stExpander"] summary:hover {{
    background:rgba(255,255,255,.55) !important;
}}
.student-profile {{
    padding:4px 2px 2px;
}}
.student-profile-header {{
    display:flex;
    align-items:center;
    gap:11px;
    margin-bottom:13px;
}}
.student-profile-avatar {{
    display:flex;
    width:48px;
    height:48px;
    flex:0 0 auto;
    align-items:center;
    justify-content:center;
    border:1px solid #bfdbfe;
    border-radius:50%;
    background:linear-gradient(145deg,#e7f4ff,#f0f8ff);
    color:#1684a5 !important;
    font-size:16px !important;
    font-weight:800;
}}
.student-profile-name {{
    color:{TITLE_COL} !important;
    font-size:16px !important;
    font-weight:800;
    line-height:1.25;
}}
.student-profile-program {{
    margin-top:4px;
    color:{SIDEBAR_MUTED} !important;
    font-size:12px !important;
    font-weight:600;
}}
.student-profile-divider {{
    border-top:1px solid #e2e8f0;
}}
.student-profile-fields {{
    display:grid;
    gap:9px;
    margin-top:13px;
}}
.student-profile-field {{
    display:flex;
    align-items:baseline;
    justify-content:space-between;
    gap:8px;
}}
.student-profile-label {{
    color:{SIDEBAR_MUTED} !important;
    font-size:11px !important;
    line-height:1.35;
}}
.student-profile-value {{
    color:{SIDEBAR_TEXT} !important;
    font-size:12px !important;
    font-weight:700;
    line-height:1.35;
    text-align:right;
}}
.project-details {{
    padding:4px 2px 2px;
}}
.project-details-brand {{
    display:flex;
    align-items:center;
    gap:12px;
    margin-bottom:14px;
}}
.project-details-brand img {{
    display:block;
    width:48px;
    height:28px;
    object-fit:contain;
}}
.project-details-badge {{
    display:inline-flex;
    align-items:center;
    min-height:32px;
    padding:0 13px;
    border-radius:999px;
    background:#edf6ff;
    color:#1684a5 !important;
    font-size:15px !important;
    font-weight:800;
}}
.project-details-title {{
    padding-bottom:13px;
    border-bottom:1px solid #e2e8f0;
    color:{TITLE_COL} !important;
    font-size:19px !important;
    font-weight:800;
    line-height:1.28;
}}
.project-details-description {{
    margin:15px 0 16px;
    color:#536273 !important;
    font-size:13px !important;
    line-height:1.55;
}}
.project-details-meta {{
    display:flex;
    flex-wrap:wrap;
    gap:4px;
    margin-bottom:14px;
}}
.project-details-pill {{
    display:inline-flex;
    align-items:center;
    gap:4px;
    padding:6px 7px;
    border-radius:999px;
    background:#f1f5f9;
    color:#334155 !important;
    font-size:10px !important;
    font-weight:600;
    line-height:1.2;
    white-space:nowrap;
}}
.project-details-pill svg,
.project-details-link svg {{
    width:15px;
    height:15px;
    flex:0 0 auto;
    fill:none;
    stroke:currentColor;
    stroke-linecap:round;
    stroke-linejoin:round;
    stroke-width:2;
}}
.project-details-link {{
    display:flex;
    min-height:48px;
    align-items:center;
    justify-content:center;
    gap:9px;
    box-sizing:border-box;
    padding:10px 12px;
    border:1.5px solid #1684a5;
    border-radius:10px;
    background:linear-gradient(100deg,#f1f8ff,#eaf5ff);
    color:#1684a5 !important;
    font-size:14px !important;
    font-weight:700;
    text-align:center;
    text-decoration:none !important;
    transition:background .15s ease,box-shadow .15s ease,transform .15s ease;
}}
.project-details-link:hover {{
    background:#e2f1fb;
    box-shadow:0 3px 9px rgba(22,132,165,.16);
    transform:translateY(-1px);
}}
[data-testid="stSidebar"] [data-testid="stImage"] {{
    margin-bottom:0 !important;
}}
[data-testid="stSidebar"] [data-testid="stImage"] img {{
    display:block; width:100% !important; height:auto !important;
    border:0 !important; border-radius:0 !important;
    box-shadow:none !important; background:transparent !important;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] *,
[data-testid="stSidebar"] [data-testid="stTextInput"] input,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] * {{
    color:{TEXT} !important;
}}
.st-key-season [data-testid="stButtonGroup"],
.st-key-sex [data-testid="stButtonGroup"] {{
    width:100% !important;
}}
.st-key-season [data-testid="stButtonGroup"] [role="radiogroup"],
.st-key-sex [data-testid="stButtonGroup"] [role="radiogroup"] {{
    display:flex !important;
    width:100% !important;
    gap:0 !important;
    padding:4px !important;
    border:1px solid #cbd5e1 !important;
    border-radius:12px !important;
    background:#edf2f7 !important;
    box-sizing:border-box;
}}
.st-key-season [data-testid="stButtonGroup"] button[role="radio"],
.st-key-sex [data-testid="stButtonGroup"] button[role="radio"] {{
    flex:1 1 0 !important;
    min-width:0 !important;
    min-height:38px !important;
    padding:4px 2px !important;
    justify-content:center !important;
    border:1px solid transparent !important;
    border-radius:9px !important;
    background:transparent !important;
    box-shadow:none !important;
    color:{TEXT_MUT} !important;
    font-weight:600 !important;
}}
.st-key-season [data-testid="stButtonGroup"] button[role="radio"][aria-checked="true"],
.st-key-sex [data-testid="stButtonGroup"] button[role="radio"][aria-checked="true"] {{
    border-color:{ACCENT} !important;
    background:{ACCENT} !important;
    color:#ffffff !important;
    box-shadow:0 2px 6px rgba(13,116,172,.2) !important;
}}
.st-key-season [data-testid="stButtonGroup"] button[role="radio"][aria-checked="true"] *,
.st-key-sex [data-testid="stButtonGroup"] button[role="radio"][aria-checked="true"] * {{
    color:#ffffff !important;
}}
.st-key-season [data-testid="stButtonGroup"] button[role="radio"] p,
.st-key-sex [data-testid="stButtonGroup"] button[role="radio"] p {{
    margin:0 !important;
}}
[data-testid="stSidebar"] [data-testid="stSlider"] [data-rac][style*="left:"] {{
    width:20px !important;
    height:20px !important;
    border:2px solid {ACCENT} !important;
    border-radius:50% !important;
    background:#ffffff !important;
    box-shadow:0 1px 5px rgba(13,116,172,.2) !important;
}}
[data-testid="stSidebar"] [data-testid="stSlider"] [role="group"] > div[data-rac][data-orientation="horizontal"] > div:first-child {{
    filter:hue-rotate(206deg);
}}
.st-key-reset_filters button {{
    padding:0 !important;
    border:0 !important;
    background:transparent !important;
    box-shadow:none !important;
    color:{ACCENT} !important;
    font-size:12px !important;
    font-weight:700 !important;
}}
.st-key-reset_filters button:hover {{
    background:transparent !important;
    color:#0d6fa0 !important;
    box-shadow:none !important;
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
    border-radius:12px !important;
    background:{BG2} !important;
    border:1px solid {BORDER} !important;
    box-shadow:0 3px 12px rgba(16,42,67,.05);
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
    border-radius:12px;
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
   SIDEBAR NAVIGATION
══════════════════════════════════════════════ */
[data-testid="stRadio"] label,
[data-testid="stRadio"] span {{
    color:{TEXT} !important;
}}
[data-testid="stRadio"] > div > label[data-baseweb="radio"] > div:first-child {{
    border-color:{ACCENT} !important;
}}
.explore-nav-heading {{
    display:flex;
    align-items:center;
    gap:10px;
    margin:6px 0 18px;
    color:{TITLE_COL} !important;
    font-size:19px;
    font-weight:800;
    letter-spacing:1px;
}}
.explore-nav-heading img {{
    display:block;
    width:34px;
    height:22px;
    object-fit:contain;
}}
.nav-section-title {{
    margin:20px 0 10px;
    color:{SIDEBAR_MUTED} !important;
    font-size:12px;
    font-weight:800;
    letter-spacing:1px;
    text-transform:uppercase;
}}
[data-testid="stSidebar"] [class*="st-key-nav_"] button {{
    display:flex !important;
    width:100% !important;
    min-height:50px !important;
    justify-content:flex-start !important;
    gap:12px !important;
    padding:10px 14px !important;
    border:1px solid #dfe7ef !important;
    border-radius:12px !important;
    background:linear-gradient(180deg,#ffffff,#f8fafc) !important;
    color:{SIDEBAR_TEXT} !important;
    font-size:15px !important;
    font-weight:500 !important;
    text-align:left !important;
    box-shadow:0 2px 6px rgba(16,42,67,.05) !important;
    transition:background .15s ease,border-color .15s ease,box-shadow .15s ease,transform .15s ease;
}}
[data-testid="stSidebar"] [class*="st-key-nav_"] button span {{
    font-size:15px !important;
}}
[data-testid="stSidebar"] [class*="st-key-nav_"] button [data-testid="stIconMaterial"] {{
    width:20px !important;
    height:20px !important;
    font-size:20px !important;
}}
[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="secondary"]:hover {{
    border-color:#c5ddec !important;
    background:#f1f8fd !important;
    color:{ACCENT} !important;
    transform:translateY(-1px);
}}
[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] {{
    border-color:#bfdbfe !important;
    border-left:4px solid #0789c8 !important;
    background:linear-gradient(100deg,#e7f4ff,#f0f8ff) !important;
    color:{ACCENT} !important;
    box-shadow:0 3px 9px rgba(16,71,96,.08) !important;
}}
[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] * {{
    color:{ACCENT} !important;
    fill:{ACCENT} !important;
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
.kpi-row {{ display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:14px; margin:4px 0 22px; }}
.kpi-card {{
    min-width:0; position:relative; overflow:hidden;
    background:{BG2}; border:1px solid {BORDER};
    border-radius:14px; padding:18px 20px 16px;
    box-shadow:0 5px 16px rgba(16,42,67,.06);
}}
.kpi-card::before {{
    content:""; position:absolute; top:0; left:0; right:0; height:3px;
    background:linear-gradient(90deg, {GOLD}, {ACCENT});
}}
.kpi-icon {{ font-size:21px; margin-bottom:8px; }}
.kpi-num  {{ font-size:29px; font-weight:800; color:{KPI_NUM} !important; line-height:1.1; letter-spacing:-.7px; }}
.kpi-lbl  {{ font-size:11px; color:{TEXT_MUT} !important; margin-top:6px; text-transform:uppercase; letter-spacing:.8px; font-weight:700; }}

.filter-panel-title {{
    padding-top:7px;
    color:{TITLE_COL} !important;
    font-size:16px;
    font-weight:800;
    letter-spacing:1px;
}}
.filter-help {{
    margin:10px 0 4px;
    color:{SIDEBAR_MUTED} !important;
    font-size:12px;
}}

/* Info banner */
.info-banner {{
    background:{BANNER_BG}; border:1px solid {BANNER_BR};
    border-radius:12px; padding:12px 16px;
    font-size:13px; color:{BANNER_TX} !important; margin-bottom:14px;
}}
.info-banner, .info-banner * {{ color:{BANNER_TX} !important; }}

/* Section divider */
.section-divider {{ border:none; border-top:1px solid {DIV_COLOR}; margin:26px 0; }}

/* Sports analytics masthead */
.dashboard-hero {{
    position:relative; overflow:hidden; isolation:isolate;
    margin:4px 0 22px; padding:25px 30px 19px;
    color:#12344a; border:1px solid rgba(20,83,111,.16);
    border-radius:18px;
    background:linear-gradient(118deg, #bce7f5 0%, #8bd1e7 56%, #66bfda 100%);
    box-shadow:0 14px 32px rgba(21,83,111,.16);
}}
.dashboard-hero::before {{
    content:""; position:absolute; z-index:-1; inset:0;
    opacity:.32;
    background:repeating-linear-gradient(128deg, transparent 0 34px, rgba(255,255,255,.32) 35px 36px, transparent 37px 70px);
    mask-image:linear-gradient(90deg, transparent 15%, #000 100%);
}}
.dashboard-hero::after {{
    content:""; position:absolute; z-index:-1; top:-100px; right:18%;
    width:260px; height:260px; border:18px solid transparent;
    border-top-color:rgba(193,55,61,.64); border-right-color:rgba(27,128,92,.62);
    border-bottom-color:rgba(228,182,77,.78); border-left-color:rgba(20,95,122,.62);
    border-radius:50%; transform:rotate(-25deg);
    box-shadow:0 0 0 18px rgba(255,255,255,.18), 0 0 0 36px rgba(20,95,122,.06);
}}
.hero-topline, .hero-main, .hero-topline > div, .hero-bottom {{
    display:flex; align-items:center; justify-content:space-between; gap:16px;
}}
.hero-brand {{
    color:#12344a !important; font-size:11px; font-weight:800;
    letter-spacing:1.6px; text-transform:uppercase;
}}
.hero-period {{
    color:#24536a !important; font-size:10px; font-weight:700;
    letter-spacing:1.3px; text-transform:uppercase;
}}
.hero-main {{ align-items:flex-end; padding:24px 0 20px; }}
.hero-copy {{ max-width:720px; }}
.hero-kicker {{
    margin:0 0 8px; color:#805800 !important; font-size:10px;
    font-weight:800; letter-spacing:2px; text-transform:uppercase;
}}
.hero-copy h1 {{
    margin:0; color:#102a43 !important; font-size:clamp(28px, 3.2vw, 42px);
    font-weight:800; line-height:1.08; letter-spacing:-1.1px;
}}
.hero-copy p {{
    max-width:650px; margin:10px 0 0; color:#244b60 !important;
    font-size:14px; line-height:1.55;
}}
.hero-view {{
    min-width:174px; padding:13px 16px;
    background:rgba(255,255,255,.34); border:1px solid rgba(16,65,90,.16);
    border-radius:12px; backdrop-filter:blur(8px);
}}
.hero-view-label {{
    color:#315d72 !important; font-size:9px; font-weight:800;
    letter-spacing:1.5px; text-transform:uppercase;
}}
.hero-view-name {{
    margin-top:5px; color:#102a43 !important; font-size:16px;
    font-weight:700; white-space:nowrap;
}}
.hero-bottom {{
    justify-content:flex-start; flex-wrap:wrap; gap:8px;
    padding-top:14px; border-top:1px solid rgba(16,65,90,.18);
}}
.hero-chip {{
    padding:5px 9px; color:#244b60 !important;
    background:rgba(255,255,255,.28); border:1px solid rgba(16,65,90,.12);
    border-radius:999px; font-size:9px; font-weight:700;
    letter-spacing:.8px; text-transform:uppercase;
}}

[data-testid="stMainBlockContainer"] h2,
[data-testid="stMainBlockContainer"] h3 {{
    color:{TITLE_COL} !important; letter-spacing:-.25px;
}}
[data-testid="stMainBlockContainer"] [data-testid="stPlotlyChart"] {{
    margin:5px 0 14px; padding:6px;
    background:{BG2}; border:1px solid {BORDER}; border-radius:14px;
    box-shadow:0 4px 16px rgba(16,42,67,.05);
}}
[data-testid="stMainBlockContainer"] [data-testid="stMetric"] {{
    padding:14px 16px; background:{BG2}; border:1px solid {BORDER};
    border-radius:12px; box-shadow:0 3px 12px rgba(16,42,67,.05);
}}
[data-testid="stMainBlockContainer"] button {{
    border-radius:9px !important; transition:transform .15s ease, box-shadow .15s ease;
}}
[data-testid="stMainBlockContainer"] button:hover {{
    transform:translateY(-1px); box-shadow:0 4px 12px rgba(16,42,67,.12);
}}

@media (max-width: 720px) {{
    .stApp {{ --dashboard-header-height:128px; }}
    [data-testid="stHeader"] {{ top:8px !important; left:8px !important; right:8px !important; height:112px !important; }}
    [data-testid="stMainBlockContainer"] {{ padding-top:calc(var(--dashboard-header-height) - 16px) !important; }}
    .dashboard-hero {{ padding:20px 18px 16px; }}
    .hero-main {{ align-items:flex-start; flex-direction:column; padding:19px 0 16px; }}
    .hero-view {{ min-width:0; width:100%; }}
    .hero-period {{ text-align:right; }}
    .kpi-row {{ grid-template-columns:repeat(2, minmax(0, 1fr)); }}
    .app-header-brand {{ top:37px; left:18px; right:18px; gap:10px; height:68px; }}
    .app-header-brand img {{ width:76px; height:54px; }}
    .app-header-title {{ font-size:20px; }}
    .app-header-subtitle {{ font-size:12px; }}
    .app-header-period {{ display:none; }}
}}

</style>
""", unsafe_allow_html=True)

# ── Paths & data ─────────────────────────────────────────────────────────────
DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(DIR, "olympic_sports_theme.png"), "rb") as logo_file:
    logo_data = base64.b64encode(logo_file.read()).decode("ascii")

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

def set_dashboard_page(target: str) -> None:
    st.session_state["dashboard_page"] = target

df = load_data()
medals_cy, leaderboard, women, bmi_sport, phys_trend, india, centre_spread = load_agg()
insights_data = load_insights()
MEDALS_COLORS = {"Gold":"#f59e0b","Silver":"#9ca3af","Bronze":"#b45309"}

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    if st.button(">>", key="expand_icon_rail", help="Expand sidebar"):
        st.session_state["expand_sidebar_from_rail"] = True
    st.markdown('<div class="filter-panel-title">DASHBOARD</div>', unsafe_allow_html=True)

    with st.expander("Student profile", expanded=False):
        st.markdown(
            """
            <div class="student-profile">
              <div class="student-profile-header">
                <div class="student-profile-avatar" aria-hidden="true">AD</div>
                <div>
                  <div class="student-profile-name">Adhik D Shetty</div>
                  <div class="student-profile-program">MCA · Year 1</div>
                </div>
              </div>
              <div class="student-profile-divider"></div>
              <div class="student-profile-fields">
                <div class="student-profile-field">
                  <span class="student-profile-label">Registration No.</span>
                  <span class="student-profile-value">26250103</span>
                </div>
                <div class="student-profile-field">
                  <span class="student-profile-label">Branch</span>
                  <span class="student-profile-value">MCA</span>
                </div>
                <div class="student-profile-field">
                  <span class="student-profile-label">Year</span>
                  <span class="student-profile-value">1</span>
                </div>
                <div class="student-profile-field">
                  <span class="student-profile-label">College</span>
                  <span class="student-profile-value">St. Aloysius College</span>
                </div>
                <div class="student-profile-field">
                  <span class="student-profile-label">Date</span>
                  <span class="student-profile-value">19/12/2026</span>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with st.expander("Project details", expanded=False):
        st.markdown(
            f"""
            <div class="project-details">
              <div class="project-details-brand">
                <img src="data:image/png;base64,{logo_data}" alt="Olympic rings">
                <span class="project-details-badge">P28</span>
              </div>
              <div class="project-details-title">120 Years of Olympic History</div>
              <div class="project-details-description">
                Explore how athlete physiques and women's participation have changed,
                and how India has performed across 120 years of Olympic history.
              </div>
              <div class="project-details-meta">
                <span class="project-details-pill">
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <rect x="3" y="5" width="18" height="16" rx="2"></rect>
                    <path d="M16 3v4M8 3v4M3 10h18"></path>
                  </svg>
                  1896 – 2016
                </span>
                <span class="project-details-pill">
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <ellipse cx="12" cy="5" rx="8" ry="3"></ellipse>
                    <path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"></path>
                  </svg>
                  Source: Kaggle
                </span>
              </div>
              <a class="project-details-link"
                 href="https://www.kaggle.com/datasets/heesoo37/120-years-of-olympic-history-athletes-and-results"
                 target="_blank" rel="noopener noreferrer">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M14 3h7v7M10 14 21 3"></path>
                  <path d="M19 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h6"></path>
                </svg>
                Open Kaggle Dataset
              </a>
            </div>
            """,
            unsafe_allow_html=True,
        )

    year_min, year_max = int(df["Year"].min()), int(df["Year"].max())
    sports_list = ["All"] + sorted(df["Sport"].unique().tolist())
    regions_list = ["All"] + sorted(df["region"].dropna().unique().tolist())

    filter_title, reset_column = st.columns([1.2, 0.8])
    filter_title.markdown('<div class="filter-panel-title">FILTERS</div>', unsafe_allow_html=True)
    if reset_column.button("Reset All", key="reset_filters"):
        st.session_state["season"] = "All"
        st.session_state["years"] = (year_min, year_max)
        st.session_state["sport"] = "All"
        st.session_state["sex"] = "All"
        st.session_state["region"] = "All"
        st.rerun()

    # 1 Season
    sel_season = st.segmented_control(
        "🧭 Season",
        options=["All", "Summer", "Winter"],
        default="All",
        key="season",
        width="stretch",
    )

    # 2 Year range
    sel_years = st.slider("📅 Year Range", year_min, year_max, (year_min, year_max), key="years")

    # 3 Sport
    sel_sport = st.selectbox("🏆 Sport", sports_list, key="sport")

    # 4 Sex
    sel_sex_opt = st.segmented_control(
        "⚥ Sex",
        options=["All", "Male", "Female"],
        default="All",
        key="sex",
        width="stretch",
    )

    # 5 Country / NOC
    sel_region = st.selectbox("🌐 Country / NOC", regions_list, key="region")

    st.markdown('<div class="filter-help">Filters apply to all charts</div>', unsafe_allow_html=True)
    navigation_groups = [
        ("OVERVIEW", [
            ("🗂 Data Table", "Data Table", ":material/database:"),
            ("📋 Profile", "Profile", ":material/badge:"),
            ("📊 Visualisations", "Visualisations", ":material/bar_chart:"),
            ("💡 Insights", "Insights", ":material/lightbulb:"),
        ]),
        ("ANALYTICS", [
            ("📈 Distribution", "Distribution", ":material/show_chart:"),
            ("📐 Statistics", "Statistics", ":material/query_stats:"),
            ("🔗 Correlation", "Correlation", ":material/hub:"),
        ]),
        ("OLYMPIC DEEP DIVE", [
            ("🌍 Country", "Country", ":material/public:"),
            ("🏅 Sport Explorer", "Sport Explorer", ":material/military_tech:"),
            ("🔍 Athlete Search", "Athlete Search", ":material/person_search:"),
        ]),
    ]
    valid_pages = {page_value for _, items in navigation_groups for page_value, _, _ in items}
    if "dashboard_page" not in st.session_state:
        previous_page = st.session_state.get("page", "🗂 Data Table")
        st.session_state["dashboard_page"] = (
            previous_page if previous_page in valid_pages else "🗂 Data Table"
        )

    st.markdown(
        f'<div class="explore-nav-heading"><img src="data:image/png;base64,'
        f'{logo_data}" alt=""><span>EXPLORE</span></div>',
        unsafe_allow_html=True,
    )
    for section, items in navigation_groups:
        st.markdown(
            f'<div class="nav-section-title">{section}</div>',
            unsafe_allow_html=True,
        )
        for page_value, label, icon in items:
            button_key = "nav_" + label.lower().replace(" ", "_")
            st.button(
                label,
                key=button_key,
                icon=icon,
                type="primary" if st.session_state["dashboard_page"] == page_value else "secondary",
                use_container_width=True,
                on_click=set_dashboard_page,
                args=(page_value,),
            )
    page = st.session_state["dashboard_page"]

    st.markdown("---")
    st.caption("Source: Kaggle — 120 Years of Olympic History  \nBuilt with IBM Bob 🤖")

if st.session_state.pop("expand_sidebar_from_rail", False):
    components.html(
        """
        <script>
        const expandButton = window.parent.document.querySelector(
            'button[data-testid="stExpandSidebarButton"]'
        );
        if (expandButton) {
            expandButton.click();
        }
        </script>
        """,
        height=0,
    )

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

# ── Dashboard masthead ────────────────────────────────────────────────────────
page_icon, active_page = page.split(" ", 1)
page_descriptions = {
    "Data Table": "Explore athlete records, Olympic events, and medal outcomes across the full dataset.",
    "Profile": "Understand dataset coverage, data quality, and athlete demographics.",
    "Distribution": "Compare athlete characteristics and spot patterns across the field.",
    "Statistics": "Measure group differences, uncertainty, and statistical relationships.",
    "Correlation": "Explore how age, physique, participation, and medals move together.",
    "Visualisations": "Follow participation, athlete trends, and medal stories over time.",
    "Insights": "Review the key findings, conclusions, and recommendations.",
    "Country": "Explore country-level participation and Olympic medal histories.",
    "Sport Explorer": "Compare athlete profiles and medal performance across sports.",
    "Athlete Search": "Find an athlete and explore their Olympic career.",
}
st.markdown(f"""
<div class="app-header-brand">
  <img src="data:image/png;base64,{logo_data}" alt="Olympic rings">
  <div class="app-header-copy">
    <div class="app-header-title">120 Years of Olympic History</div>
    <div class="app-header-subtitle">Interactive analysis of athletes, medals, and country performance</div>
  </div>
</div>
<div class="app-header-period">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
    <rect x="3" y="5" width="18" height="16" rx="2"></rect>
    <path d="M16 3v4M8 3v4M3 10h18"></path>
  </svg>
  <span>1896 – 2016 DATASET</span>
</div>
""", unsafe_allow_html=True)
components.html(
    """
    <script>
    const appWindow = window.parent;
    const root = appWindow.document.documentElement;
    const scrollTarget = appWindow.document.querySelector('[data-testid="stMain"]');
    if (appWindow.__dashboardHeaderScrollHandler && appWindow.__dashboardHeaderScrollTarget) {
        appWindow.__dashboardHeaderScrollTarget.removeEventListener(
            "scroll",
            appWindow.__dashboardHeaderScrollHandler
        );
    }

    let previousY = scrollTarget.scrollTop;
    let previousDirection = 0;
    let directionDistance = 0;
    const onScroll = () => {
        const currentY = scrollTarget.scrollTop;
        const delta = currentY - previousY;

        if (currentY <= 20) {
            root.classList.remove("dashboard-header-hidden");
            previousDirection = 0;
            directionDistance = 0;
        } else if (delta !== 0) {
            const direction = Math.sign(delta);
            directionDistance = direction === previousDirection
                ? directionDistance + Math.abs(delta)
                : Math.abs(delta);
            previousDirection = direction;

            if (directionDistance >= 12 && direction > 0 && currentY > 80) {
                root.classList.add("dashboard-header-hidden");
            } else if (directionDistance >= 12 && direction < 0) {
                root.classList.remove("dashboard-header-hidden");
            }
        }

        previousY = currentY;
    };

    appWindow.__dashboardHeaderScrollHandler = onScroll;
    appWindow.__dashboardHeaderScrollTarget = scrollTarget;
    scrollTarget.addEventListener("scroll", onScroll, { passive: true });
    </script>
    """,
    height=0,
)
st.markdown(f"""
<section class="dashboard-hero">
  <div class="hero-topline">
    <span class="hero-brand">🏅 P28 · OLYMPIC HISTORY</span>
    <span class="hero-period">ATHENS 1896 — RIO 2016</span>
  </div>
  <div class="hero-main">
    <div class="hero-copy">
      <p class="hero-kicker">OLYMPIC SPORTS ANALYTICS</p>
      <h1>120 Years of Olympic History</h1>
      <p>{page_descriptions[active_page]}</p>
    </div>
    <div class="hero-view">
      <div class="hero-view-label">Current view</div>
      <div class="hero-view-name">{page_icon} {active_page}</div>
    </div>
  </div>
  <div class="hero-bottom">
    <span class="hero-chip">Summer &amp; Winter Games</span>
    <span class="hero-chip">Athlete physiques</span>
    <span class="hero-chip">Women's participation</span>
    <span class="hero-chip">Medal performance</span>
  </div>
</section>
""", unsafe_allow_html=True)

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
