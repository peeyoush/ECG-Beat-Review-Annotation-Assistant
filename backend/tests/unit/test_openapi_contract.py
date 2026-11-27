import json
from pathlib import Path
from app.main import app

ROOT = Path(__file__).resolve().parents[3]
OPENAPI_FILE = ROOT / "contracts" / "openapi.json"
REQUIRED_PATHS = {
    "/api/v1/health": {"get"},
    "/api/v1/classes": {"get"},
    "/api/v1/records": {"post"},
    "/api/v1/records/{record_id}": {"get", "delete"},
    "/api/v1/records/{record_id}/signal": {"get"},
    "/api/v1/records/{record_id}/beats": {"get"},
    "/api/v1/records/{record_id}/beats/{beat_id}": {"patch"},
    "/api/v1/records/{record_id}/timeline": {"get"},
    "/api/v1/records/{record_id}/export": {"get"},
    "/api/v1/model-card": {"get"},
}


def test_openapi_file_matches_live_schema():
    assert OPENAPI_FILE.is_file(), "Run python scripts/export_openapi.py before pytest."
    saved = json.loads(OPENAPI_FILE.read_text(encoding="utf-8"))
    assert saved == app.openapi(), "contracts/openapi.json is stale; regenerate it."


def test_required_paths_and_methods_exist_in_openapi():
    schema = app.openapi()
    for path, methods in REQUIRED_PATHS.items():
        assert path in schema["paths"], f"Missing path: {path}"
        assert methods.issubset(schema["paths"][path]), f"Missing method(s) for {path}"


def test_upload_request_is_multipart_with_both_files():
    schema = app.openapi()
    operation = schema["paths"]["/api/v1/records"]["post"]
    content = operation["requestBody"]["content"]
    assert "multipart/form-data" in content
    schema_ref = content["multipart/form-data"]["schema"]["$ref"].split("/")[-1]
    properties = schema["components"]["schemas"][schema_ref]["properties"]
    assert "signal_file" in properties
    assert "annotation_file" in properties
