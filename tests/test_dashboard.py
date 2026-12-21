from fastapi.testclient import TestClient

from rate_insight.main import app

client = TestClient(app)


def test_dashboard_page_is_served():
    response = client.get("/dashboard")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<h1>Rate Insight</h1>" in response.text


def test_dashboard_assets_are_served():
    assert client.get("/static/dashboard.css").status_code == 200
    assert client.get("/static/dashboard.js").status_code == 200


def test_root_points_to_the_dashboard():
    assert client.get("/").json()["dashboard"] == "/dashboard"