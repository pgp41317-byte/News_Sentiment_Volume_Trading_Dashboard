"""
Fetches OHLCV price data from yfinance.
Uses batch downloads and caching to avoid rate limits.
"""

import yfinance as yf
import pandas as pd
import streamlit as st
import datetime
from utils import now_ist

@st.cache_data(ttl=5)
def fetch_live_quotes(tickers: list[str], batch_size: int = 50) -> pd.DataFrame:
    """
    Download 1-day 1-min bars for all tickers in batches.
    Returns a flat DataFrame with one row per ticker (latest bar).
    """
    results = []
    for i in range(0, len(tickers), batch_size):
        chunk = tickers[i:i + batch_size]
        try:
            raw = yf.download(
                chunk,
                period="1d",
                interval="1m",
                progress=False,
                threads=True,
                group_by="ticker",
            )
            for ticker in chunk:
                try:
                    if len(chunk) == 1:
                        df = raw
                    else:
                        df = raw[ticker]
                    if df.empty:
                        continue
                    last = df.iloc[-1]
                    open_ = df.iloc[0]["Open"]
                    results.append({
                        "ticker":  ticker,
                        "price":   round(float(last["Close"]), 2),
                        "open":    round(float(open_), 2),
                        "high":    round(float(df["High"].max()), 2),
                        "low":     round(float(df["Low"].min()), 2),
                        "volume":  int(df["Volume"].sum()),
                        "chg_pct": round((float(last["Close"]) - float(open_)) / float(open_) * 100, 2),
                    })
                except Exception:
                    pass
        except Exception:
            pass
    return pd.DataFrame(results) if results else pd.DataFrame()


@st.cache_data(ttl=30)
def fetch_ohlcv_history(ticker: str, period: str = "60d", interval: str = "1d") -> pd.DataFrame:
    """Fetch historical OHLCV for a single ticker."""
    try:
        df = yf.download(ticker, period=period, interval=interval, progress=False)
        df.dropna(inplace=True)
        return df
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=30)
def fetch_avg_volume(ticker: str, days: int = 20) -> float:
    """Return 20-day average daily volume safely."""
    df = fetch_ohlcv_history(ticker, period="30d", interval="1d")

    if df.empty or "Volume" not in df.columns:
        return 0.0

    volume_data = df["Volume"]

    if isinstance(volume_data, pd.DataFrame):
        volume_data = volume_data.iloc[:, 0]

    try:
        avg_vol = volume_data.tail(days).mean()

        if hasattr(avg_vol, "iloc"):
            avg_vol = avg_vol.iloc[0]

        return float(avg_vol)
    except Exception:
        return 0.0


@st.cache_data(ttl=5)
def fetch_index_quotes() -> dict:
    """Fetch NIFTY and Bank NIFTY live prices."""
    out = {}
    for sym, label in [("^NSEI", "NIFTY"), ("^NSEBANK", "BANKNIFTY")]:
        try:
            t = yf.Ticker(sym)
            hist = t.history(period="1d", interval="1m")
            if not hist.empty:
                price = round(float(hist["Close"].iloc[-1]), 2)
                open_ = round(float(hist["Open"].iloc[0]), 2)
                chg   = round((price - open_) / open_ * 100, 2)
                out[label] = {"price": price, "open": open_, "chg_pct": chg}
        except Exception:
            out[label] = {"price": 0, "open": 0, "chg_pct": 0}
    return out
