from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.errors import install_exception_handlers
from app.io.validators import IngestionError

def test_ingestion_error_maps_to_contract_envelope():
    app = FastAPI()
    install_exception_handlers(app)

    @app.get("/trigger")
    async def trigger():
        raise IngestionError("UNSUPPORTED_LEAD", 422, "Lead not supported.", {"lead": "V5"})

    response = TestClient(app).get("/trigger")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "UNSUPPORTED_LEAD"
    assert response.json()["error"]["details"] == {"lead": "V5"}

def test_unknown_symbols_are_reported_and_excluded():
    from app.services.ingest_service import parse_upload_pair

    signal = ("MLII\n" + "\n".join("0.1" for _ in range(300)) + "\n").encode()
    result = parse_upload_pair(signal, b"0.1 100 N 0 0 0\n0.2 150 ? 0 0 0\n")
    assert result.unknown_symbols == ("?",)
    assert [event.symbol for event in result.beat_annotations] == ["N"]
    assert result.warnings[0]["code"] == "UNKNOWN_ANNOTATION_SYMBOLS"
