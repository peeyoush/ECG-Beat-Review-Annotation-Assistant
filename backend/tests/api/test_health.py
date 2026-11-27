from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_returns_contract_schema_and_loaded_m7_status():
    response = client.get("/api/v1/health")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "ok"
    assert body["api_version"] == "1.0.0"
    assert body["model"]["loaded"] is True
    assert body["model"]["version"] == "m7-final-1.0.0"
    assert body["model"]["is_stub"] is False
    assert body["model"]["calibrated"] is True
    # M7 uses per-class thresholds; V1 exposes only one optional scalar.
    assert body["model"]["confidence_threshold"] is None
    assert response.headers["X-API-Version"] == "1.0.0"
