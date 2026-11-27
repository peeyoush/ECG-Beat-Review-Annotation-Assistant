from fastapi.testclient import TestClient

from app.main import app


def test_health_response_contains_api_version_header():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.headers.get("x-api-version") == "1.0.0"
    assert response.headers.get("x-request-id")


def test_health_endpoint_does_not_claim_stub_is_a_real_model():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    model = response.json()["model"]
    if model["is_stub"]:
        assert model["version"] == "stub-v1"
        assert model["calibrated"] is False
