import os

import redis
from flask import Flask, jsonify
from prometheus_client import Gauge
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

APP_ENV = os.getenv("APP_ENV", "dev")
LOG_LEVEL = os.getenv("LOG_LEVEL", "info")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

redis_ready = Gauge(
    "flask_platform_redis_ready",
    "Whether Redis is reachable (1 = ready, 0 = not ready)",
)

redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1,
)


@app.route("/")
def index():
    return (
        jsonify(
            {
                "service": "flask-platform",
                "env": APP_ENV,
                "log_level": LOG_LEVEL,
                "status": "ok",
            }
        ),
        200,
    )


@app.route("/visits", methods=["GET", "POST"])
def visits():
    try:
        count = redis_client.incr("page_visits")
        redis_ready.set(1)
        return jsonify({"visits": count, "env": APP_ENV}), 200
    except redis.RedisError as exc:
        redis_ready.set(0)
        return jsonify({"error": "redis_unavailable", "detail": str(exc)}), 503


@app.route("/healthz")
def healthz():
    return jsonify({"status": "alive"}), 200


@app.route("/readyz")
def readyz():
    try:
        redis_client.ping()
        redis_ready.set(1)
        return jsonify({"status": "ready", "redis": "connected"}), 200
    except redis.RedisError as exc:
        redis_ready.set(0)
        return (
            jsonify(
                {
                    "status": "not_ready",
                    "redis": "disconnected",
                    "detail": str(exc),
                }
            ),
            503,
        )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)