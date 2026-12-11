
from datetime import datetime, timezone
import math
import random

def make_candles(count=250):
    """Simulated candles: NOT live NIFTY data."""
    rng = random.Random(
        int(datetime.now(timezone.utc).timestamp() // 60)
    )
    candles = []
    price = 25000.0

    for i in range(count):
        drift = 0.7 * math.sin(i / 12)
        noise = rng.uniform(-9, 9)
        open_price = price
        close_price = max(1, open_price + drift + noise)

        high = max(open_price, close_price) + rng.uniform(1, 5)
        low = min(open_price, close_price) - rng.uniform(1, 5)

        candles.append({
            "open": round(open_price, 2),
            "high": round(high, 2),
            "low": round(low, 2),
            "close": round(close_price, 2),
            "volume": rng.randint(100, 5000)
        })
        price = close_price

    return candles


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


def calculate_angle(values):
    """Approximate chart slope angle, not a universal angle."""
    valid = [v for v in values if v is not None]

    if len(valid) < 2:
        return 0

    slope_percent = (
        (valid[-1] - valid[-2]) / valid[-2] * 100
    )

    return round(math.degrees(math.atan(slope_percent * 100)), 2)


def calculate_vwap(candles):
    total_value = 0
    total_volume = 0

    for candle in candles:
        typical = (
            candle["high"]
            + candle["low"]
            + candle["close"]
        ) / 3

        volume = candle["volume"]
        total_value += typical * volume
        total_volume += volume

    return round(
        total_value / total_volume, 2
    ) if total_volume else None


def calculate_rsi(values, period=14):
    if len(values) <= period:
        return None

    changes = [
        values[i] - values[i - 1]
        for i in range(1, len(values))
    ]

    gains = [max(x, 0) for x in changes[-period:]]
    losses = [max(-x, 0) for x in changes[-period:]]

    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period

    if avg_loss == 0:
        return 100.0

    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 2)


def analyze_timeframe(candles):
    closes = [c["close"] for c in candles]

    e9 = ema(closes, 9)
    e15 = ema(closes, 15)
    e21 = ema(closes, 21)
    e51 = ema(closes, 51)

    crossover = "NONE"

    if len(e9) >= 2 and len(e15) >= 2:
        if e9[-2] <= e15[-2] and e9[-1] > e15[-1]:
            crossover = "BUY *"
        elif e9[-2] >= e15[-2] and e9[-1] < e15[-1]:
            crossover = "SELL *"

    vwap = calculate_vwap(candles)
    price = closes[-1]

    recent = closes[-20:]
    sideways = (
        max(recent) - min(recent)
    ) / price < 0.003

    if sideways:
        trend = "SIDEWAYS"
    elif e9[-1] > e15[-1] > e21[-1] > e51[-1]:
        trend = "BULLISH"
    elif e9[-1] < e15[-1] < e21[-1] < e51[-1]:
        trend = "BEARISH"
    else:
        trend = "MIXED"

    if len(closes) >= 2:
        momentum = closes[-1] - closes[-2]
    else:
        momentum = 0

    if momentum > 2:
        direction = "UP"
    elif momentum < -2:
        direction = "DOWN"
    else:
        direction = "NEUTRAL"

    return {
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
        "vwap": vwap,
        "vwap_position": (
            "ABOVE VWAP" if price > vwap else "BELOW VWAP"
        ),
        "rsi": calculate_rsi(closes),
        "trend": trend,
        "sideways_box": {
            "enabled": sideways,
            "top": round(max(recent), 2),
            "bottom": round(min(recent), 2)
        },
        "momentum_direction": direction,
        "candles": candles[-60:]
    }


def get_market_data():
    candles = make_candles()
    analysis = analyze_timeframe(candles)

    return {
        "status": "demo",
        "message": "SIMULATED DATA - NOT LIVE MARKET DATA",
        "source": "DEMO ENGINE",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "nifty": analysis["price"],
        "change": None,
        "rsi": analysis["rsi"],
        "macd": None,
        "ema9": analysis["ema9"],
        "ema15": analysis["ema15"],
        "ema21": analysis["ema21"],
        "ema51": analysis["ema51"],
        "vwap": analysis["vwap"],
        "support": analysis["sideways_box"]["bottom"],
        "resistance": analysis["sideways_box"]["top"],
        "analysis": analysis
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
