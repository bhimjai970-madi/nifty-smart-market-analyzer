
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
        "mode": "DEMO",
        "version": "V2"
    })


@app.route("/api/market-data")
def market_data():
    return jsonify(get_market_data())


@app.route("/api/nifty50/advance-decline")
def advance_decline():
    return jsonify(get_advance_decline())


@app.route("/api/prediction")
def prediction():
    return jsonify(get_market_data()["analysis"])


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
            "status": "error",
            "message": "Invalid timeframe"
        }), 400

    candles = make_candles()

    result = analyze_timeframe(candles)

    result["timeframe"] = timeframe
    result["status"] = "demo"

    return jsonify(result)


@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "status": "error",
        "message": "Internal server error"
    }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=10000
    )
