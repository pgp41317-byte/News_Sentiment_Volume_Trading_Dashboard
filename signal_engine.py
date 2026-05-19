"""
Trade signal generator.
Produces entry / target / stop-loss / risk-reward for a stock.
"""

from utils import safe_round

def generate_trade_signal(
    ticker: str,
    price: float,
    chg_pct: float = 0,
    vol_ratio: float = 1,
    sentiment_score: float = 0,
    signal_type: str = "WATCH",
) -> dict:
    """
    Returns dict with: action, entry, t1, t2, sl, rr, prob, reason.
    Uses simple price-action math (ATR-proxy based on chg%).
    """
    if price <= 0:
        return _empty_signal()

    # ATR proxy: use half-day range as volatility estimate
    atr_pct = max(abs(chg_pct) * 0.5, 0.5)
    atr     = price * atr_pct / 100

    if signal_type == "BUY" or (chg_pct > 1.5 and vol_ratio > 1.5 and sentiment_score >= 0):
        action  = "BUY"
        entry   = safe_round(price * 1.001)          # just above current
        t1      = safe_round(price + atr * 2)
        t2      = safe_round(price + atr * 4)
        sl      = safe_round(price - atr * 1.5)
        reward  = t1 - entry
        risk    = entry - sl
        prob    = min(85, 50 + int(vol_ratio * 5) + int(abs(sentiment_score) * 20))

    elif signal_type == "SELL" or (chg_pct < -1.5 and vol_ratio > 1.5 and sentiment_score <= 0):
        action  = "SELL"
        entry   = safe_round(price * 0.999)
        t1      = safe_round(price - atr * 2)
        t2      = safe_round(price - atr * 4)
        sl      = safe_round(price + atr * 1.5)
        reward  = entry - t1
        risk    = sl - entry
        prob    = min(85, 50 + int(vol_ratio * 5) + int(abs(sentiment_score) * 20))

    else:
        action  = "WATCH"
        entry   = price
        t1      = safe_round(price + atr * 1.5)
        t2      = safe_round(price + atr * 3)
        sl      = safe_round(price - atr * 1.2)
        reward  = t1 - entry
        risk    = entry - sl
        prob    = 50

    rr = safe_round(reward / risk, 2) if risk > 0 else 0

    factors = []
    if abs(chg_pct) > 1:
        factors.append(f"Price {'up' if chg_pct > 0 else 'down'} {abs(chg_pct):.1f}%")
    if vol_ratio > 1.5:
        factors.append(f"Volume {vol_ratio:.1f}× avg")
    if abs(sentiment_score) > 0.1:
        factors.append(f"Sentiment {'positive' if sentiment_score>0 else 'negative'} ({sentiment_score:.2f})")

    return {
        "action":      action,
        "entry":       entry,
        "target1":     t1,
        "target2":     t2,
        "stop_loss":   sl,
        "risk_reward": rr,
        "probability": prob,
        "factors":     "; ".join(factors) or "Monitoring",
    }


def _empty_signal():
    return {
        "action":"WATCH","entry":0,"target1":0,"target2":0,
        "stop_loss":0,"risk_reward":0,"probability":0,"factors":"No data",
    }
