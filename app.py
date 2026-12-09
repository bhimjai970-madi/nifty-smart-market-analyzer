
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "NIFTY SMART MARKET ANALYZER BACKEND READY"

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/api/nifty50/advance-decline")
def advance_decline():
    return jsonify({
        "status": "feed_not_configured",
        "message": "Live market data feed required"
    }), 503
