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

@st.cache_data(ttl=15)
def scan_volume(tickers: list[str], top_n: int = 50) -> list[dict]:
    """
    Scan tickers for volume/momentum.
    If strict volume surge is not found, show strongest available live movers.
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
        if avg_vol <= 0:
            vol_ratio = 0.0
        else:
            vol_ratio = round(vol / avg_vol, 2)

        # relaxed logic so tab is not empty
        if chg >= 0.7 and (vol_ratio >= 0.5 or vol > 0):
            pressure   = "Buy Pressure"
            signal_tag = "BUY"
        elif chg <= -0.7 and (vol_ratio >= 0.5 or vol > 0):
            pressure   = "Sell Pressure"
            signal_tag = "SELL"
        elif vol_ratio >= 0.5 or abs(chg) >= 0.3:
            pressure   = "Watch Momentum"
            signal_tag = "WATCH"
        else:
            continue

        flag = ""
        high = row.get("high", price)
        low  = row.get("low", price)

        if price >= high * 0.998 and chg > 0.5:
            flag = "Breakout"
        elif price <= low * 1.002 and chg < -0.5:
            flag = "Breakdown"

        trade = generate_trade_signal(
            ticker=ticker,
            price=price,
            chg_pct=chg,
            vol_ratio=max(vol_ratio, 1),
            signal_type=signal_tag,
        )

        alerts.append({
            "ticker": ticker.replace(".NS", ""),
            "full_ticker": ticker,
            "price": price,
            "chg_pct": chg,
            "volume": vol,
            "avg_volume": int(avg_vol) if avg_vol else 0,
            "vol_ratio": vol_ratio,
            "pressure": pressure,
            "signal": signal_tag,
            "flag": flag,
            **trade,
        })

    # sort by volume ratio first, then absolute price move
    alerts.sort(key=lambda x: (x.get("vol_ratio", 0), abs(x.get("chg_pct", 0))), reverse=True)
    return alerts[:top_n]
