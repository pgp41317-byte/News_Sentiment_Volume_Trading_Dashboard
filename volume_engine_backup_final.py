"""
Volume surge scanner.
Identifies unusual volume with price-action confirmation.
"""

import pandas as pd
import streamlit as st
from config import VOLUME_SURGE_RATIO, VOLUME_SPIKE_RATIO, PRICE_MOVE_STRONG
from data_fetcher import fetch_live_quotes, fetch_avg_volume
from signal_engine import generate_trade_signal


@st.cache_data(ttl=15)
def scan_volume(tickers: list[str], top_n: int = 50) -> list[dict]:
    """
    Scan tickers for volume surges.
    Returns list of alert dicts sorted by volume ratio desc.
    """
    quotes = fetch_live_quotes(tickers)
    if quotes.empty:
        return []

    alerts = []
    for _, row in quotes.iterrows():
        ticker = row["ticker"]
        price  = row["price"]
        chg    = row["chg_pct"]
        vol    = row["volume"]

        avg_vol = fetch_avg_volume(ticker)
        if avg_vol < 1000:
            continue

        vol_ratio = round(vol / avg_vol, 2) if avg_vol else 0

        if vol_ratio < VOLUME_SURGE_RATIO:
            continue

        # Classify pressure
        if chg >= PRICE_MOVE_STRONG and vol_ratio >= VOLUME_SURGE_RATIO:
            pressure   = "Strong Buy"
            signal_tag = "BUY"
        elif chg <= -PRICE_MOVE_STRONG and vol_ratio >= VOLUME_SURGE_RATIO:
            pressure   = "Strong Sell"
            signal_tag = "SELL"
        elif vol_ratio >= VOLUME_SPIKE_RATIO:
            pressure   = "Volume Spike"
            signal_tag = "WATCH"
        else:
            pressure   = "Moderate"
            signal_tag = "WATCH"

        # Breakout / Breakdown check
        flag = ""
        high = row.get("high", price)
        low  = row.get("low",  price)
        if price >= high * 0.998 and chg > 1:
            flag = "🚀 Breakout"
        elif price <= low * 1.002 and chg < -1:
            flag = "💣 Breakdown"

        trade = generate_trade_signal(
            ticker=ticker, price=price, chg_pct=chg,
            vol_ratio=vol_ratio, signal_type=signal_tag,
        )

        alerts.append({
            "ticker":     ticker.replace(".NS",""),
            "full_ticker":ticker,
            "price":      price,
            "chg_pct":    chg,
            "volume":     vol,
            "avg_volume": int(avg_vol),
            "vol_ratio":  vol_ratio,
            "pressure":   pressure,
            "signal":     signal_tag,
            "flag":       flag,
            **trade,
        })

    alerts.sort(key=lambda x: x["vol_ratio"], reverse=True)
    return alerts[:top_n]
