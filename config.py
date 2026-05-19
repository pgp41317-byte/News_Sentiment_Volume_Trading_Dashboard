"""Central configuration for the dashboard."""

import pytz

# â”€â”€ Timezone â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
IST = pytz.timezone("Asia/Kolkata")

# â”€â”€ Refresh intervals (seconds) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
PRICE_REFRESH_SEC   = 5
NEWS_REFRESH_SEC    = 60
VOLUME_REFRESH_SEC  = 15
EARNINGS_REFRESH_SEC = 300

# â”€â”€ Volume thresholds â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
VOLUME_SURGE_RATIO  = 1.5   # 1.5Ã— avg = notable
VOLUME_SPIKE_RATIO  = 2.5   # 2.5Ã— avg = strong signal
PRICE_MOVE_STRONG   = 1.5   # % move considered strong

# â”€â”€ RSI â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
RSI_OVERBOUGHT = 70
RSI_OVERSOLD   = 30

# â”€â”€ News feeds â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
RSS_FEEDS = {
    "Moneycontrol": "https://www.moneycontrol.com/rss/latestnews.xml",
    "Economic Times": "https://economictimes.indiatimes.com/markets/rss.cms",
    "Business Standard": "https://www.business-standard.com/rss/markets-106.rss",
    "LiveMint": "https://www.livemint.com/rss/markets",
    "CNBC TV18": "https://www.cnbctv18.com/commonfeeds/v1/eng/rss/market.xml",
    "Reuters": "https://news.google.com/rss/search?q=Reuters%20India%20stock%20market%20NSE%20BSE&hl=en-IN&gl=IN&ceid=IN:en",
    "Bloomberg": "https://news.google.com/rss/search?q=Bloomberg%20India%20stock%20market%20NSE%20BSE&hl=en-IN&gl=IN&ceid=IN:en",

    # Reuters / Bloomberg via Google News RSS because direct feeds are often restricted
    "Reuters": "https://news.google.com/rss/search?q=Reuters%20India%20stock%20market%20NSE%20OR%20BSE&hl=en-IN&gl=IN&ceid=IN:en",
    "Bloomberg": "https://news.google.com/rss/search?q=Bloomberg%20India%20stock%20market%20NSE%20OR%20BSE&hl=en-IN&gl=IN&ceid=IN:en",

    "NSE Announcements": "https://www.nseindia.com/companies-listing/corporate-filings-announcements",

}

# â”€â”€ Sector keyword map â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
SECTOR_KEYWORDS = {
    "Banking":      ["bank", "rbi", "repo rate", "credit", "npa", "nbfc", "hdfc", "sbi", "icici", "kotak", "axis"],
    "IT":           ["infosys", "tcs", "wipro", "hcl", "tech mahindra", "software", "it sector", "digital", "saas"],
    "Pharma":       ["pharma", "drug", "fda", "usfda", "medicine", "healthcare", "cipla", "sun pharma", "divi"],
    "Auto":         ["auto", "vehicle", "ev", "electric vehicle", "maruti", "tata motors", "bajaj", "tvs", "hero"],
    "Energy":       ["crude", "oil", "gas", "ongc", "reliance", "petroleum", "bpcl", "ioc", "energy"],
    "FMCG":         ["fmcg", "consumer", "hul", "itc", "nestle", "britannia", "dabur", "marico", "godrej"],
    "Metals":       ["steel", "metal", "tata steel", "jsw", "hindalco", "vedanta", "coal", "mining"],
    "Realty":       ["real estate", "realty", "housing", "dlf", "godrej properties", "oberoi", "lodha"],
    "Aviation":     ["airline", "aviation", "indigo", "spicejet", "air india", "jet fuel", "atf"],
    "Paints":       ["paint", "asian paints", "berger", "nerolac", "kansai"],
    "OMC":          ["omc", "bpcl", "ioc", "hpcl", "oil marketing"],
    "Infra":        ["infra", "infrastructure", "l&t", "irb", "road", "highway", "construction"],
    "Telecom":      ["telecom", "jio", "airtel", "vodafone", "vi", "5g", "spectrum"],
    "Capital Goods": ["siemens", "bhel", "capital goods", "engineering", "abb", "hitachi"],
}

# â”€â”€ Sentiment â†’ sector impact map â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
MACRO_IMPACT = {
    "crude_rise":   {"negative": ["Aviation", "Paints", "OMC"], "positive": ["Energy"]},
    "crude_fall":   {"positive": ["Aviation", "Paints", "OMC"], "negative": ["Energy"]},
    "rate_cut":     {"positive": ["Banking", "Realty", "Auto", "NBFC"], "negative": []},
    "rate_hike":    {"negative": ["Banking", "Realty", "Auto"], "positive": []},
    "rupee_weak":   {"positive": ["IT", "Pharma"], "negative": ["Auto", "Energy", "Aviation"]},
    "rupee_strong": {"negative": ["IT", "Pharma"], "positive": ["Auto", "Aviation"]},
    "fdi_boost":    {"positive": ["Realty", "Infra", "Capital Goods"], "negative": []},
    "gdp_strong":   {"positive": ["Banking", "Auto", "FMCG", "Infra"], "negative": []},
}

