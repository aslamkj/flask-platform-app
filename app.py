import os

from flask import Flask, jsonify

app = Flask(__name__)

APP_ENV = os.getenv("APP_ENV", "dev")
LOG_LEVEL = os.getenv("LOG_LEVEL", "info")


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


@app.route("/healthz")
def healthz():
    return jsonify({"status": "alive"}), 200


@app.route("/readyz")
def readyz():
    return jsonify({"status": "ready"}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
