from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "Business AI Scratch"


def test_root_declares_deployment_disabled() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["deployment"] == "disabled_until_step_10"
