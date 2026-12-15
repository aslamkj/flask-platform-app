from unittest.mock import patch

import redis

from app import app


def test_index():
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_healthz():
    client = app.test_client()
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "alive"}


def test_readyz_healthy():
    client = app.test_client()
    with patch("app.redis_client.ping", return_value=True):
        resp = client.get("/readyz")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ready"


def test_readyz_unhealthy_returns_503():
    client = app.test_client()
    with patch("app.redis_client.ping", side_effect=redis.ConnectionError("down")):
        resp = client.get("/readyz")
    assert resp.status_code == 503
    assert resp.get_json()["status"] == "not_ready"


def test_visits_increments():
    client = app.test_client()
    with patch("app.redis_client.incr", return_value=42):
        resp = client.get("/visits")
    assert resp.status_code == 200
    assert resp.get_json()["visits"] == 42
