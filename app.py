Python

from flask import Flask, jsonify, render_template
from data_feed import get_market_data

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/api/nifty50/advance-decline")
def advance_decline():
    data = get_market_data()

    if data["status"] != "ok":
        return jsonify(data), 503

    return jsonify(data), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
