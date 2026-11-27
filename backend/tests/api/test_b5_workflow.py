from __future__ import annotations
import numpy as np
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.api.deps import get_db
from app.ml.stub_pipeline import StubPipeline
from app.api.deps import get_model_pipeline
from app.storage.database import Base
from app.storage import models  # noqa: F401


@pytest.fixture
def b5_client():
    engine = create_engine("sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_db():
        with TestingSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_model_pipeline] = lambda: StubPipeline()
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def upload_pair():
    n = 600
    t = np.arange(n, dtype=float) / 360.0
    signal = (0.2 * np.sin(2 * np.pi * 1.2 * t) + 0.03 * np.sin(2 * np.pi * 17 * t))
    signal_text = "Time,MLII\n" + "\n".join(f"{i/360:.6f},{value:.8f}" for i, value in enumerate(signal))
    annotation_text = "Time\tSample #\tType\tSub\tChan\tNum\tAux\n" + "\n".join([
        "0.138889\t50\tN\t0\t0\t0\t",
        "0.555556\t200\tV\t0\t0\t0\t",
        "1.111111\t400\tN\t0\t0\t0\t",
    ])
    return signal_text.encode(), annotation_text.encode()


def test_upload_persist_signal_beats_review_export_delete(b5_client):
    signal, annotations = upload_pair()
    response = b5_client.post("/api/v1/records", files={
        "signal_file": ("sample.csv", signal, "text/csv"),
        "annotation_file": ("sample_annotations.txt", annotations, "text/plain"),
    }, data={"format_hint": "csv", "display_name": "B5 integration test"})
    assert response.status_code == 201, response.text
    record = response.json()
    record_id = record["record_id"]
    assert record["n_beats"] == 3
    assert record["n_beats_scored"] == 2
    assert record["n_beats_unscored"] == 1
    assert record["model_is_stub"] is True
    assert any(w["code"] == "STUB_MODEL" for w in record["warnings"])

    get_record = b5_client.get(f"/api/v1/records/{record_id}")
    assert get_record.status_code == 200
    assert get_record.json()["display_name"] == "B5 integration test"

    beats = b5_client.get(f"/api/v1/records/{record_id}/beats", params={"limit": 10})
    assert beats.status_code == 200
    assert beats.json()["total"] == 3
    assert beats.json()["items"][0]["scored"] is False
    assert beats.json()["items"][0]["final_label"] is None

    signal_response = b5_client.get(f"/api/v1/records/{record_id}/signal", params={"start_sec": 0, "end_sec": 1.5, "max_points": 30})
    assert signal_response.status_code == 200
    assert signal_response.json()["downsampled"] is True
    assert len(signal_response.json()["t"]) <= 30
    assert len(signal_response.json()["t"]) == len(signal_response.json()["v"])

    timeline = b5_client.get(f"/api/v1/records/{record_id}/timeline")
    assert timeline.status_code == 200
    assert timeline.json()["bins"]

    correction = b5_client.patch(f"/api/v1/records/{record_id}/beats/1", json={"final_label": "V"})
    assert correction.status_code == 200
    assert correction.json()["final_label"] == "V"
    assert correction.json()["label_source"] == "human"
    assert correction.json()["reviewed"] is True

    record_after = b5_client.get(f"/api/v1/records/{record_id}").json()
    assert record_after["review_progress"]["reviewed"] == 1
    assert record_after["review_progress"]["corrected"] == 1

    csv_export = b5_client.get(f"/api/v1/records/{record_id}/export", params={"format": "csv"})
    assert csv_export.status_code == 200
    assert "text/csv" in csv_export.headers["content-type"]
    assert b"final_label" in csv_export.content
    json_export = b5_client.get(f"/api/v1/records/{record_id}/export", params={"format": "json"})
    assert json_export.status_code == 200
    assert json_export.json()["beats"][1]["final_label"] == "V"

    deleted = b5_client.delete(f"/api/v1/records/{record_id}")
    assert deleted.status_code == 204
    missing = b5_client.get(f"/api/v1/records/{record_id}")
    assert missing.status_code == 404


def test_upload_rejects_missing_annotations_without_persisting(b5_client):
    signal, _ = upload_pair()
    response = b5_client.post("/api/v1/records", files={
        "signal_file": ("sample.csv", signal, "text/csv"),
        "annotation_file": ("empty.txt", b"", "text/plain"),
    }, data={"format_hint": "csv"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "MISSING_ANNOTATIONS"


def test_physionet_export_is_explicitly_disabled(b5_client):
    signal, annotations = upload_pair()
    response = b5_client.post("/api/v1/records", files={
        "signal_file": ("sample.csv", signal, "text/csv"),
        "annotation_file": ("sample_annotations.txt", annotations, "text/plain"),
    }, data={"format_hint": "csv"})
    record_id = response.json()["record_id"]
    export = b5_client.get(f"/api/v1/records/{record_id}/export", params={"format": "physionet"})
    assert export.status_code == 501
