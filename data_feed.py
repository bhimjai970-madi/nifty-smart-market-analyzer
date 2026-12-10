
import random
from datetime import datetime

def get_market_data():

    price = round(random.uniform(25000, 26000), 2)

    return {
        "status": "demo",
        "message": "Demo data active",
        "source": "SIMULATED DATA",
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "nifty": price,
        "change": round(random.uniform(-100, 100), 2),
        "rsi": round(random.uniform(30, 70), 2),
        "macd": round(random.uniform(-20, 20), 2),
        "ema9": round(price + random.uniform(-30, 30), 2),
        "ema15": round(price + random.uniform(-40, 40), 2),
        "vwap": round(price + random.uniform(-20, 20), 2),
        "support": round(price - 100, 2),
        "resistance": round(price + 100, 2)
    }
