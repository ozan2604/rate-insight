import pytest
from fastapi.testclient import TestClient

from rate_insight.main import app, get_connection


@pytest.fixture
def client(conn):
    """A test client whose requests use the in-memory sample database."""
    app.dependency_overrides[get_connection] = lambda: conn
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_latest_rates(client):
    response = client.get("/rates/latest")

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_history_accepts_lowercase_codes(client):
    response = client.get("/rates/usd/history", params={"days": 2})

    assert response.status_code == 200
    assert [row["rate_date"] for row in response.json()] == ["2026-12-18", "2026-12-21"]


def test_history_of_unknown_currency_is_404(client):
    response = client.get("/rates/ABC/history")

    assert response.status_code == 404
    assert response.json()["detail"] == "No rates found for ABC"


def test_history_rejects_invalid_days(client):
    assert client.get("/rates/USD/history", params={"days": 0}).status_code == 422


def test_daily_changes(client):
    response = client.get("/rates/changes")

    assert response.status_code == 200
    assert response.json()[0] == {
        "currency_code": "USD",
        "rate_date": "2026-12-21",
        "forex_selling": 51.51,
        "previous_selling": 51.0,
        "change_pct": 1.0,
    }