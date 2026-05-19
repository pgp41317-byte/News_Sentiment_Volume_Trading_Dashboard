"""
Fetches news from multiple RSS feeds.
Returns a list of normalised article dicts.
"""

import feedparser
import requests
import streamlit as st
import datetime
import pytz
from config import IST, RSS_FEEDS

_TIMEOUT = 8

def _parse_feed(name: str, url: str) -> list[dict]:
    """Safely parse one RSS feed."""
    articles = []
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; StockDashboard/1.0)"}
        resp = requests.get(url, timeout=_TIMEOUT, headers=headers)
        feed = feedparser.parse(resp.content)
        for entry in feed.entries[:20]:
            pub = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                pub = datetime.datetime(*entry.published_parsed[:6], tzinfo=pytz.UTC).astimezone(IST)
            articles.append({
                "source":    name,
                "title":     entry.get("title", ""),
                "summary":   entry.get("summary", entry.get("description", "")),
                "link":      entry.get("link", ""),
                "published": pub,
            })
    except Exception as e:
        articles.append({
            "source":    name,
            "title":     f"[Feed unavailable: {e}]",
            "summary":   "",
            "link":      "",
            "published": None,
            "_error":    True,
        })
    return articles


@st.cache_data(ttl=60)
def fetch_all_news() -> tuple[list[dict], dict[str, str]]:
    """
    Returns (articles_list, source_status_dict).
    source_status: {"Moneycontrol": "ok" | "error", ...}
    """
    all_articles = []
    status = {}
    for name, url in RSS_FEEDS.items():
        items = _parse_feed(name, url)
        if items and items[0].get("_error"):
            status[name] = "error"
        else:
            status[name] = "ok"
            all_articles.extend(items)

    # Sort newest first (items without date go last)
    all_articles.sort(
        key=lambda x: x["published"] or datetime.datetime.min.replace(tzinfo=pytz.UTC),
        reverse=True,
    )
    return all_articles, status
