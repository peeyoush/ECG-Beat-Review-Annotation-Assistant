from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_classes_is_static_catalog_data():
    response = client.get("/api/v1/classes")
    assert response.status_code == 200
    data = response.json()
    assert data["class_order"] == ["N", "S", "V", "F", "Q"]
    assert [item["code"] for item in data["classes"]] == data["class_order"]
    assert {item["code"]: item["support_level"] for item in data["classes"]} == {
        "N": "supported", "S": "experimental", "V": "supported",
        "F": "unsupported", "Q": "experimental",
    }
    assert "not for clinical use" in data["notice"].lower()
    assert response.headers["x-api-version"] == "1.0.0"


def test_model_card_returns_frozen_m7_evaluation():
    response = client.get("/api/v1/model-card")
    assert response.status_code == 200
    evaluation = response.json()["evaluation"]
    assert isinstance(evaluation, dict)
    assert evaluation["not_a_diagnostic_tool"] is True
    assert evaluation["headline_metrics"]["macro_f1_5_class"] == 0.501716
    assert evaluation["headline_metrics"]["macro_f1_4_class_n_s_v_q"] == 0.625019
    assert evaluation["independent_demo_person_holdout_available"] is False


def test_health_has_contract_fields():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"status", "api_version", "time_utc", "model"}
    assert set(body["model"]) == {"loaded", "version", "is_stub", "calibrated", "confidence_threshold"}
