
from datetime import datetime
import random
import math
import time

# ==========================================
# NIFTY SMART MARKET ANALYZER V4.1
# DEMO / SIMULATED DATA ONLY
# ==========================================

DATA_MODE = "DEMO"
DATA_SOURCE = "SIMULATED DATA"

TIMEFRAME_MINUTES = {
    "1m": 1,
    "5m": 5,
    "15m": 15,
    "30m": 30,
    "1h": 60,
    "1d": 390
}

_CANDLE_CACHE = []
_CACHE_LAST_SLOT = None
_LAST_ALERT_BUCKET = None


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

def generate_one_candle(slot, open_price):
    rng = random.Random(slot + 20261211)

    change = rng.uniform(-4, 4)
    close_price = max(1, open_price + change)

    high_price = max(open_price, close_price) + rng.uniform(1, 5)
    low_price = min(open_price, close_price) - rng.uniform(1, 5)

    return {
        "time": slot,
        "open": round(open_price, 2),
        "high": round(high_price, 2),
        "low": round(low_price, 2),
        "close": round(close_price, 2),
        "volume": rng.randint(10000, 100000),
        "oi": rng.randint(100000, 500000)
    }


def make_candles(count=100, timeframe="5m"):

    global _CANDLE_CACHE, _CACHE_LAST_SLOT

    minutes = TIMEFRAME_MINUTES.get(timeframe)

    if minutes is None:
        timeframe = "5m"
        minutes = 5

    now_slot = int(time.time() // 60)

    required = count * minutes + minutes + 5

    # Initialize historical demo candles
    if not _CANDLE_CACHE or len(_CANDLE_CACHE) < required:
    _CANDLE_CACHE = []
    _CACHE_LAST_SLOT = None
    
        start_slot = now_slot - required + 1
        price = 25000.0

        for slot in range(start_slot, now_slot + 1):
            candle = generate_one_candle(slot, price)
            _CANDLE_CACHE.append(candle)
            price = candle["close"]

        _CACHE_LAST_SLOT = now_slot

    # Add only newly completed minutes
    while _CACHE_LAST_SLOT < now_slot:
        last_price = _CANDLE_CACHE[-1]["close"]
        next_slot = _CACHE_LAST_SLOT + 1

        candle = generate_one_candle(next_slot, last_price)
        _CANDLE_CACHE.append(candle)

        _CACHE_LAST_SLOT = next_slot

    # Aggregate minute candles into selected timeframe
    groups = {}

    for candle in _CANDLE_CACHE:
        bucket = candle["time"] // minutes

        if bucket not in groups:
            groups[bucket] = {
                "time": bucket,
                "open": candle["open"],
                "high": candle["high"],
                "low": candle["low"],
                "close": candle["close"],
                "volume": candle["volume"],
                "oi": candle["oi"]
            }
        else:
            group = groups[bucket]

            group["high"] = max(group["high"], candle["high"])
            group["low"] = min(group["low"], candle["low"])
            group["close"] = candle["close"]
            group["volume"] += candle["volume"]
            group["oi"] = candle["oi"]

    result = list(groups.values())

    return result[-count:]


# ==========================================
# EMA
# ==========================================

def calculate_ema(values, period):

    if not values or len(values) < period:
        return []

    multiplier = 2 / (period + 1)

    result = []
    ema_value = sum(values[:period]) / period

    result.extend([None] * (period - 1))
    result.append(ema_value)

    for value in values[period:]:
        ema_value = (
            value * multiplier +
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

    changes = [
        values[i] - values[i - 1]
        for i in range(1, len(values))
    ]

    gains = [max(x, 0) for x in changes]
    losses = [max(-x, 0) for x in changes]

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(changes)):
        avg_gain = (
            avg_gain * (period - 1) + gains[i]
        ) / period

        avg_loss = (
            avg_loss * (period - 1) + losses[i]
        ) / period

    if avg_gain == 0 and avg_loss == 0:
        return 50.0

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

    for c in candles:

        typical = (
            c["high"] + c["low"] + c["close"]
        ) / 3

        volume = c["volume"]

        total_pv += typical * volume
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

    if not ema12 or not ema26:
        return None

    macd_line = [
        a - b
        for a, b in zip(ema12, ema26)
    ]

    signal_line = calculate_ema(macd_line, 9)

    if not signal_line:
        return None

    histogram = [
        a - b
        for a, b in zip(macd_line, signal_line)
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
        (x - average) ** 2
        for x in recent
    ) / period

    sd = math.sqrt(variance)

    return {
        "middle": average,
        "upper": average + 2 * sd,
        "lower": average - 2 * sd
    }


# ==========================================
# ATR SERIES
# ==========================================

def calculate_atr_series(candles, period=14):

    if len(candles) <= period:
        return []

    trs = []

    for i in range(len(candles)):

        current = candles[i]

        if i == 0:
            tr = current["high"] - current["low"]
        else:
            previous = candles[i - 1]

            tr = max(
                current["high"] - current["low"],
                abs(current["high"] - previous["close"]),
                abs(current["low"] - previous["close"])
            )

        trs.append(tr)

    result = [None] * len(candles)

    atr = sum(trs[1:period + 1]) / period
    result[period] = atr

    for i in range(period + 1, len(trs)):
        atr = (
            atr * (period - 1) + trs[i]
        ) / period

        result[i] = atr

    return result


def calculate_atr(candles, period=14):

    values = calculate_atr_series(candles, period)

    return values[-1] if values else None


# ==========================================
# SUPERTREND
# ==========================================

def calculate_supertrend(candles, period=10, multiplier=3):

    atr_values = calculate_atr_series(candles, period)

    if not atr_values:
        return None

    final_upper = None
    final_lower = None
    direction = 1
    supertrend = None

    for i, candle in enumerate(candles):

        atr = atr_values[i]

        if atr is None:
            continue

        midpoint = (
            candle["high"] + candle["low"]
        ) / 2

        basic_upper = midpoint + multiplier * atr
        basic_lower = midpoint - multiplier * atr

        previous_close = (
            candles[i - 1]["close"] if i > 0
            else candle["close"]
        )

        if final_upper is None:
            final_upper = basic_upper
            final_lower = basic_lower
        else:
            old_upper = final_upper
            old_lower = final_lower

            final_upper = (
                basic_upper
                if basic_upper < old_upper or previous_close > old_upper
                else old_upper
            )

            final_lower = (
                basic_lower
                if basic_lower > old_lower or previous_close < old_lower
                else old_lower
            )

        if candle["close"] > final_upper:
            direction = 1
        elif candle["close"] < final_lower:
            direction = -1

        supertrend = (
            final_lower if direction == 1
            else final_upper
        )

    return {
        "value": supertrend,
        "trend": "Bullish" if direction == 1 else "Bearish"
    }


# ==========================================
# SUPPORT & RESISTANCE
# ==========================================

def calculate_levels(candles):

    if not candles:
        return {"S1": None, "S2": None, "R1": None, "R2": None}

    recent = candles[-20:]
    previous = candles[-40:-20]

    s1 = min(c["low"] for c in recent)
    r1 = max(c["high"] for c in recent)

    if previous:
        s2 = min(c["low"] for c in previous)
        r2 = max(c["high"] for c in previous)
    else:
        s2 = s1
        r2 = r1

    return {
        "S1": round(s1, 2),
        "S2": round(s2, 2),
        "R1": round(r1, 2),
        "R2": round(r2, 2)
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
    price = closes[-1]

    ema9 = calculate_ema(closes, 9)[-1]
    ema15 = calculate_ema(closes, 15)[-1]
    ema21 = calculate_ema(closes, 21)[-1]
    ema51 = calculate_ema(closes, 51)[-1]

    rsi = calculate_rsi(closes)
    vwap = calculate_vwap(candles)
    macd = calculate_macd(closes)
    bb = calculate_bollinger(closes)
    atr = calculate_atr(candles)
    st = calculate_supertrend(candles)
    levels = calculate_levels(candles)

    if ema9 > ema15 > ema21 > ema51:
        trend = "Bullish"
    elif ema9 < ema15 < ema21 < ema51:
        trend = "Bearish"
    else:
        trend = "Sideways / Mixed"

    macd_signal = (
        "Positive" if macd and macd["histogram"] > 0
        else "Negative" if macd and macd["histogram"] < 0
        else "Neutral"
    )

    rsi_signal = (
        "Unavailable" if rsi is None
        else "Positive" if rsi >= 60
        else "Negative" if rsi <= 40
        else "Neutral"
    )

    vwap_signal = (
        "Above VWAP" if vwap is not None and price > vwap
        else "Below VWAP" if vwap is not None
        else "Unavailable"
    )

    volatility = (
        "High" if atr is not None and atr >= 30
        else "Medium" if atr is not None and atr >= 15
        else "Low" if atr is not None
        else "Unavailable"
    )

    def rounded(value):
        return round(value, 2) if value is not None else None

    return {
        "status": "demo",
        "mode": DATA_MODE,
        "price": rounded(price),
        "trend": trend,

        "indicators": {
            "EMA9": rounded(ema9),
            "EMA15": rounded(ema15),
            "EMA21": rounded(ema21),
            "EMA51": rounded(ema51),

            "RSI": rounded(rsi),
            "VWAP": rounded(vwap),
            "VWAP_Signal": vwap_signal,

            "MACD": rounded(macd["macd"]) if macd else None,
            "MACD_Signal": rounded(macd["signal"]) if macd else None,
            "MACD_Histogram": rounded(macd["histogram"]) if macd else None,
            "MACD_Trend": macd_signal,

            "Bollinger_Upper": rounded(bb["upper"]) if bb else None,
            "Bollinger_Middle": rounded(bb["middle"]) if bb else None,
            "Bollinger_Lower": rounded(bb["lower"]) if bb else None,

            "ATR": rounded(atr),
            "Volatility": volatility,

            "Supertrend": rounded(st["value"]) if st else None,
            "Supertrend_Trend": st["trend"] if st else "Unavailable"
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
# MARKET DATA
# ==========================================

def get_market_data():

    candles = make_candles(100, "5m")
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
# OI BUILDUP ANALYSIS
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
        "note": "Simulated OI. Not official exchange data."
    }


# ==========================================
# VOLUME ANALYSIS
# ==========================================

def analyze_volume(candles):

    if len(candles) < 5:
        return {"status": "unavailable"}

    recent = candles[-5:]

    current_volume = recent[-1]["volume"]

    average_volume = sum(
        c["volume"] for c in recent[:-1]
    ) / 4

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
        "note": "Simulated volume"
    }


# ==========================================
# 100 POINT ALERT
# ==========================================

def analyze_price_alert(price):

    global _LAST_ALERT_BUCKET

    bucket = int(float(price) // 100) * 100

    if _LAST_ALERT_BUCKET is None:
        message = "Alert system initialized"
        crossed = False

    elif bucket > _LAST_ALERT_BUCKET:
        message = "UPWARD 100-POINT ZONE CROSSED"
        crossed = True

    elif bucket < _LAST_ALERT_BUCKET:
        message = "DOWNWARD 100-POINT ZONE CROSSED"
        crossed = True

    else:
        message = "No new 100-point crossing"
        crossed = False

    _LAST_ALERT_BUCKET = bucket

    return {
        "status": "demo",
        "current_zone": bucket,
        "message": message,
        "crossed": crossed,
        "note": "Demo price alert"
    }


# ==========================================
# RULE BASED AI ANALYSIS
# ==========================================

def analyze_ai_prediction(analysis):

    indicators = analysis.get("indicators", {})
    signals = analysis.get("signals", {})

    score = 0
    reasons = []

    if analysis.get("trend") == "Bullish":
        score += 2
        reasons.append("EMA trend bullish")

    elif analysis.get("trend") == "Bearish":
        score -= 2
        reasons.append("EMA trend bearish")

    histogram = indicators.get("MACD_Histogram")

    if histogram is not None and histogram > 0:
        score += 1
        reasons.append("MACD positive")

    elif histogram is not None and histogram < 0:
        score -= 1
        reasons.append("MACD negative")

    rsi = indicators.get("RSI")

    if rsi is not None:
        if rsi >= 55:
            score += 1
            reasons.append("RSI positive")
        elif rsi <= 45:
            score -= 1
            reasons.append("RSI negative")

    if signals.get("VWAP") == "Above VWAP":
        score += 1
        reasons.append("Price above VWAP")

    elif signals.get("VWAP") == "Below VWAP":
        score -= 1
        reasons.append("Price below VWAP")

    if score >= 3:
        view = "BULLISH"

    elif score <= -3:
        view = "BEARISH"

    else:
        view = "NEUTRAL / SIDEWAYS"

    confidence = round(abs(score) / 5 * 100)

    return {
        "status": "demo",
        "method": "RULE BASED ANALYSIS",
        "score": score,
        "maximum_score": 5,
        "confidence_percent": confidence,
        "prediction": view,
        "reasons": reasons,
        "message": "Educational simulated analysis only. Not a trading signal."
    }


# ==========================================
# V4 COMBINED ANALYSIS
# ==========================================

def get_v4_analysis(candles, analysis):

    return {
        "mode": "DEMO",

        "oi_analysis": analyze_oi_buildup(candles),

        "volume_analysis": analyze_volume(candles),

        "price_alert": analyze_price_alert(
            analysis["price"]
        ),

        "ai_prediction": analyze_ai_prediction(analysis)
    }
