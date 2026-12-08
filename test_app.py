"""Tests pytest de l'application Flask (via test_client)."""
import pytest

from app import app


@pytest.fixture(name="client")
def flask_client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index(client):
    """GET / doit renvoyer un message JSON de bienvenue."""
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.get_json()
    assert "message" in data


def test_health(client):
    """GET /health doit renvoyer status ok."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}
