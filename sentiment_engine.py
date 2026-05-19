"""
Lightweight keyword-based sentiment + stock mapping engine.
No external ML model needed â€” fully offline.
"""

import re
import streamlit as st
from config import SECTOR_KEYWORDS, MACRO_IMPACT

_BULLISH_WORDS = [
    "surge", "rally", "jump", "soar", "gain", "rise", "up", "profit",
    "beat", "exceed", "outperform", "record high", "buy", "upgrade",
    "positive", "strong", "growth", "expansion", "breakout", "boost",
    "win", "order", "contract", "deal", "approval", "launch",
]
_BEARISH_WORDS = [
    "crash", "fall", "drop", "decline", "slump", "loss", "miss",
    "downgrade", "cut", "weak", "negative", "warning", "recall",
    "penalty", "fine", "fraud", "scam", "debt", "default", "sell",
    "bearish", "below", "disappoint", "reject", "ban", "halt",
]

# keyword â†’ ticker mapping (company-level)
_COMPANY_KMAP = {
    "reliance":      ["RELIANCE.NS"],
    "tcs":           ["TCS.NS"],
    "infosys":       ["INFY.NS"],
    "wipro":         ["WIPRO.NS"],
    "hcl tech":      ["HCLTECH.NS"],
    "tech mahindra": ["TECHM.NS"],
    "hdfc bank":     ["HDFCBANK.NS"],
    "icici bank":    ["ICICIBANK.NS"],
    "sbi":           ["SBIN.NS"],
    "axis bank":     ["AXISBANK.NS"],
    "kotak":         ["KOTAKBANK.NS"],
    "bajaj finance": ["BAJFINANCE.NS"],
    "maruti":        ["MARUTI.NS"],
    "tata motors":   ["TATAMOTORS.NS"],
    "m&m":           ["M&M.NS"],
    "hero":          ["HEROMOTOCO.NS"],
    "bajaj auto":    ["BAJAJ-AUTO.NS"],
    "eicher":        ["EICHERMOT.NS"],
    "asian paints":  ["ASIANPAINT.NS"],
    "berger":        ["BERGEPAINT.NS"],
    "sun pharma":    ["SUNPHARMA.NS"],
    "cipla":         ["CIPLA.NS"],
    "dr reddy":      ["DRREDDY.NS"],
    "divi":          ["DIVISLAB.NS"],
    "lupin":         ["LUPIN.NS"],
    "ongc":          ["ONGC.NS"],
    "bpcl":          ["BPCL.NS"],
    "ioc":           ["IOC.NS"],
    "hpcl":          ["HINDPETRO.NS"],
    "ntpc":          ["NTPC.NS"],
    "powergrid":     ["POWERGRID.NS"],
    "coal india":    ["COALINDIA.NS"],
    "tata steel":    ["TATASTEEL.NS"],
    "jsw steel":     ["JSWSTEEL.NS"],
    "hindalco":      ["HINDALCO.NS"],
    "vedanta":       ["VEDL.NS"],
    "l&t":           ["LT.NS"],
    "siemens":       ["SIEMENS.NS"],
    "bhel":          ["BHEL.NS"],
    "dmart":         ["DMART.NS"],
    "nestle":        ["NESTLEIND.NS"],
    "hul":           ["HINDUNILVR.NS"],
    "itc":           ["ITC.NS"],
    "britannia":     ["BRITANNIA.NS"],
    "dabur":         ["DABUR.NS"],
    "marico":        ["MARICO.NS"],
    "indigo":        ["INDIGO.NS"],
    "spicejet":      ["SPICEJET.NS"],
    "zomato":        ["ZOMATO.NS"],
    "paytm":         ["PAYTM.NS"],
    "nykaa":         ["NYKAA.NS"],
    "adani":         ["ADANIENT.NS", "ADANIPORTS.NS", "ADANIGREEN.NS"],
    "tata":          ["TCS.NS", "TATAMOTORS.NS", "TATASTEEL.NS", "TATAPOWER.NS"],
    "crude":         [],  # handled via macro map
    "rbi":           ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "AXISBANK.NS"],
    "repo rate":     ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS"],
}

# sector â†’ representative tickers
_SECTOR_TICKERS = {
    "Banking":      ["HDFCBANK.NS","ICICIBANK.NS","SBIN.NS","AXISBANK.NS","KOTAKBANK.NS","INDUSINDBK.NS"],
    "IT":           ["TCS.NS","INFY.NS","HCLTECH.NS","WIPRO.NS","TECHM.NS","LTIM.NS"],
    "Pharma":       ["SUNPHARMA.NS","CIPLA.NS","DRREDDY.NS","DIVISLAB.NS","LUPIN.NS"],
    "Auto":         ["MARUTI.NS","TATAMOTORS.NS","M&M.NS","HEROMOTOCO.NS","BAJAJ-AUTO.NS"],
    "Energy":       ["RELIANCE.NS","ONGC.NS","BPCL.NS","IOC.NS","NTPC.NS","COALINDIA.NS"],
    "FMCG":         ["HINDUNILVR.NS","ITC.NS","NESTLEIND.NS","BRITANNIA.NS","DABUR.NS"],
    "Metals":       ["TATASTEEL.NS","JSWSTEEL.NS","HINDALCO.NS","VEDL.NS","NMDC.NS"],
    "Realty":       ["DLF.NS","GODREJPROP.NS","OBEROIRLTY.NS","PRESTIGE.NS"],
    "Aviation":     ["INDIGO.NS","SPICEJET.NS"],
    "Paints":       ["ASIANPAINT.NS","BERGEPAINT.NS","PIDILITIND.NS"],
    "OMC":          ["BPCL.NS","IOC.NS","HINDPETRO.NS"],
    "Infra":        ["LT.NS","IRB.NS","IRFC.NS"],
    "Telecom":      ["BHARTIARTL.NS","TTML.NS","IDEA.NS"],
    "Capital Goods":["SIEMENS.NS","BHEL.NS","ABB.NS","HAL.NS"],
}


def analyse_article(article: dict) -> dict:
    """
    Returns enriched article with:
    - sentiment_score  (-1 to +1)
    - impact           Bullish/Bearish/Neutral
    - confidence       0-100
    - affected_stocks  list of tickers
    - affected_sectors list of sector names
    - reason           explanation string
    - bullish_stocks   top 5
    - bearish_stocks   top 5
    """
    text = (article.get("title","") + " " + article.get("summary","")).lower()

    bull_count = sum(1 for w in _BULLISH_WORDS if w in text)
    bear_count = sum(1 for w in _BEARISH_WORDS if w in text)
    total = bull_count + bear_count or 1
    raw_score = (bull_count - bear_count) / total  # -1 to +1

    # Detect affected sectors
    affected_sectors = []
    for sector, kws in SECTOR_KEYWORDS.items():
        if any(kw in text for kw in kws):
            affected_sectors.append(sector)

    # Collect affected tickers
    affected_tickers = set()
    for kw, tickers in _COMPANY_KMAP.items():
        if kw in text:
            affected_tickers.update(tickers)
    for sector in affected_sectors:
        affected_tickers.update(_SECTOR_TICKERS.get(sector, []))

    # Macro overrides
    if "crude" in text and "fall" in text:
        for t in _SECTOR_TICKERS.get("Aviation",[]) + _SECTOR_TICKERS.get("Paints",[]) + _SECTOR_TICKERS.get("OMC",[]):
            affected_tickers.add(t)
    if "crude" in text and ("rise" in text or "surge" in text):
        for t in _SECTOR_TICKERS.get("Energy",[]):
            affected_tickers.add(t)

    if raw_score > 0.15:
        impact = "Bullish"
        bullish_stocks = list(affected_tickers)[:5]
        bearish_stocks = []
    elif raw_score < -0.15:
        impact = "Bearish"
        bullish_stocks = []
        bearish_stocks = list(affected_tickers)[:5]
    else:
        impact = "Neutral"
        bullish_stocks = []
        bearish_stocks = []

    confidence = min(100, int(abs(raw_score) * 100 + len(affected_sectors) * 5 + 30))

    reason_parts = []
    if bull_count:
        reason_parts.append(f"{bull_count} positive keywords")
    if bear_count:
        reason_parts.append(f"{bear_count} negative keywords")
    if affected_sectors:
        reason_parts.append(f"sectors: {', '.join(affected_sectors[:3])}")
    reason = "; ".join(reason_parts) or "Insufficient signals"

    category = classify_news_category(article)

    category = classify_news_category(article)

    return {
        **article,
        "category": category,
        "category": category,
        "sentiment_score":  round(raw_score, 3),
        "impact":           impact,
        "confidence":       confidence,
        "affected_stocks":  sorted(affected_tickers),
        "affected_sectors": affected_sectors,
        "bullish_stocks":   bullish_stocks,
        "bearish_stocks":   bearish_stocks,
        "reason":           reason,
        "rise_prob":        round(50 + raw_score * 40, 1),
        "fall_prob":        round(50 - raw_score * 40, 1),
    }
def classify_news_category(article: dict) -> str:
    text = (article.get("title", "") + " " + article.get("summary", "")).lower()

    if any(w in text for w in ["bank", "rbi", "repo", "rate cut", "rate hike", "nbfc", "loan", "credit", "npa"]):
        return "Finance / Banking"

    if any(w in text for w in ["results", "profit", "revenue", "ebitda", "margin", "quarter", "earnings"]):
        return "Results / Earnings"

    if any(w in text for w in ["government", "policy", "budget", "tax", "gst", "regulation", "sebi", "rbi"]):
        return "Policy / Regulation"

    if any(w in text for w in ["crude", "oil", "gas", "rupee", "dollar", "inflation", "gdp", "global"]):
        return "Macro / Economy"

    if any(w in text for w in ["order", "contract", "deal", "acquisition", "merger", "capex", "plant", "expansion"]):
        return "Corporate Action"

    if any(w in text for w in ["internal", "management", "ceo", "cfo", "resignation", "appointment", "board"]):
        return "Internal / Management"

    if any(w in text for w in ["fda", "usfda", "approval", "drug", "pharma"]):
        return "Pharma / Healthcare"

    if any(w in text for w in ["auto", "vehicle", "ev", "sales volume"]):
        return "Auto"

    return "General Market"

def classify_news_category(article: dict) -> str:
    text = (article.get("title", "") + " " + article.get("summary", "") + " " + article.get("source", "")).lower()

    if any(w in text for w in ["reuters", "bloomberg", "global", "us market", "wall street", "fed", "china", "europe", "japan", "nasdaq", "dow jones"]):
        return "International"

    if any(w in text for w in ["bank", "rbi", "repo", "rate cut", "rate hike", "nbfc", "loan", "credit", "npa", "bond", "yield"]):
        return "Finance / Banking"

    if any(w in text for w in ["results", "profit", "revenue", "ebitda", "margin", "quarter", "earnings", "q1", "q2", "q3", "q4"]):
        return "Results / Earnings"

    if any(w in text for w in ["ceo", "cfo", "resignation", "appointment", "board", "management", "promoter", "stake sale"]):
        return "Internal / Management"

    if any(w in text for w in ["government", "policy", "budget", "tax", "gst", "regulation", "sebi", "approval"]):
        return "Policy / Regulation"

    if any(w in text for w in ["crude", "oil", "gas", "rupee", "dollar", "inflation", "gdp", "fii", "dii"]):
        return "Macro / Economy"

    if any(w in text for w in ["order", "contract", "deal", "acquisition", "merger", "capex", "plant", "expansion"]):
        return "Corporate Action"

    if any(w in text for w in ["fda", "usfda", "drug", "pharma", "medicine", "healthcare"]):
        return "Pharma / Healthcare"

    if any(w in text for w in ["auto", "vehicle", "ev", "car sales", "two-wheeler"]):
        return "Auto"

    return "General Market"

