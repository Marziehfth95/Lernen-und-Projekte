from fastapi.testclient import TestClient

from backend.app.main import app


def test_root():
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "project": "GovernanceFlow AI",
        "version": "0.1.0",
        "status": "running",
    }


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "governanceflow-backend",
    }