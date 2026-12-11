
from flask import Flask, jsonify, render_template

from data_feed import (
    get_market_data,
    get_advance_decline,
    make_candles,
    analyze_timeframe,
    get_v4_analysis
)

app = Flask(__name__)


# ==========================================
# NIFTY SMART MARKET ANALYZER V4
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "backend": "connected",
        "mode": "DEMO",
        "version": "V4"
    })


# ==========================================
# MARKET DATA
# ==========================================

@app.route("/api/market-data")
def market_data():
    return jsonify(get_market_data())


# ==========================================
# ADVANCE / DECLINE
# ==========================================

@app.route("/api/nifty50/advance-decline")
def advance_decline():
    return jsonify(get_advance_decline())


# ==========================================
# BASIC PREDICTION
# ==========================================

@app.route("/api/prediction")
def prediction():
    return jsonify(get_market_data()["analysis"])


# ==========================================
# TIMEFRAME DATA + V4 ANALYSIS
# ==========================================

@app.route("/api/timeframe/<timeframe>")
def timeframe_data(timeframe):

    allowed = [
        "1m", "5m", "15m",
        "30m", "1h", "1d"
    ]

    
@app.route("/api/timeframe/<timeframe>")
def timeframe_data(timeframe):

    allowed = [
        "1m", "5m", "15m",
        "30m", "1h", "1d"
    ]

    if timeframe not in allowed:
        return jsonify({
            "status": "error",
            "message": "Invalid timeframe"
        }), 400

    candles = make_candles(100, timeframe)
    result = analyze_timeframe(candles)

    if result.get("status") == "error":
        return jsonify(result), 400

    result["timeframe"] = timeframe
    result["status"] = "demo"

    # V4 FEATURES
    result["v4"] = get_v4_analysis(
        candles,
        result
    )

    return jsonify(result)


    if result.get("status") == "error":
        return jsonify(result), 400

    result["timeframe"] = timeframe
    result["status"] = "demo"

    # V4 FEATURES
    result["v4"] = get_v4_analysis(
        candles,
        result
    )

    return jsonify(result)


# ==========================================
# ERROR HANDLER
# ==========================================

@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "status": "error",
        "message": "Internal server error"
    }), 500


# ==========================================
# START SERVER
# ==========================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=10000
    )
