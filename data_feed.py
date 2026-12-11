"""NIFTY Smart Market Analyzer V4 - educational DEMO data only.

This module generates simulated candles. It does not connect to NSE, Zerodha,
or any live market/options feed.
"""

from datetime import datetime, timezone
import math
import random
import time

TIMEFRAME_MINUTES = {
    "1m": 1,
    "5m": 5,
    "15m": 15,
    "30m": 30,
    "1h": 60,
    "1d": 1440,
}

_CANDLE_CACHE = []
_CACHE_LAST_SLOT = None


def generate_one_candle(slot, previous_close):
    """Create one reproducible simulated one-minute candle."""
    rng = random.Random(int(slot))
    open_price = float(previous_close)
    change = rng.uniform(-16.0, 16.0)
    close_price = max(1000.0, open_price + change)
    high_price = max(open_price, close_price) + rng.uniform(0.2, 7.0)
    low_price = min(open_price, close_price) - rng.uniform(0.2, 7.0)
    timestamp = int(slot) * 60
    return {
        "slot": int(slot),
        "time": datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat(),
        "timestamp": timestamp,
        "open": round(open_price, 2),
        "high": round(high_price, 2),
        "low": round(low_price, 2),
        "close": round(close_price, 2),
        "volume": rng.randint(800, 12000),
    }


def _aggregate_candles(minute_candles, minutes):
    """Aggregate cached 1-minute candles into the requested timeframe."""
    grouped = {}
    for candle in minute_candles:
        bucket = candle["slot"] // minutes
        if bucket not in grouped:
            grouped[bucket] = {
                "slot": bucket * minutes,
                "time": candle["time"],
                "timestamp": candle["timestamp"],
                "open": candle["open"],
                "high": candle["high"],
                "low": candle["low"],
                "close": candle["close"],
                "volume": candle["volume"],
            }
        else:
            item = grouped[bucket]
            item["high"] = max(item["high"], candle["high"])
            item["low"] = min(item["low"], candle["low"])
            item["close"] = candle["close"]
            item["volume"] += candle["volume"]
    return [grouped[key] for key in sorted(grouped)]


def make_candles(count=100, timeframe="5m"):
    """Return simulated OHLCV candles for one of the supported timeframes."""
    global _CANDLE_CACHE, _CACHE_LAST_SLOT

    try:
        count = max(20, min(int(count), 500))
    except (TypeError, ValueError):
        count = 100

    minutes = TIMEFRAME_MINUTES.get(timeframe)
    if minutes is None:
        timeframe = "5m"
        minutes = 5

    now_slot = int(time.time() // 60)
    required = count * minutes + minutes + 5

    # Initialize enough historical simulated 1-minute candles.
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

    # Append newly completed minutes only.
    while _CACHE_LAST_SLOT is not None and _CACHE_LAST_SLOT < now_slot:
        last_price = _CANDLE_CACHE[-1]["close"]
        next_slot = _CACHE_LAST_SLOT + 1
        candle = generate_one_candle(next_slot, last_price)
        _CANDLE_CACHE.append(candle)
        _CACHE_LAST_SLOT = next_slot

    # Keep memory bounded while retaining enough history for the largest timeframe.
    if len(_CANDLE_CACHE) > 150000:
        _CANDLE_CACHE = _CANDLE_CACHE[-150000:]

    aggregated = _aggregate_candles(_CANDLE_CACHE, minutes)
    return aggregated[-count:]


def _ema_series(values, period):
    if not values:
        return []
    alpha = 2.0 / (period + 1.0)
    result = [float(values[0])]
    for value in values[1:]:
        result.append((float(value) * alpha) + (result[-1] * (1.0 - alpha)))
    return result


def _rsi(values, period=14):
    if len(values) < 2:
        return 50.0
    changes = [values[i] - values[i - 1] for i in range(1, len(values))]
    recent = changes[-period:]
    gains = [max(change, 0.0) for change in recent]
    losses = [max(-change, 0.0) for change in recent]
    average_gain = sum(gains) / max(len(gains), 1)
    average_loss = sum(losses) / max(len(losses), 1)
    if average_loss == 0:
        return 100.0 if average_gain > 0 else 50.0
    rs = average_gain / average_loss
    return 100.0 - (100.0 / (1.0 + rs))


def _atr(candles, period=14):
    if len(candles) < 2:
        return 0.0
    ranges = []
    for index in range(1, len(candles)):
        current = candles[index]
        previous_close = candles[index - 1]["close"]
        ranges.append(max(
            current["high"] - current["low"],
            abs(current["high"] - previous_close),
            abs(current["low"] - previous_close),
        ))
    recent = ranges[-period:]
    return sum(recent) / max(len(recent), 1)


def analyze_timeframe(candles):
    """Calculate technical indicators from simulated OHLCV candles."""
    if not isinstance(candles, list) or len(candles) < 20:
        return {"status": "error", "message": "Not enough candle data"}

    closes = [float(item["close"]) for item in candles]
    highs = [float(item["high"]) for item in candles]
    lows = [float(item["low"]) for item in candles]
    volumes = [float(item.get("volume", 0)) for item in candles]
    last_price = closes[-1]

    ema9 = _ema_series(closes, 9)[-1]
    ema15 = _ema_series(closes, 15)[-1]
    ema21 = _ema_series(closes, 21)[-1]
    ema51 = _ema_series(closes, 51)[-1]

    typical_prices = [
        (item["high"] + item["low"] + item["close"]) / 3.0
        for item in candles
    ]
    total_volume = sum(volumes)
    vwap = (
        sum(price * volume for price, volume in zip(typical_prices, volumes)) / total_volume
        if total_volume > 0 else last_price
    )

    rsi_value = _rsi(closes)
    ema12_series = _ema_series(closes, 12)
    ema26_series = _ema_series(closes, 26)
    macd_series = [a - b for a, b in zip(ema12_series, ema26_series)]
    signal_series = _ema_series(macd_series, 9)
    macd_value = macd_series[-1]
    macd_signal = signal_series[-1]
    macd_histogram = macd_value - macd_signal

    recent = closes[-20:]
    middle_band = sum(recent) / len(recent)
    variance = sum((value - middle_band) ** 2 for value in recent) / len(recent)
    standard_deviation = math.sqrt(variance)
    upper_band = middle_band + (2.0 * standard_deviation)
    lower_band = middle_band - (2.0 * standard_deviation)

    atr_value = _atr(candles)
    recent_high = max(highs[-20:])
    recent_low = min(lows[-20:])
    pivot = (recent_high + recent_low + last_price) / 3.0
    support1 = 2.0 * pivot - recent_high
    resistance1 = 2.0 * pivot - recent_low
    support2 = pivot - (recent_high - recent_low)
    resistance2 = pivot + (recent_high - recent_low)

    if last_price > ema9 > ema21:
        trend = "BULLISH"
    elif last_price < ema9 < ema21:
        trend = "BEARISH"
    else:
        trend = "SIDEWAYS"

    if rsi_value >= 60:
        rsi_signal = "BULLISH"
    elif rsi_value <= 40:
        rsi_signal = "BEARISH"
    else:
        rsi_signal = "NEUTRAL"

    if last_price > vwap:
        vwap_position = "ABOVE VWAP"
    elif last_price < vwap:
        vwap_position = "BELOW VWAP"
    else:
        vwap_position = "AT VWAP"

    if atr_value < 12:
        volatility = "LOW"
    elif atr_value < 28:
        volatility = "MEDIUM"
    else:
        volatility = "HIGH"

    supertrend_direction = "UP" if last_price >= (middle_band - atr_value) else "DOWN"
    supertrend_value = (middle_band - atr_value) if supertrend_direction == "UP" else (middle_band + atr_value)
    average_volume = total_volume / len(volumes)

    return {
        "status": "ok",
        "data_mode": "DEMO",
        "data_source": "SIMULATED DATA",
        "price": round(last_price, 2),
        "trend": trend,
        "market_trend": trend,
        "volatility": volatility,
        "candles": candles,
        "chart": candles,
        "ema": {
            "ema9": round(ema9, 2), "ema15": round(ema15, 2),
            "ema21": round(ema21, 2), "ema51": round(ema51, 2),
        },
        "ema9": round(ema9, 2), "ema15": round(ema15, 2),
        "ema21": round(ema21, 2), "ema51": round(ema51, 2),
        "ema_crossover": "BULLISH" if ema9 > ema21 else "BEARISH" if ema9 < ema21 else "NEUTRAL",
        "vwap": round(vwap, 2),
        "vwap_position": vwap_position,
        "rsi": round(rsi_value, 2),
        "rsi_signal": rsi_signal,
        "macd": round(macd_value, 3),
        "macd_signal": round(macd_signal, 3),
        "macd_histogram": round(macd_histogram, 3),
        "macd_trend": "BULLISH" if macd_histogram > 0 else "BEARISH" if macd_histogram < 0 else "NEUTRAL",
        "bollinger": {
            "upper": round(upper_band, 2),
            "middle": round(middle_band, 2),
            "lower": round(lower_band, 2),
        },
        "bollinger_upper": round(upper_band, 2),
        "bollinger_middle": round(middle_band, 2),
        "bollinger_lower": round(lower_band, 2),
        "atr": round(atr_value, 2),
        "supertrend": {
            "value": round(supertrend_value, 2),
            "direction": supertrend_direction,
        },
        "supertrend_value": round(supertrend_value, 2),
        "supertrend_direction": supertrend_direction,
        "support_resistance": {
            "s1": round(support1, 2), "s2": round(support2, 2),
            "r1": round(resistance1, 2), "r2": round(resistance2, 2),
        },
        "support": {"s1": round(support1, 2), "s2": round(support2, 2)},
        "resistance": {"r1": round(resistance1, 2), "r2": round(resistance2, 2)},
        "volume": {
            "current": int(volumes[-1]),
            "average": round(average_volume, 2),
            "signal": "ABOVE AVERAGE" if volumes[-1] > average_volume else "BELOW AVERAGE",
        },
        "analysis": {
            "trend": trend,
            "prediction": "UPWARD BIAS" if trend == "BULLISH" else "DOWNWARD BIAS" if trend == "BEARISH" else "WAIT / SIDEWAYS",
            "score": 60 if trend != "SIDEWAYS" else 50,
            "note": "Educational simulated-data view only; not a trading signal.",
        },
    }


def get_v4_analysis(candles, result):
    """Return explicitly simulated V4 add-on fields."""
    current_volume = candles[-1].get("volume", 0) if candles else 0
    average_volume = (
        sum(item.get("volume", 0) for item in candles) / len(candles)
        if candles else 0
    )
    price = result.get("price", 0)
    trend = result.get("trend", "SIDEWAYS")
    oi_signal = "DEMO ONLY - NOT OFFICIAL OI"
    return {
        "oi_analysis": {
            "status": "DEMO",
            "signal": oi_signal,
            "price_change": "SIMULATED",
            "oi_change": "SIMULATED",
        },
        "volume_analysis": {
            "status": "DEMO",
            "current_volume": int(current_volume),
            "average_volume": round(average_volume, 2),
            "signal": "ABOVE AVERAGE" if current_volume > average_volume else "BELOW AVERAGE",
        },
        "alerts": {
            "status": "DEMO",
            "current_zone": int(price // 100) * 100 if price else None,
            "message": "Simulated 100-point zone; not a live alert.",
        },
        "ai_prediction": {
            "status": "DEMO",
            "prediction": trend,
            "score": result.get("analysis", {}).get("score", 50),
            "message": "Rule-based educational summary from simulated candles only.",
        },
        "final_view": {
            "status": "DEMO",
            "view": trend,
            "message": "No official market, options-chain, or OI feed is connected.",
        },
    }


def get_market_data():
    """Return a demo market summary for the Flask market-data endpoint."""
    candles = make_candles(100, "5m")
    analysis = analyze_timeframe(candles)
    if analysis.get("status") == "error":
        return {"status": "error", "mode": "DEMO", "analysis": analysis}
    return {
        "status": "ok",
        "mode": "DEMO",
        "data_mode": "DEMO",
        "data_source": "SIMULATED DATA",
        "market_data": analysis,
        "analysis": analysis.get("analysis", {}),
        "price": analysis.get("price"),
        "trend": analysis.get("trend"),
        "message": "Educational simulated data only. Official live NIFTY feed is not connected.",
    }


def get_advance_decline():
    """Return clearly simulated advance/decline counts, not NSE constituents."""
    minute_seed = int(time.time() // 60)
    rng = random.Random(minute_seed)
    advances = rng.randint(18, 32)
    declines = rng.randint(12, 27)
    unchanged = max(0, 50 - advances - declines)
    total = max(advances + declines + unchanged, 1)
    return {
        "status": "DEMO",
        "source": "SIMULATED DATA - NOT OFFICIAL NSE DATA",
        "advance": advances,
        "decline": declines,
        "unchanged": unchanged,
        "bullish_percent": round(advances / total * 100, 1),
        "bearish_percent": round(declines / total * 100, 1),
    }
