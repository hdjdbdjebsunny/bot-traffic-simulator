import os
import time
from urllib.parse import urlparse

import requests
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": os.getenv("ALLOWED_ORIGIN", "*")}})

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["60 per hour"],
    storage_uri="memory://",
)

TARGET_URL = os.getenv("TARGET_URL", "").strip()
API_KEY = os.getenv("API_KEY", "").strip()
TIMEOUT_SECONDS = 8

def authorized():
    return bool(API_KEY) and request.headers.get("X-API-Key", "") == API_KEY

@app.get("/")
def home():
    return jsonify({
        "service": "Bot Traffic Simulator - Safe Test API",
        "status": "online",
        "endpoints": ["/health", "/check-target"]
    })

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.post("/check-target")
@limiter.limit("5 per minute")
def check_target():
    # Only tests the single URL configured by the site owner in Render.
    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    if not TARGET_URL:
        return jsonify({"error": "Set TARGET_URL in Render environment variables"}), 400

    parsed = urlparse(TARGET_URL)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return jsonify({"error": "TARGET_URL must be a valid HTTP(S) URL"}), 400

    started = time.perf_counter()
    try:
        response = requests.get(
            TARGET_URL,
            timeout=TIMEOUT_SECONDS,
            headers={"User-Agent": "Authorized-Health-Check/1.0"},
            allow_redirects=False,
        )
        elapsed_ms = round((time.perf_counter() - started) * 1000)
        return jsonify({
            "target_host": parsed.hostname,
            "http_status": response.status_code,
            "response_time_ms": elapsed_ms,
            "reachable": True
        })
    except requests.RequestException as exc:
        elapsed_ms = round((time.perf_counter() - started) * 1000)
        return jsonify({
            "target_host": parsed.hostname,
            "reachable": False,
            "response_time_ms": elapsed_ms,
            "error": type(exc).__name__
        }), 502

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)
