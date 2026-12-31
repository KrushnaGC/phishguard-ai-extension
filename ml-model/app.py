"""Flask API. POST /predict {"url": "..."} -> risk score + reasons."""
import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS

from features import FEATURE_NAMES, feature_dict

app = Flask(__name__)
CORS(app)
model = joblib.load("model.pkl")


def reasons_for(f: dict) -> list:
    r = []
    if f["is_ip"]:
        r.append("Uses an IP address instead of a domain name")
    if not f["has_https"]:
        r.append("Does not use HTTPS")
    if f["has_punycode"]:
        r.append("Contains punycode (possible look-alike characters)")
    if f["has_at"]:
        r.append("Contains an @ symbol")
    if f["is_shortener"]:
        r.append("Uses a URL shortener that hides the destination")
    if f["subdomain_count"] >= 3:
        r.append("Has many subdomains")
    if f["suspicious_word_count"] >= 1:
        r.append("Contains words like login, verify or secure")
    if f["url_length"] > 100:
        r.append("Unusually long URL")
    return r


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True) or {}
    url = str(data.get("url", "")).strip()
    if not url or len(url) > 2048:
        return jsonify(error="Provide a URL up to 2048 characters"), 400
    try:
        f = feature_dict(url)
    except ValueError:
        return jsonify(error="Malformed URL"), 400

    x = pd.DataFrame([[f[n] for n in FEATURE_NAMES]], columns=FEATURE_NAMES)
    p = float(model.predict_proba(x)[0][1])  # probability of phishing
    level = "low" if p < 0.3 else "medium" if p < 0.7 else "high"
    return jsonify(
        url=url,
        score=round(p * 100),
        level=level,
        is_phishing=p >= 0.5,
        reasons=reasons_for(f),
    )


@app.route("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
