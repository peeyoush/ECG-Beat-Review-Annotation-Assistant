from uuid import uuid4
import pytest
from pydantic import ValidationError
from app.schemas.beat import BeatUpdateRequest
from app.schemas.common import CLASS_ORDER, ClassCatalog
from app.schemas.errors import ErrorResponse


def test_class_order_is_frozen():
    assert CLASS_ORDER == ("N", "S", "V", "F", "Q")


def test_patch_requires_at_least_one_field():
    with pytest.raises(ValidationError):
        BeatUpdateRequest()
    assert BeatUpdateRequest(reviewed=True).reviewed is True
    assert BeatUpdateRequest(final_label="V").final_label == "V"


def test_patch_does_not_accept_null_final_label():
    with pytest.raises(ValidationError):
        BeatUpdateRequest(final_label=None)


def test_error_envelope_shape():
    item = ErrorResponse.model_validate({"error": {
        "code": "RECORD_NOT_FOUND", "message": "Record not found", "details": None,
        "request_id": str(uuid4()),
    }})
    assert item.error.details is None
