
from datetime import datetime
import random
import math

# ==========================================
# NIFTY SMART MARKET ANALYZER - V3
# DEMO / SIMULATED DATA ONLY
# ==========================================

DATA_MODE = "DEMO"
DATA_SOURCE = "SIMULATED DATA"


def live_data_status():
    return {
        "status": "demo",
        "mode": DATA_MODE,
        "source": DATA_SOURCE,
        "live_feed_connected": False,
        "message": "Official Live Market Feed is not connected."
    }


# ==========================================
# CANDLE GENERATOR
# ==========================================

def make_candles(count=100):
    now = datetime.now()
    # Demo data changes approximately once per minute
    seed = int(now.timestamp() // 60)
    rng = random.Random(seed)

    price = 25000.0
    candles = []

    for i in range(count):
        change = rng.uniform(-25, 25)
        open_price = price
        close_price = max(1, open_price + change)

        high_price = max(open_price, close_price) + rng.uniform(2, 12)
        low_price = min(open_price, close_price) - rng.uniform(2, 12)

        volume = rng.randint(10000, 100000)
        oi = rng.randint(100000, 500000)

        candles.append({
            "time": i,
            "open": round(open_price, 2),
            "high": round(high_price, 2),
            "low": round(low_price, 2),
            "close": round(close_price, 2),
            "volume": volume,
            "oi": oi
        })

        price = close_price

    return candles


# ==========================================
# EMA
# ==========================================

def calculate_ema(values, period):
    if not values:
        return []

    multiplier = 2 / (period + 1)
    result = []
    ema_value = values[0]

    for value in values:
        ema_value = (value * multiplier) + (
            ema_value * (1 - multiplier)
        )
        result.append(ema_value)

    return result


# ==========================================
# RSI
# ==========================================

def calculate_rsi(values, period=14):
    if len(values) <= period:
        return None

    gains = []
    losses = []

    for i in range(1, len(values)):
        change = values[i] - values[i - 1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))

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
        return 100.0

    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


# ==========================================
# VWAP
# ==========================================

def calculate_vwap(candles):
    total_pv = 0
    total_volume = 0

    for candle in candles:
        typical_price = (
            candle["high"] +
            candle["low"] +
            candle["close"]
        ) / 3

        volume = candle["volume"]
        total_pv += typical_price * volume
        total_volume += volume

    if total_volume == 0:
        return None

    return total_pv / total_volume


# ==========================================
# MACD
# ==========================================

def calculate_macd(values):
    ema12 = calculate_ema(values, 12)
    ema26 = calculate_ema(values, 26)

    macd_line = [
        a - b for a, b in zip(ema12, ema26)
    ]

    signal_line = calculate_ema(macd_line, 9)

    histogram = [
        a - b for a, b in zip(macd_line, signal_line)
    ]

    return {
        "macd": macd_line[-1],
        "signal": signal_line[-1],
        "histogram": histogram[-1]
    }


# ==========================================
# BOLLINGER BANDS
# ==========================================

def calculate_bollinger(values, period=20):
    if len(values) < period:
        return None

    recent = values[-period:]
    average = sum(recent) / period

    variance = sum(
        (x - average) ** 2 for x in recent
    ) / period

    standard_deviation = math.sqrt(variance)

    return {
        "middle": average,
        "upper": average + (2 * standard_deviation),
        "lower": average - (2 * standard_deviation)
    }


# ==========================================
# ATR
# ==========================================

def calculate_atr(candles, period=14):
    if len(candles) <= period:
        return None

    true_ranges = []

    for i in range(1, len(candles)):
        current = candles[i]
        previous = candles[i - 1]

        tr = max(
            current["high"] - current["low"],
            abs(current["high"] - previous["close"]),
            abs(current["low"] - previous["close"])
        )

        true_ranges.append(tr)

    atr = sum(true_ranges[:period]) / period

    for tr in true_ranges[period:]:
        atr = ((atr * (period - 1)) + tr) / period

    return atr


# ==========================================
# SUPERTREND
# ==========================================

def calculate_supertrend(candles, period=10, multiplier=3):
    atr = calculate_atr(candles, period)

    if atr is None:
        return None

    recent = candles[-period:]
    high_avg = sum(c["high"] for c in recent) / period
    low_avg = sum(c["low"] for c in recent) / period

    basic_upper = (
        (high_avg + low_avg) / 2
    ) + multiplier * atr

    basic_lower = (
        (high_avg + low_avg) / 2
    ) - multiplier * atr

    current_price = candles[-1]["close"]

    if current_price >= basic_lower:
        return {
            "value": basic_lower,
            "trend": "Bullish"
        }

    return {
        "value": basic_upper,
        "trend": "Bearish"
    }


# ==========================================
# SUPPORT AND RESISTANCE
# ==========================================

def calculate_levels(candles):
    recent = candles[-20:]

    support1 = min(c["low"] for c in recent)
    resistance1 = max(c["high"] for c in recent)

    previous = candles[-40:-20]

    if previous:
        support2 = min(c["low"] for c in previous)
        resistance2 = max(c["high"] for c in previous)
    else:
        support2 = support1
        resistance2 = resistance1

    return {
        "S1": round(support1, 2),
        "S2": round(support2, 2),
        "R1": round(resistance1, 2),
        "R2": round(resistance2, 2)
    }


# ==========================================
# TIMEFRAME ANALYSIS
# ==========================================

def analyze_timeframe(candles):
    if len(candles) < 51:
        return {
            "status": "error",
            "message": "At least 51 candles are required."
        }

    closes = [c["close"] for c in candles]
    current_price = closes[-1]

    ema9 = calculate_ema(closes, 9)[-1]
    ema15 = calculate_ema(closes, 15)[-1]
    ema21 = calculate_ema(closes, 21)[-1]
    ema51 = calculate_ema(closes, 51)[-1]

    rsi = calculate_rsi(closes)
    vwap = calculate_vwap(candles)
    macd = calculate_macd(closes)
    bollinger = calculate_bollinger(closes)
    atr = calculate_atr(candles)
    supertrend = calculate_supertrend(candles)
    levels = calculate_levels(candles)

    if ema9 > ema15 > ema21 > ema51:
        trend = "Bullish"
    elif ema9 < ema15 < ema21 < ema51:
        trend = "Bearish"
    else:
        trend = "Sideways / Mixed"

    if macd["histogram"] > 0:
        macd_signal = "Positive"
    elif macd["histogram"] < 0:
        macd_signal = "Negative"
    else:
        macd_signal = "Neutral"

    if rsi is None:
        rsi_signal = "Unavailable"
    elif rsi >= 60:
        rsi_signal = "Positive"
    elif rsi <= 40:
        rsi_signal = "Negative"
    else:
        rsi_signal = "Neutral"

    if vwap is not None and current_price > vwap:
        vwap_signal = "Above VWAP"
    else:
        vwap_signal = "Below VWAP"

    if atr is not None and atr >= 30:
        volatility = "High"
    elif atr is not None and atr >= 15:
        volatility = "Medium"
    else:
        volatility = "Low"

    return {
        "status": "demo",
        "mode": DATA_MODE,
        "price": round(current_price, 2),
        "trend": trend,

        "indicators": {
            "EMA9": round(ema9, 2),
            "EMA15": round(ema15, 2),
            "EMA21": round(ema21, 2),
            "EMA51": round(ema51, 2),

            "RSI": round(rsi, 2) if rsi is not None else None,
            "VWAP": round(vwap, 2) if vwap is not None else None,
            "VWAP_Signal": vwap_signal,

            "MACD": round(macd["macd"], 2),
            "MACD_Signal": round(macd["signal"], 2),
            "MACD_Histogram": round(macd["histogram"], 2),
            "MACD_Trend": macd_signal,

            "Bollinger_Upper": (
                round(bollinger["upper"], 2)
                if bollinger else None
            ),
            "Bollinger_Middle": (
                round(bollinger["middle"], 2)
                if bollinger else None
            ),
            "Bollinger_Lower": (
                round(bollinger["lower"], 2)
                if bollinger else None
            ),

            "ATR": round(atr, 2) if atr is not None else None,
            "Volatility": volatility,

            "Supertrend": (
                round(supertrend["value"], 2)
                if supertrend else None
            ),
            "Supertrend_Trend": (
                supertrend["trend"]
                if supertrend else "Unavailable"
            )
        },

        "signals": {
            "RSI": rsi_signal,
            "MACD": macd_signal,
            "VWAP": vwap_signal
        },

        "support_resistance": levels,
        "candles": candles
    }


# ==========================================
# MARKET DATA API
# ==========================================

def get_market_data():
    candles = make_candles(100)
    analysis = analyze_timeframe(candles)

    return {
        "status": "demo",
        "mode": DATA_MODE,
        "source": DATA_SOURCE,
        "live_feed_connected": False,
        "checked_at": datetime.now().isoformat(),
        "price": candles[-1]["close"],
        "analysis": analysis
    }


# ==========================================
# ADVANCE / DECLINE
# ==========================================

def get_advance_decline():
    return {
        "status": "unavailable",
        "mode": DATA_MODE,
        "advances": None,
        "declines": None,
        "unchanged": None,
        "message": "Official NSE Advance/Decline feed is not connected."
    }

# ==========================================
# V4 - OI BUILDUP ANALYSIS
# DEMO DATA ONLY
# ==========================================

def analyze_oi_buildup(candles):
    if len(candles) < 2:
        return {"status": "unavailable"}

    previous = candles[-2]
    current = candles[-1]

    price_change = current["close"] - previous["close"]
    oi_change = current["oi"] - previous["oi"]

    if price_change > 0 and oi_change > 0:
        category = "LONG BUILDUP"
        color = "green"
    elif price_change < 0 and oi_change > 0:
        category = "SHORT BUILDUP"
        color = "red"
    elif price_change > 0 and oi_change < 0:
        category = "SHORT COVERING"
        color = "yellow"
    elif price_change < 0 and oi_change < 0:
        category = "LONG UNWINDING"
        color = "orange"
    else:
        category = "NEUTRAL"
        color = "grey"

    return {
        "status": "demo",
        "category": category,
        "color": color,
        "price_change": round(price_change, 2),
        "oi_change": oi_change,
        "note": "Simulated OI classification"
    }


# ==========================================
# V4 - VOLUME ANALYSIS
# ==========================================

def analyze_volume(candles):
    if len(candles) < 5:
        return {"status": "unavailable"}

    recent = candles[-5:]
    volumes = [c["volume"] for c in recent]

    current_volume = volumes[-1]
    average_volume = sum(volumes[:-1]) / 4

    if current_volume > average_volume * 1.2:
        signal = "HIGH VOLUME"
    elif current_volume < average_volume * 0.8:
        signal = "LOW VOLUME"
    else:
        signal = "NORMAL VOLUME"

    return {
        "status": "demo",
        "current_volume": current_volume,
        "average_volume": round(average_volume, 2),
        "signal": signal,
        "timeframe": "5m",
        "note": "Simulated volume"
    }


# ==========================================
# V4 - 100 POINT PRICE ALERT
# ==========================================

_last_alert_bucket = None


def analyze_price_alert(price):
    global _last_alert_bucket

    bucket = int(float(price) // 100) * 100

    if _last_alert_bucket is None:
        message = "Alert system initialized"
    elif bucket > _last_alert_bucket:
        message = "UPWARD 100-POINT ZONE CROSSED"
    elif bucket < _last_alert_bucket:
        message = "DOWNWARD 100-POINT ZONE CROSSED"
    else:
        message = "No new 100-point crossing"

    _last_alert_bucket = bucket

    return {
        "status": "demo",
        "current_zone": bucket,
        "message": message,
        "note": "Demo price alert"
    }


# ==========================================
# V4 - RULE BASED AI MARKET ANALYSIS
# ==========================================

def analyze_ai_prediction(analysis):
    indicators = analysis.get("indicators", {})
    signals = analysis.get("signals", {})

    score = 0

    if analysis.get("trend") == "Bullish":
        score += 2
    elif analysis.get("trend") == "Bearish":
        score -= 2

    if indicators.get("MACD_Histogram", 0) > 0:
        score += 1
    else:
        score -= 1

    rsi = indicators.get("RSI")

    if rsi is not None:
        if rsi >= 55:
            score += 1
        elif rsi <= 45:
            score -= 1

    if signals.get("VWAP") == "Above VWAP":
        score += 1
    elif signals.get("VWAP") == "Below VWAP":
        score -= 1

    if score >= 3:
        view = "BULLISH"
    elif score <= -3:
        view = "BEARISH"
    else:
        view = "NEUTRAL / SIDEWAYS"

    return {
        "status": "demo",
        "method": "RULE BASED ANALYSIS",
        "score": score,
        "maximum_score": 5,
        "prediction": view,
        "message": "Educational simulated analysis only."
    }


# ==========================================
# V4 - COMBINED ANALYSIS
# ==========================================

def get_v4_analysis(candles, analysis):
    return {
        "mode": "DEMO",
        "oi_analysis": analyze_oi_buildup(candles),
        "volume_analysis": analyze_volume(candles),
        "price_alert": analyze_price_alert(analysis["price"]),
        "ai_prediction": analyze_ai_prediction(analysis)
    }
