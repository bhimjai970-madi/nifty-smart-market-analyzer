
from flask import Flask, jsonify, render_template
from data_feed import (
    get_market_data,
    get_advance_decline,
    make_candles,
    analyze_timeframe
)

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "backend": "connected",
        "mode": "DEMO"
    })


@app.route("/api/market-data")
def market_data():
    return jsonify(get_market_data()), 200


@app.route("/api/nifty50/advance-decline")
def advance_decline():
    return jsonify(get_advance_decline()), 200


@app.route("/api/prediction")
def prediction():
    return jsonify(get_market_data()["analysis"]), 200


@app.route("/api/timeframe/<timeframe>")
def timeframe_data(timeframe):

    allowed = {
        "1m": 1,
        "5m": 5,
        "15m": 15,
        "30m": 30,
        "1h": 60,
        "1d": 1440
    }

    if timeframe not in allowed:
        return jsonify({
            "error": "Invalid timeframe"
        }), 400

    # Demo candles only; actual timeframe aggregation
    # will be connected after official market data setup.
    candles = make_candles()

    result = analyze_timeframe(candles)

    result["timeframe"] = timeframe
    result["status"] = "demo"

    return jsonify(result), 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=10000
    )
