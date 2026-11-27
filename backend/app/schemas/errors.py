from __future__ import annotations

from typing import Any, Literal
from pydantic import Field
from app.schemas.common import ContractModel

ErrorCode = Literal[
    "UNSUPPORTED_FORMAT",
    "MISSING_ANNOTATIONS",
    "SIGNAL_TOO_SHORT",
    "UNSUPPORTED_LEAD",
    "UNSUPPORTED_SAMPLING_RATE",
    "ANNOTATION_MISMATCH",
    "FILE_TOO_LARGE",
    "INVALID_REQUEST",
    "RECORD_NOT_FOUND",
    "BEAT_NOT_FOUND",
    "MODEL_NOT_LOADED",
    "INTERNAL_ERROR",
]


class ErrorBody(ContractModel):
    code: ErrorCode
    message: str
    details: dict[str, Any] | None = None
    request_id: str


class ErrorResponse(ContractModel):
    error: ErrorBody
