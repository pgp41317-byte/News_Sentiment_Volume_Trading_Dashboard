"""
Earnings calendar engine.
Attempts to fetch upcoming result dates from public sources.
Falls back to "result date unavailable" — never fakes data.
"""
import pandas as pd
import requests
import streamlit as st
import datetime
import pytz
from config import IST
from data_fetcher import fetch_ohlcv_history, fetch_live_quotes
from signal_engine import generate_trade_signal

_KNOWN_RESULTS: list[dict] = []  # populated at runtime from web

@st.cache_data(ttl=3600)
def fetch_earnings_calendar() -> list[dict]:
    """
    Try to scrape upcoming result dates.
    Returns list of {company, ticker, result_date, source}.
    """
    results = []

    # Attempt 1: NSE corporate actions (public)
    try:
        url = "https://www.nseindia.com/api/event-calendar"
        headers = {
            "User-Agent":   "Mozilla/5.0",
            "Accept":       "application/json",
            "Referer":      "https://www.nseindia.com/",
        }
        session = requests.Session()
        session.get("https://www.nseindia.com", headers=headers, timeout=5)
        resp = session.get(url, headers=headers, timeout=8)
        data = resp.json()
        today = datetime.date.today()
        for item in data:
            try:
                purpose = item.get("purpose","").lower()
                if "result" not in purpose and "financial" not in purpose:
                    continue
                dt = datetime.datetime.strptime(item["date"], "%d-%b-%Y").date()
                if dt < today:
                    continue
                results.append({
                    "company":     item.get("company_name", item.get("symbol","")),
                    "ticker":      item.get("symbol","") + ".NS",
                    "result_date": dt,
                    "source":      "NSE",
                })
            except Exception:
                pass
    except Exception:
        pass

    # Attempt 2: Moneycontrol earnings scrape (simplified)
    # (Skipped to avoid heavy scraping; can be added with BeautifulSoup)

    return results


@st.cache_data(ttl=300)
def get_earnings_alerts() -> list[dict]:
    """
    Return upcoming results within next 5 days with trade recommendation.
    """
    calendar = fetch_earnings_calendar()
    today    = datetime.date.today()
    soon     = today + datetime.timedelta(days=5)

    alerts = []
    for item in calendar:
        rd = item.get("result_date")
        if not rd or rd > soon:
            continue
        days_left = (rd - today).days

        ticker = item["ticker"]
        hist   = fetch_ohlcv_history(ticker, period="30d", interval="1d")

        price_trend = "N/A"
        vol_trend   = "N/A"
        price       = 0
        if not hist.empty and len(hist) >= 5:
            last_close = hist["Close"].iloc[-1]

            if hasattr(last_close, "iloc"):
                last_close = last_close.iloc[0]

            price = round(float(last_close), 2)
            close_series = hist["Close"]
            volume_series = hist["Volume"]

            if isinstance(close_series, pd.DataFrame):
                close_series = close_series.iloc[:, 0]

            if isinstance(volume_series, pd.DataFrame):
                volume_series = volume_series.iloc[:, 0]

            price = round(float(close_series.iloc[-1]), 2)
            price_trend = "Up" if close_series.iloc[-1] > close_series.iloc[-5] else "Down"
            vol_trend = "Rising" if volume_series.iloc[-3:].mean() > volume_series.mean() else "Stable"

        signal = generate_trade_signal(
            ticker=ticker, price=price, chg_pct=0,
            signal_type="WATCH",
        )

        alerts.append({
            **item,
            "days_left":   days_left,
            "price":       price,
            "price_trend": price_trend,
            "vol_trend":   vol_trend,
            **signal,
        })

    # If no calendar data found, show placeholder
    if not alerts:
        alerts.append({
            "company":     "NSE Calendar Unavailable",
            "ticker":      "—",
            "result_date": None,
            "source":      "—",
            "days_left":   None,
            "price":       0,
            "price_trend": "N/A",
            "vol_trend":   "N/A",
            "action":      "N/A",
            "entry":0,"target1":0,"target2":0,"stop_loss":0,
            "risk_reward":0,"probability":0,"factors":"Result date unavailable",
        })

    return alerts
