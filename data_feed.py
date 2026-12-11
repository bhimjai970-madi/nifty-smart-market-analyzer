
from datetime import datetime, timezone
import math


# =====================================
# NIFTY SMART MARKET ANALYZER
# LIVE DATA ENGINE
# =====================================

DATA_MODE = "LIVE"
DATA_SOURCE = "NOT_CONNECTED"


def live_data_status():
    return {
        "status": "unavailable",
        "mode": DATA_MODE,
        "source": DATA_SOURCE,
        "message": "Official market data provider not connected"
    }


# =====================================
# EMA
# =====================================

def ema(values, period):

    if len(values) < period:
        return []

    result = [None] * (period - 1)

    current = sum(values[:period]) / period
    result.append(current)

    multiplier = 2 / (period + 1)

    for value in values[period:]:
        current = (
            value * multiplier
            + current * (1 - multiplier)
        )
        result.append(current)

    return result


# =====================================
# EMA ANGLE
# =====================================

def calculate_angle(values):

    valid = [v for v in values if v is not None]

    if len(valid) < 2 or valid[-2] == 0:
        return None

    slope = (
        (valid[-1] - valid[-2])
        / valid[-2] * 100
    )

    return round(
        math.degrees(math.atan(slope * 100)), 2
    )


# =====================================
# WILDER RSI
# =====================================

def calculate_rsi(values, period=14):

    if len(values) <= period:
        return None

    changes = [
        values[i] - values[i - 1]
        for i in range(1, len(values))
    ]

    gains = [max(x, 0) for x in changes]
    losses = [max(-x, 0) for x in changes]

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(gains)):

        avg_gain = (
            avg_gain * (period - 1) + gains[i]
        ) / period

        avg_loss = (
            avg_loss * (period - 1) + losses[i]
        ) / period

    if avg_loss == 0:
        return 100.0 if avg_gain > 0 else 50.0

    rs = avg_gain / avg_loss

    return round(
        100 - (100 / (1 + rs)), 2
    )


# =====================================
# SESSION VWAP
# =====================================

def calculate_vwap(candles):

    total_value = 0
    total_volume = 0

    for candle in candles:

        required = ["high", "low", "close", "volume"]

        if any(k not in candle for k in required):
            return None

        typical_price = (
            candle["high"]
            + candle["low"]
            + candle["close"]
        ) / 3

        volume = candle["volume"]

        total_value += typical_price * volume
        total_volume += volume

    if total_volume <= 0:
        return None

    return round(
        total_value / total_volume, 2
    )


# =====================================
# SUPPORT / RESISTANCE
# =====================================

def calculate_levels(candles, lookback=20):

    if len(candles) < lookback:
        return {
            "support": None,
            "resistance": None
        }

    recent = candles[-lookback:]

    return {
        "support": round(
            min(c["low"] for c in recent), 2
        ),
        "resistance": round(
            max(c["high"] for c in recent), 2
        )
    }


# =====================================
# OI ANALYSIS
# =====================================

def analyze_buildup(candles):

    if len(candles) < 2:
        return {
            "status": "unavailable",
            "signal": "INSUFFICIENT DATA"
        }

    current = candles[-1]
    previous = candles[-2]

    required = ["close", "oi", "volume"]

    if any(
        key not in current or key not in previous
        for key in required
    ):
        return {
            "status": "unavailable",
            "signal": "OFFICIAL OI DATA NOT AVAILABLE"
        }

    price_change = current["close"] - previous["close"]
    oi_change = current["oi"] - previous["oi"]

    if price_change > 0 and oi_change > 0:
        signal = "LONG BUILDUP"

    elif price_change < 0 and oi_change > 0:
        signal = "SHORT BUILDUP"

    elif price_change > 0 and oi_change < 0:
        signal = "SHORT COVERING"

    elif price_change < 0 and oi_change < 0:
        signal = "LONG UNWINDING"

    else:
        signal = "NO CLEAR SIGNAL"

    return {
        "status": "available",
        "signal": signal,
        "price_change": round(price_change, 2),
        "oi_change": oi_change,
        "volume": current["volume"]
    }


# =====================================
# TIMEFRAME ANALYSIS
# =====================================

def analyze_timeframe(candles):

    if not candles:
        return {
            "status": "unavailable",
            "message": "NO LIVE CANDLES"
        }

    if len(candles) < 51:
        return {
            "status": "unavailable",
            "message": "AT LEAST 51 CANDLES REQUIRED"
        }

    closes = [float(c["close"]) for c in candles]

    e9 = ema(closes, 9)
    e15 = ema(closes, 15)
    e21 = ema(closes, 21)
    e51 = ema(closes, 51)

    price = closes[-1]

    crossover = "NONE"

    if e9[-2] <= e15[-2] and e9[-1] > e15[-1]:
        crossover = "BULLISH CROSSOVER"

    elif e9[-2] >= e15[-2] and e9[-1] < e15[-1]:
        crossover = "BEARISH CROSSOVER"

    if e9[-1] > e15[-1] > e21[-1] > e51[-1]:
        trend = "BULLISH"

    elif e9[-1] < e15[-1] < e21[-1] < e51[-1]:
        trend = "BEARISH"

    else:
        trend = "MIXED"

    recent = candles[-20:]

    top = max(c["high"] for c in recent)
    bottom = min(c["low"] for c in recent)

    sideways = (
        (top - bottom) / price < 0.003
    )

    if sideways:
        trend = "SIDEWAYS"

    vwap = calculate_vwap(candles)
    levels = calculate_levels(candles)

    momentum = (
        "UP" if closes[-1] > closes[-2]
        else "DOWN" if closes[-1] < closes[-2]
        else "NEUTRAL"
    )

    return {
        "status": "available",

        "price": round(price, 2),

        "ema9": round(e9[-1], 2),
        "ema15": round(e15[-1], 2),
        "ema21": round(e21[-1], 2),
        "ema51": round(e51[-1], 2),

        "ema9_angle": calculate_angle(e9),
        "ema15_angle": calculate_angle(e15),
        "ema21_angle": calculate_angle(e21),
        "ema51_angle": calculate_angle(e51),

        "crossover": crossover,
        "trend": trend,

        "vwap": vwap,

        "vwap_position": (
            "ABOVE VWAP" if vwap is not None and price > vwap
            else "BELOW VWAP" if vwap is not None and price < vwap
            else "AT VWAP / UNAVAILABLE"
        ),

        "rsi": calculate_rsi(closes),

        "momentum_direction": momentum,

        "sideways_box": {
            "enabled": sideways,
            "top": round(top, 2),
            "bottom": round(bottom, 2)
        },

        "support": levels["support"],
        "resistance": levels["resistance"],

        "buildup_analysis": analyze_buildup(candles),

        "candles": candles[-60:]
    }


# =====================================
# MARKET DATA
# =====================================

def get_market_data():

    return {
        "status": "unavailable",
        "mode": "LIVE",
        "source": "NOT_CONNECTED",
        "message": "Connect official broker API to receive live data",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "nifty": None,
        "change": None,
        "rsi": None,
        "macd": None,

        "ema9": None,
        "ema15": None,
        "ema21": None,
        "ema51": None,

        "vwap": None,
        "support": None,
        "resistance": None,

        "analysis": live_data_status()
    }


# =====================================
# ADVANCE / DECLINE
# =====================================

def get_advance_decline():

    return {
        "status": "unavailable",
        "source": "OFFICIAL FEED NOT CONNECTED",
        "advance": None,
        "decline": None,
        "unchanged": None,
        "nifty_change": None,
        "nifty_change_percent": None
    }
