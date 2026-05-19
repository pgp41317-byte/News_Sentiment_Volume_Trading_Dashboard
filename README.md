# News Sentiment & Volume Trading Dashboard

Bloomberg-style dark terminal for Indian stock market.
Covers NSE: NIFTY 500 + F&O universe (~700+ stocks), NIFTY, BANKNIFTY.

## Quick Start

```powershell
cd C:\Users\dharm\OneDrive\Desktop\StockDashboard
python -m create_sentiment_volume_dashboard
cd News_Sentiment_Volume_Trading_Dashboard
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Features

### TAB 1 — News & Sentiment Trading
- Live RSS feeds: Moneycontrol, Economic Times, Business Standard, LiveMint, CNBC TV18
- Per-article: sentiment score, bullish/bearish classification, affected stocks & sectors
- Trade recommendations: entry, T1, T2, stop-loss, risk-reward, probability
- Earnings calendar: upcoming results with pre-result strategy
- All data is REAL — no dummy numbers. Unavailable data shows clear warnings.

### TAB 2 — Volume Trading
- Scans 300+ NSE stocks every 15 seconds for unusual volume
- Detects: Large Buy, Large Sell, Breakout, Breakdown
- Shows: volume ratio, buy/sell pressure, entry/target/SL per alert
- Visual surge bar per alert

## Auto-Refresh
- Uses `streamlit-autorefresh` if installed (preferred)
- Falls back to HTML meta-refresh
- Price data: 5-second TTL
- News data: 60-second TTL
- Volume scan: 15-second TTL

## Data Sources
| Source | Data | TTL |
|--------|------|-----|
| yfinance | OHLCV, live prices | 5s |
| RSS feeds (6 sources) | News headlines | 60s |
| NSE API | Earnings calendar | 1h |
| NSE CSV | Universe expansion | 1h |

## Limitations
- yfinance may throttle heavy batch downloads — start with small universe subsets
- NSE earnings calendar API may require session cookies (CAPTCHA); fallback shows warning
- Sentiment is keyword-based (no ML model) — confidence scores are heuristic
- F&O open interest data requires paid NSE data feed (not included)

## File Structure
```
app.py              — Main Streamlit dashboard
config.py           — Constants, sector maps, RSS URLs
universe.py         — Ticker universe manager
data_fetcher.py     — yfinance price/OHLCV fetcher
news_engine.py      — RSS feed aggregator
sentiment_engine.py — Keyword sentiment + stock mapper
volume_engine.py    — Volume surge scanner
signal_engine.py    — Trade signal generator (entry/SL/TP)
earnings_engine.py  — NSE earnings calendar
utils.py            — Shared helpers
requirements.txt    — Python dependencies
```

## Ticker Notes
- All NSE stocks use `.NS` suffix for yfinance
- NIFTY index: `^NSEI`
- Bank NIFTY: `^NSEBANK`
- Problematic/delisted tickers are skipped silently
