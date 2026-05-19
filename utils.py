"""Shared utility helpers."""

import datetime
import pytz
from config import IST

def now_ist():
    return datetime.datetime.now(IST)

def fmt_ist(dt=None):
    if dt is None:
        dt = now_ist()
    return dt.strftime("%d-%b-%Y %H:%M:%S IST")

def pct(val, ref):
    """Percentage change."""
    try:
        return round((val - ref) / ref * 100, 2)
    except Exception:
        return 0.0

def clamp(val, lo, hi):
    return max(lo, min(hi, val))

def color_tag(val, pos_thresh=0, neg_thresh=0):
    """Return 'green', 'red', or 'yellow' CSS class label."""
    if val > pos_thresh:
        return "green"
    elif val < neg_thresh:
        return "red"
    return "yellow"

def safe_round(v, d=2):
    try:
        return round(float(v), d)
    except Exception:
        return 0.0
