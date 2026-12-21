from fastapi.testclient import TestClient

from rate_insight import __version__
from rate_insight.main import app

client = TestClient(app)


def test_root_points_to_docs():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["docs"] == "/docs"


def test_health_reports_ok_and_version():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": __version__}


def test_unknown_route_returns_404():
    response = client.get("/does-not-exist")

    assert response.status_code == 404
