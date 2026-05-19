"""
News Sentiment & Volume Trading Dashboard
Bloomberg-style dark UI | Indian Market | Live Data
Run: python -m streamlit run app.py
"""

import streamlit as st
import pandas as pd
import datetime

# ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ Try streamlit_autorefresh ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬
try:
    from streamlit_autorefresh import st_autorefresh
    _HAS_AUTOREFRESH = True
except ImportError:
    _HAS_AUTOREFRESH = False

from config import IST, PRICE_REFRESH_SEC
from universe import get_full_universe, get_index_tickers
from data_fetcher import fetch_live_quotes, fetch_index_quotes
from news_engine import fetch_all_news
from sentiment_engine import analyse_article
from volume_engine import scan_volume
from earnings_engine import get_earnings_alerts
from signal_engine import generate_trade_signal
from utils import fmt_ist, now_ist

# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
# PAGE CONFIG
# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
st.set_page_config(
    page_title="NSE Sentiment & Volume Desk",
    page_icon="ÃƒÂ°Ã…Â¸Ã‹â€ ",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
# CSS ÃƒÂ¢â€šÂ¬Â Bloomberg dark terminal
# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
    background-color: #0a0c10 !important;
    color: #d4dae8 !important;
}
.stApp { background: #0a0c10; }

/* Header bar */
.top-bar {
    background: linear-gradient(90deg,#0d1117 0%,#131920 100%);
    border-bottom: 1px solid #ff6600;
    padding: 10px 24px;
    display: flex;
    align-items: center;
    gap: 32px;
    margin-bottom: 12px;
}
.top-bar .logo {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.3rem;
    color: #ff6600;
    font-weight: 600;
    letter-spacing: 2px;
}
.index-chip {
    background: #12181f;
    border: 1px solid #1e2a38;
    border-radius: 4px;
    padding: 4px 12px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.8rem;
    color: #a0b0c8;
}
.index-chip .val { font-size: 1rem; font-weight: 600; }
.up   { color: #00e676 !important; }
.dn   { color: #ff3d57 !important; }
.neu  { color: #ffc107 !important; }

/* Stat cards */
.stat-row { display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap; }
.stat-card {
    background: #0d1117;
    border: 1px solid #1e2a38;
    border-radius: 6px;
    padding: 10px 20px;
    min-width: 140px;
    flex: 1;
}
.stat-card .label {
    font-size: 0.68rem;
    color: #5a7a9a;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.stat-card .value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.4rem;
    font-weight: 600;
    margin-top: 2px;
}

/* News card */
.news-card {
    background: #0d1117;
    border: 1px solid #1a2434;
    border-left: 3px solid #ff6600;
    border-radius: 6px;
    padding: 12px 16px;
    margin-bottom: 10px;
}
.news-card.bullish { border-left-color: #00e676; }
.news-card.bearish { border-left-color: #ff3d57; }
.news-card.neutral { border-left-color: #ffc107; }
.news-title { font-size: 0.95rem; font-weight: 600; color: #e0eaf8; margin-bottom: 4px; }
.news-meta  { font-size: 0.72rem; color: #5a7a9a; font-family: 'IBM Plex Mono', monospace; }
.tag {
    display: inline-block;
    font-size: 0.65rem;
    font-family: 'IBM Plex Mono', monospace;
    padding: 2px 7px;
    border-radius: 3px;
    margin-right: 4px;
    font-weight: 600;
}
.tag.bull { background: rgba(0,230,118,0.15); color: #00e676; border: 1px solid #00e676; }
.tag.bear { background: rgba(255,61,87,0.15);  color: #ff3d57; border: 1px solid #ff3d57; }
.tag.neu  { background: rgba(255,193,7,0.15);  color: #ffc107; border: 1px solid #ffc107; }
.tag.blue { background: rgba(64,160,255,0.12); color: #40a0ff; border: 1px solid #40a0ff; }

/* Data table */
.stDataFrame { background: #0d1117 !important; }
thead th { background: #12181f !important; color: #5a9acf !important; font-size: 0.75rem !important; text-transform: uppercase; letter-spacing: 1px; }
tbody tr:hover { background: #111820 !important; }

/* Tabs */
[data-baseweb="tab-list"] { background: #0d1117; border-bottom: 1px solid #1e2a38; }
[data-baseweb="tab"] { color: #5a7a9a !important; font-family: 'IBM Plex Mono', monospace; font-size: 0.85rem; }
[aria-selected="true"][data-baseweb="tab"] { color: #ff6600 !important; border-bottom: 2px solid #ff6600 !important; }

/* Source badge */
.src-ok  { color: #00e676; font-size: 0.7rem; }
.src-err { color: #ff3d57; font-size: 0.7rem; }

/* Signal badges */
.sig-buy  { background:#00e676; color:#000; border-radius:3px; padding:2px 8px; font-weight:700; font-size:0.75rem; }
.sig-sell { background:#ff3d57; color:#fff; border-radius:3px; padding:2px 8px; font-weight:700; font-size:0.75rem; }
.sig-watch{ background:#ffc107; color:#000; border-radius:3px; padding:2px 8px; font-weight:700; font-size:0.75rem; }
.sig-avoid{ background:#555;    color:#fff; border-radius:3px; padding:2px 8px; font-weight:700; font-size:0.75rem; }
</style>
""", unsafe_allow_html=True)

# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
# AUTO-REFRESH
# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
if _HAS_AUTOREFRESH:
    st_autorefresh(interval=PRICE_REFRESH_SEC * 1000, key="auto")
else:
    # JavaScript meta-refresh fallback
    st.markdown(
        f'<meta http-equiv="refresh" content="{PRICE_REFRESH_SEC}">',
        unsafe_allow_html=True,
    )

# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
# DATA LOAD
# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
universe = get_full_universe()
indices  = fetch_index_quotes()
news_raw, src_status = fetch_all_news()
news = [analyse_article(a) for a in news_raw if not a.get("_error")]

# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
# TOP BAR
# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
def _idx_html(label, data):
    chg  = data.get("chg_pct", 0)
    cls  = "up" if chg > 0 else "dn" if chg < 0 else "neu"
    sign = "ÃƒÂ¢Â²" if chg > 0 else "ÃƒÂ¢Â¼" if chg < 0 else "ÃƒÂ¢â€šÂ¬Â"
    return (
        f'<div class="index-chip"><span style="color:#5a7a9a;font-size:0.7rem">{label}</span><br>'
        f'<span class="val {cls}">{data.get("price",0):,.2f}</span> '
        f'<span class="{cls}" style="font-size:0.8rem">{sign}{abs(chg):.2f}%</span></div>'
    )

nifty_html  = _idx_html("NIFTY 50",  indices.get("NIFTY",  {}))
bank_html   = _idx_html("BANK NIFTY",indices.get("BANKNIFTY",{}))
time_str    = fmt_ist()

n_bull  = sum(1 for n in news if n.get("impact")=="Bullish")
n_bear  = sum(1 for n in news if n.get("impact")=="Bearish")
n_news  = len(news)

st.markdown(f"""
<div class="top-bar">
  <div class="logo">ÃƒÂ°Ã…Â¸Ã…Â  NSE TERMINAL</div>
  {nifty_html}
  {bank_html}
  <div style="margin-left:auto;text-align:right">
    <div style="font-size:0.7rem;color:#5a7a9a;font-family:'IBM Plex Mono',monospace">LAST UPDATED</div>
    <div style="font-size:0.8rem;color:#d4dae8;font-family:'IBM Plex Mono',monospace">{time_str}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# Summary stats row
st.markdown(f"""
<div class="stat-row">
  <div class="stat-card">
    <div class="label">Universe</div>
    <div class="value" style="color:#40a0ff">{len(universe)}</div>
  </div>
  <div class="stat-card">
    <div class="label">News Items</div>
    <div class="value">{n_news}</div>
  </div>
  <div class="stat-card">
    <div class="label">Bullish Signals</div>
    <div class="value up">{n_bull}</div>
  </div>
  <div class="stat-card">
    <div class="label">Bearish Signals</div>
    <div class="value dn">{n_bear}</div>
  </div>
  <div class="stat-card">
    <div class="label">Data Sources</div>
    <div class="value" style="color:#ffc107">{sum(1 for v in src_status.values() if v=="ok")}/{len(src_status)} OK</div>
  </div>
</div>
""", unsafe_allow_html=True)

# Source health
with st.expander("ÃƒÂ°Ã…Â¸Â¡ Data Source Health", expanded=False):
    cols = st.columns(len(src_status))
    for col, (src, stat) in zip(cols, src_status.items()):
        icon = "ÃƒÂ¢Ã…â€œÂ¦" if stat == "ok" else "ÃƒÂ¢ÂÃ…â€™"
        css_class = "src-ok" if stat == "ok" else "src-err"
        col.markdown(
            f'<div class="{css_class}">{icon} {src}</div>',
            unsafe_allow_html=True)

# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
# TABS
# ÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢ÂÃƒÂ¢Â¢Â
tab1, tab2 = st.tabs(["ÃƒÂ°Ã…Â¸Â°  NEWS & SENTIMENT TRADING", "ÃƒÂ°Ã…Â¸Ã…Â   VOLUME TRADING"])

# ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬
# TAB 1 ÃƒÂ¢â€šÂ¬Â NEWS & SENTIMENT
# ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬
with tab1:
    col_left, col_right = st.columns([3, 2], gap="medium")

    # ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ Left: Live news feed ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬
    with col_left:
        st.markdown('#### ÃƒÂ°Ã…Â¸Â° Live Market News Feed')
        f1, f2, f3 = st.columns(3)

        impact_filter = f1.selectbox("Filter by Impact", ["All","Bullish","Bearish","Neutral"])

        category_filter = f2.selectbox(
            "Filter by Category",
            ["All","International","Finance / Banking","Results / Earnings","Internal / Management","Policy / Regulation","Macro / Economy","Corporate Action","Pharma / Healthcare","Auto","General Market"]
        )

        channel_filter = f3.selectbox(
            "Filter by News Channel",
            ["All","Moneycontrol","Economic Times","Business Standard","LiveMint","CNBC TV18","Reuters","Bloomberg","NSE Announcements"]
        )

        filtered_news = [
            n for n in news
            if (impact_filter == "All" or n.get("impact") == impact_filter)
            and (category_filter == "All" or n.get("category", "General Market") == category_filter)
            and (channel_filter == "All" or n.get("source", "") == channel_filter)
        ]

        if not filtered_news:
            st.warning("No news available or all feeds failed. Check your internet connection.")
        else:
            for item in filtered_news[:40]:
                impact = item.get("impact","Neutral")
                cls    = {"Bullish":"bullish","Bearish":"bearish"}.get(impact,"neutral")
                tag_c  = {"Bullish":"bull","Bearish":"bear"}.get(impact,"neu")

                pub_str = item["published"].strftime("%d-%b %H:%M IST") if item.get("published") else "ÃƒÂ¢â€šÂ¬Â"
                score   = item.get("sentiment_score",0)
                conf    = item.get("confidence",0)

                sectors_html = "".join(
                    f'<span class="tag blue">{s}</span>'
                    for s in item.get("affected_sectors",[])[:3]
                )
                stocks_html = ", ".join(
                    t.replace(".NS","") for t in item.get("affected_stocks",[])[:4]
                ) or "ÃƒÂ¢â€šÂ¬Â"

                bull_html = "".join(
                    f'<span class="tag bull">{t.replace(".NS","")}</span>'
                    for t in item.get("bullish_stocks",[])[:3]
                )
                bear_html = "".join(
                    f'<span class="tag bear">{t.replace(".NS","")}</span>'
                    for t in item.get("bearish_stocks",[])[:3]
                )

                st.markdown(f"""
<div class="news-card {cls}">
  <div class="news-title">{item.get("title","")}</div>
  <div class="news-meta">{item.get("source","ÃƒÂ¢â€šÂ¬Â")} Ãƒâ€šÂ· {pub_str}</div>
  <div style="margin:6px 0">
    <span class="tag {tag_c}">{impact}</span>
    <span class="tag blue">{item.get("category","General Market")}</span>
    <span class="tag neu">Channel: {item.get("source","")}</span>
    <span class="tag blue">{item.get("category","General Market")}</span>
    <span class="tag neu">Score: {score:+.2f}</span>
    <span class="tag blue">Conf: {conf}%</span>
    {sectors_html}
  </div>
  <div style="font-size:0.75rem;color:#5a9acf;margin-top:4px">
    ÃƒÂ°Ã…Â¸Ã‹â€  Bull: {bull_html or "ÃƒÂ¢â€šÂ¬Â"} &nbsp; ÃƒÂ°Ã…Â¸Â° Bear: {bear_html or "ÃƒÂ¢â€šÂ¬Â"}
  </div>
  <div style="font-size:0.72rem;color:#4a6a8a;margin-top:4px">
    ÃƒÂ¢Å¾Â¹ {item.get("reason","ÃƒÂ¢â€šÂ¬Â")} Ãƒâ€šÂ· Rise prob: {item.get("rise_prob",50):.0f}%
  </div>
</div>
""", unsafe_allow_html=True)

    # ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ Right: Trade recommendations from news ÃƒÂ¢Ââ€šÂ¬
    with col_right:
        st.markdown('#### ÃƒÂ°Ã…Â¸Ã…Â½Â¯ Trade Recommendations (News-Driven)')

        # Collect affected stocks with sentiment
        stock_scores: dict[str, list[float]] = {}
        for item in news[:30]:
            for t in item.get("affected_stocks",[]):
                stock_scores.setdefault(t, []).append(item.get("sentiment_score",0))

        ranked = sorted(
            [(t, sum(v)/len(v), len(v)) for t, v in stock_scores.items()],
            key=lambda x: abs(x[1]),
            reverse=True,
        )[:20]

        if not ranked:
            st.info("Insufficient news data to generate recommendations.")
        else:
            # Fetch prices for ranked tickers
            tickers_ranked = [t for t, _, _ in ranked]
            quotes_ranked  = fetch_live_quotes(tickers_ranked)
            qmap = {r["ticker"]: r for _, r in quotes_ranked.iterrows()} if not quotes_ranked.empty else {}

            for ticker, avg_score, mention_count in ranked:
                q      = qmap.get(ticker, {})
                price  = q.get("price", 0)
                chg    = q.get("chg_pct", 0)
                vol    = q.get("volume", 0)

                stype = "BUY" if avg_score > 0.15 else "SELL" if avg_score < -0.15 else "WATCH"
                sig   = generate_trade_signal(
                    ticker=ticker, price=price, chg_pct=chg,
                    sentiment_score=avg_score, signal_type=stype,
                )

                label    = ticker.replace(".NS","")
                act      = sig["action"]
                act_cls  = {"BUY":"bull","SELL":"bear"}.get(act,"neu")
                chg_cls  = "up" if chg > 0 else "dn" if chg < 0 else "neu"
                chg_sign = "ÃƒÂ¢Â²" if chg > 0 else "ÃƒÂ¢Â¼" if chg < 0 else ""

                st.markdown(f"""
<div class="news-card {'bullish' if act=='BUY' else 'bearish' if act=='SELL' else 'neutral'}" style="padding:10px 14px">
  <div style="display:flex;justify-content:space-between;align-items:center">
    <span style="font-weight:700;font-size:0.95rem">{label}</span>
    <span class="tag {act_cls}">{act}</span>
  </div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:0.8rem;margin:4px 0">
    ÃƒÂ¢Å¡Â¹{price:,.2f} <span class="{chg_cls}">{chg_sign}{abs(chg):.2f}%</span>
    &nbsp;|&nbsp; Mentions: {mention_count}
  </div>
  <div style="font-size:0.72rem;color:#5a7a9a;display:grid;grid-template-columns:1fr 1fr;gap:2px">
    <span>Entry ÃƒÂ¢Å¡Â¹{sig["entry"]:,.2f}</span><span>SL ÃƒÂ¢Å¡Â¹{sig["stop_loss"]:,.2f}</span>
    <span>T1 ÃƒÂ¢Å¡Â¹{sig["target1"]:,.2f}</span><span>T2 ÃƒÂ¢Å¡Â¹{sig["target2"]:,.2f}</span>
    <span>R:R {sig["risk_reward"]:.2f}</span><span>Prob {sig["probability"]}%</span>
  </div>
</div>
""", unsafe_allow_html=True)

    # ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ Earnings Calendar ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬
    st.markdown("---")
    st.markdown('#### ÃƒÂ°Ã…Â¸Â¦ Upcoming Results / Earnings Calendar (Next 5 Days)')

    earnings = get_earnings_alerts()

    if len(earnings) == 1 and earnings[0]["company"] == "NSE Calendar Unavailable":
        st.warning("ÃƒÂ¢Ã…Â¡Â ÃƒÂ¯Â¸Â NSE earnings calendar could not be fetched. Result dates unavailable ÃƒÂ¢â€šÂ¬Â no fake data shown.")
    else:
        for e in earnings:
            rd_str = e["result_date"].strftime("%d-%b-%Y") if e.get("result_date") else "Date unavailable"
            days   = f'{e["days_left"]} day(s)' if e.get("days_left") is not None else "ÃƒÂ¢â€šÂ¬Â"
            act    = e.get("action","N/A")
            act_cls = {"BUY":"bull","SELL":"bear"}.get(act,"neu")

            st.markdown(f"""
<div class="news-card neutral" style="padding:10px 16px">
  <div style="display:flex;justify-content:space-between">
    <span style="font-weight:700">{e["company"]}</span>
    <span class="tag blue">{e["ticker"].replace(".NS","")}</span>
  </div>
  <div style="font-size:0.75rem;color:#ffc107;font-family:'IBM Plex Mono'">
    ÃƒÂ°Ã…Â¸Â¦ Result: {rd_str} &nbsp;({days})
  </div>
  <div style="font-size:0.72rem;color:#5a7a9a;display:grid;grid-template-columns:repeat(4,1fr);gap:4px;margin-top:6px">
    <span>Price ÃƒÂ¢Å¡Â¹{e.get("price",0):,.2f}</span>
    <span>Trend: {e.get("price_trend","N/A")}</span>
    <span>Volume: {e.get("vol_trend","N/A")}</span>
    <span><span class="tag {act_cls}">{act}</span></span>
  </div>
  <div style="font-size:0.7rem;color:#3a5a7a;margin-top:4px">
    Entry ÃƒÂ¢Å¡Â¹{e.get("entry",0):,.2f} Ãƒâ€šÂ· T1 ÃƒÂ¢Å¡Â¹{e.get("target1",0):,.2f} Ãƒâ€šÂ· SL ÃƒÂ¢Å¡Â¹{e.get("stop_loss",0):,.2f}
    &nbsp;|&nbsp; Prob {e.get("probability",0)}% Ãƒâ€šÂ· {e.get("factors","ÃƒÂ¢â€šÂ¬Â")}
  </div>
</div>
""", unsafe_allow_html=True)

# ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬
# TAB 2 ÃƒÂ¢â€šÂ¬Â VOLUME TRADING
# ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬ÃƒÂ¢Ââ€šÂ¬
with tab2:
    st.markdown('#### ÃƒÂ°Ã…Â¸Ã…Â  Volume Surge Scanner ÃƒÂ¢â€šÂ¬Â All NSE Stocks')

    # Controls row
    c1, c2, c3 = st.columns([2,2,4])
    min_ratio = c1.slider("Min Volume Ratio", 1.2, 5.0, 1.5, 0.1)
    sig_filter = c2.selectbox("Signal Filter", ["All","BUY","SELL","WATCH"])
    top_n = c3.slider("Max Rows", 10, 100, 40, 5)

    # We scan a representative subset to keep it snappy (full scan would be 1000+ tickers)
    # Users can extend universe; we use first 300 for speed
    scan_universe = universe[:800]

    with st.spinner("ÃƒÂ°Ã…Â¸ÂÂ Scanning volume activity..."):
        vol_alerts = scan_volume(scan_universe, top_n=top_n)

    if sig_filter != "All":
        vol_alerts = [a for a in vol_alerts if a.get("signal") == sig_filter]

    if not vol_alerts:
        st.info("No significant volume alerts at this time. Market may be quiet or data is loading.")
    else:
        # Summary cards
        n_buy  = sum(1 for a in vol_alerts if a["signal"]=="BUY")
        n_sell = sum(1 for a in vol_alerts if a["signal"]=="SELL")
        n_watch= sum(1 for a in vol_alerts if a["signal"]=="WATCH")

        st.markdown(f"""
<div class="stat-row">
  <div class="stat-card"><div class="label">Alerts Found</div><div class="value">{len(vol_alerts)}</div></div>
  <div class="stat-card"><div class="label">BUY Signals</div><div class="value up">{n_buy}</div></div>
  <div class="stat-card"><div class="label">SELL Signals</div><div class="value dn">{n_sell}</div></div>
  <div class="stat-card"><div class="label">WATCH</div><div class="value neu">{n_watch}</div></div>
</div>
""", unsafe_allow_html=True)

        for alert in vol_alerts:
            sig   = alert.get("signal","WATCH")
            cls   = {"BUY":"bullish","SELL":"bearish"}.get(sig,"neutral")
            tag_c = {"BUY":"bull","SELL":"bear"}.get(sig,"neu")
            chg   = alert.get("chg_pct",0)
            chg_c = "up" if chg>0 else "dn" if chg<0 else "neu"
            chg_s = "ÃƒÂ¢Â²" if chg>0 else "ÃƒÂ¢Â¼" if chg<0 else ""
            flag  = alert.get("flag","")

            vr    = alert.get("vol_ratio",0)
            pres  = alert.get("pressure","ÃƒÂ¢â€šÂ¬Â")
            vol_bar_w = min(100, int(vr / 5 * 100))  # visual bar

            st.markdown(f"""
<div class="news-card {cls}" style="padding:12px 16px">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
    <div>
      <span style="font-weight:700;font-size:1rem">{alert["ticker"]}</span>
      &nbsp;<span class="tag {tag_c}">{sig}</span>
      &nbsp;<span style="font-size:0.85rem">{flag}</span>
    </div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.9rem">
      ÃƒÂ¢Å¡Â¹{alert.get("price",0):,.2f}
      <span class="{chg_c}" style="margin-left:6px">{chg_s}{abs(chg):.2f}%</span>
    </div>
  </div>

  <div style="margin:8px 0 4px;background:#0a0f18;border-radius:3px;height:4px">
    <div style="width:{vol_bar_w}%;height:4px;background:{"#00e676" if sig=="BUY" else "#ff3d57" if sig=="SELL" else "#ffc107"};border-radius:3px"></div>
  </div>

  <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:4px;font-size:0.72rem;color:#5a7a9a;font-family:'IBM Plex Mono',monospace">
    <span>Vol Ratio<br><b style="color:#d4dae8">{vr:.2f}ÃƒÆ’</b></span>
    <span>Pressure<br><b style="color:#d4dae8">{pres}</b></span>
    <span>Entry ÃƒÂ¢Å¡Â¹<br><b style="color:#d4dae8">{alert.get("entry",0):,.2f}</b></span>
    <span>T1 ÃƒÂ¢Å¡Â¹<br><b style="color:#d4dae8">{alert.get("target1",0):,.2f}</b></span>
    <span>SL ÃƒÂ¢Å¡Â¹<br><b style="color:#d4dae8">{alert.get("stop_loss",0):,.2f}</b></span>
  </div>
  <div style="margin-top:6px;display:grid;grid-template-columns:repeat(4,1fr);gap:4px;font-size:0.72rem;color:#5a7a9a;font-family:'IBM Plex Mono',monospace">
    <span>T2 ÃƒÂ¢Å¡Â¹<br><b style="color:#d4dae8">{alert.get("target2",0):,.2f}</b></span>
    <span>R:R<br><b style="color:#d4dae8">{alert.get("risk_reward",0):.2f}</b></span>
    <span>Prob<br><b style="color:#d4dae8">{alert.get("probability",0)}%</b></span>
    <span>Factors<br><b style="color:#a0c0e0;font-size:0.65rem">{alert.get("factors","ÃƒÂ¢â€šÂ¬Â")[:40]}</b></span>
  </div>
</div>
""", unsafe_allow_html=True)

    st.markdown(f"""
<div style="font-size:0.7rem;color:#2a4a6a;font-family:'IBM Plex Mono',monospace;margin-top:16px">
  ÃƒÂ¢Ã…Â¡Â¡ Volume data sourced from yfinance Ãƒâ€šÂ· Scanned {len(scan_universe)} tickers Ãƒâ€šÂ·
  Refresh every {PRICE_REFRESH_SEC}s Ãƒâ€šÂ· {fmt_ist()}
</div>
""", unsafe_allow_html=True)








