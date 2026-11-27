"""Shared input validation and typed ingestion errors."""
from __future__ import annotations

from dataclasses import dataclass
import math

ERROR_STATUS = {
    "UNSUPPORTED_FORMAT": 415,
    "MISSING_ANNOTATIONS": 422,
    "SIGNAL_TOO_SHORT": 422,
    "UNSUPPORTED_LEAD": 422,
    "UNSUPPORTED_SAMPLING_RATE": 422,
    "ANNOTATION_MISMATCH": 422,
    "FILE_TOO_LARGE": 413,
    "INVALID_REQUEST": 400,
}

@dataclass
class IngestionError(Exception):
    code: str
    status_code: int
    message: str
    details: dict | None = None

    def __str__(self) -> str:
        return self.message

def validate_sampling_rate(sampling_rate_hz: float | None) -> float:
    # The supported MIT-BIH source is 360 Hz. When the optional form field is omitted,
    # use 360 Hz; a different source rate must be supplied explicitly by the uploader.
    value = 360.0 if sampling_rate_hz is None else float(sampling_rate_hz)
    if not math.isfinite(value) or value <= 0:
        raise IngestionError("UNSUPPORTED_SAMPLING_RATE", 422, "Sampling rate must be a finite positive number.")
    return value

def validate_signal_length(n_samples: int) -> None:
    if n_samples < 201:
        raise IngestionError(
            "SIGNAL_TOO_SHORT", 422,
            "Signal must contain at least 201 samples for one complete beat window.",
            {"n_samples": n_samples, "minimum_samples": 201},
        )

def validate_upload_size(signal_bytes: bytes, annotation_bytes: bytes, max_bytes: int = 104_857_600) -> None:
    total = len(signal_bytes) + len(annotation_bytes)
    if total > max_bytes:
        raise IngestionError(
            "FILE_TOO_LARGE", 413,
            "Combined upload exceeds the 100 MB request limit.",
            {"upload_bytes": total, "max_bytes": max_bytes},
        )
