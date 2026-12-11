
from datetime import datetime, timezone
import math
import random


# =====================================
# NIFTY SMART MARKET ANALYZER V2
# DEMO DATA ENGINE
# =====================================

DATA_MODE = "DEMO"
DATA_SOURCE = "SIMULATED DATA"


def live_data_status():
    return {
        "status": "unavailable",
        "mode": DATA_MODE,
        "source": DATA_SOURCE,
        "message": "Official market data provider not connected"
    }


# =====================================
# DEMO CANDLE GENERATOR
# =====================================

def make_candles(count=60):

    rng = random.Random(20261211)

    candles = []
    price = 25000.0
    oi = 110000

    for i in range(count):

        open_price = price

        change = rng.uniform(-9, 9)
        close_price = open_price + change

        high = max(open_price, close_price) + rng.uniform(1, 5)
        low = min(open_price, close_price) - rng.uniform(1, 5)

        volume = rng.randint(500, 4500)
        oi += rng.randint(-100, 150)

        candles.append({
            "open": round(open_price, 2),
            "high": round(high, 2),
            "low": round(low, 2),
            "close": round(close_price, 2),
            "volume": volume,
            "oi": oi
        })

        price = close_price

    return candles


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
# RSI - WILDER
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

    return round(100 - (100 / (1 + rs)), 2)


# =====================================
# VWAP
# =====================================

def calculate_vwap(candles):

    total_value = 0
    total_volume = 0

    for candle in candles:

        required = ["high", "low", "close", "volume"]

        if any(k not in candle for k in required):
            return None

        volume = candle["volume"]

        if volume < 0:
            return None

        typical_price = (
            candle["high"]
            + candle["low"]
            + candle["close"]
        ) / 3

        total_value += typical_price * volume
        total_volume += volume

    if total_volume <= 0:
        return None

    return round(total_value / total_volume, 2)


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
            min(float(c["low"]) for c in recent), 2
        ),
        "resistance": round(
            max(float(c["high"]) for c in recent), 2
        )
    }


# =====================================
# OI + VOLUME ANALYSIS
# =====================================

def analyze_buildup(candles):

    unavailable = {
        "status": "unavailable",
        "signal": "INSUFFICIENT DATA",
        "volume_confirmed": False
    }

    if len(candles) < 21:
        return unavailable

    current = candles[-1]
    previous = candles[-2]

    required = ["close", "oi", "volume"]

    if any(
        key not in current or key not in previous
        for key in required
    ):
        return unavailable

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

    previous_volumes = [
        c["volume"] for c in candles[-21:-1]
    ]

    average_volume = (
        sum(previous_volumes) / len(previous_volumes)
    )

    volume_ratio = (
        current["volume"] / average_volume
        if average_volume > 0 else 0
    )

    volume_confirmed = volume_ratio >= 1.0

    return {
        "status": "demo",
        "signal": signal,
        "description": (
            f"Price {'UP' if price_change > 0 else 'DOWN' if price_change < 0 else 'FLAT'} "
            f"+ OI {'UP' if oi_change > 0 else 'DOWN' if oi_change < 0 else 'FLAT'}"
        ),
        "price": round(current["close"], 2),
        "price_change": round(price_change, 2),
        "oi": current["oi"],
        "oi_change": oi_change,
        "volume": current["volume"],
        "average_volume": round(average_volume, 2),
        "volume_ratio": round(volume_ratio, 2),
        "volume_confirmed": volume_confirmed,
        "volume_direction": (
            "UP" if volume_confirmed else "LOW"
        ),
        "strength": (
            "HIGH" if volume_ratio >= 1.5
            else "MEDIUM" if volume_confirmed
            else "LOW"
        ),
        "message": (
            "Volume confirmed"
            if volume_confirmed
            else "Volume not confirmed"
        )
    }


# =====================================
# TIMEFRAME ANALYSIS
# =====================================

def analyze_timeframe(candles):

    if not candles:
        return {
            "status": "unavailable",
            "message": "NO CANDLE DATA"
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

    bullish_structure = (
        e9[-1] > e15[-1] > e21[-1] > e51[-1]
    )

    bearish_structure = (
        e9[-1] < e15[-1] < e21[-1] < e51[-1]
    )

    recent = candles[-20:]

    top = max(float(c["high"]) for c in recent)
    bottom = min(float(c["low"]) for c in recent)

    range_percent = (
        (top - bottom) / price * 100
        if price else 0
    )

    # Sideways only when EMA structure is not aligned.
    sideways = (
        range_percent < 0.15
        and not bullish_structure
        and not bearish_structure
    )

    if bullish_structure:
        trend = "BULLISH"

    elif bearish_structure:
        trend = "BEARISH"

    elif sideways:
        trend = "SIDEWAYS"

    else:
        trend = "MIXED"

    vwap = calculate_vwap(candles)
    levels = calculate_levels(candles)

    momentum = (
        "UP" if closes[-1] > closes[-2]
        else "DOWN" if closes[-1] < closes[-2]
        else "NEUTRAL"
    )

    rsi = calculate_rsi(closes)

    return {
        "status": "demo",
        "data_mode": "SIMULATED",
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

        "rsi": rsi,
        "momentum_direction": momentum,

        "sideways_box": {
            "enabled": sideways,
            "top": round(top, 2),
            "bottom": round(bottom, 2),
            "range_percent": round(range_percent, 3)
        },

        "support": levels["support"],
        "resistance": levels["resistance"],

        "buildup_analysis": analyze_buildup(candles),

        "candles": candles[-60:]
    }


# =====================================
# MARKET DATA API
# =====================================

def get_market_data():

    candles = make_candles()
    analysis = analyze_timeframe(candles)

    return {
        "status": "demo",
        "mode": "DEMO",
        "source": DATA_SOURCE,
        "message": "SIMULATED DATA - NOT LIVE MARKET DATA",

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "nifty": analysis.get("price"),
        "change": None,
        "rsi": analysis.get("rsi"),
        "macd": None,

        "ema9": analysis.get("ema9"),
        "ema15": analysis.get("ema15"),
        "ema21": analysis.get("ema21"),
        "ema51": analysis.get("ema51"),

        "vwap": analysis.get("vwap"),
        "support": analysis.get("support"),
        "resistance": analysis.get("resistance"),

        "analysis": analysis
    }


# =====================================
# ADVANCE / DECLINE
# =====================================

def get_advance_decline():

    return {
        "status": "unavailable",
        "mode": "DEMO",
        "source": "OFFICIAL FEED NOT CONNECTED",
        "advance": None,
        "decline": None,
        "unchanged": None,
        "nifty_change": None,
        "nifty_change_percent": None
    }
