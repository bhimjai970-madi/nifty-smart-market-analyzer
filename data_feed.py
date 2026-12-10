
from datetime import datetime, timezone

def get_market_data():

    return {
        "status": "demo",
        "message": "Official market data feed not configured",
        "source": "NO LIVE FEED",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "nifty": None,
        "change": None,
        "rsi": None,
        "macd": None,
        "ema9": None,
        "ema15": None,
        "vwap": None,
        "support": None,
        "resistance": None
    }


def get_advance_decline():

    return {
        "status": "unavailable",
        "source": "NO OFFICIAL FEED",
        "advance": None,
        "decline": None,
        "unchanged": None,
        "nifty_change": None,
        "nifty_change_percent": None
    }
