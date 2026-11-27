"""Resample a signal and annotation positions onto the model's 360 Hz grid."""
from __future__ import annotations

from fractions import Fraction
import math

import numpy as np
from scipy.signal import resample_poly

from app.io.validators import IngestionError

MODEL_SAMPLE_RATE_HZ = 360.0

def resample_signal(values: np.ndarray, original_rate_hz: float) -> tuple[np.ndarray, bool]:
    source = np.asarray(values, dtype=np.float64)
    if source.ndim != 1 or source.size == 0 or not np.isfinite(source).all():
        raise IngestionError("INVALID_REQUEST", 400, "ECG signal must be a non-empty finite one-dimensional series.")
    if not math.isfinite(original_rate_hz) or original_rate_hz <= 0:
        raise IngestionError("UNSUPPORTED_SAMPLING_RATE", 422, "Sampling rate must be finite and greater than zero.")
    if math.isclose(original_rate_hz, MODEL_SAMPLE_RATE_HZ, rel_tol=0.0, abs_tol=1e-9):
        return source.copy(), False
    ratio = Fraction(MODEL_SAMPLE_RATE_HZ / original_rate_hz).limit_denominator(10_000)
    if ratio.numerator > 10_000 or ratio.denominator > 10_000:
        raise IngestionError("UNSUPPORTED_SAMPLING_RATE", 422, "Sampling-rate conversion ratio is too large.")
    converted = resample_poly(source, ratio.numerator, ratio.denominator)
    if converted.size < 201:
        raise IngestionError("SIGNAL_TOO_SHORT", 422, "Resampled signal is too short for a complete beat window.")
    if not np.isfinite(converted).all():
        raise IngestionError("INVALID_REQUEST", 400, "Resampling produced non-finite signal values.")
    return converted.astype(np.float64, copy=False), True

def scale_annotation_positions(sample_indices: list[int], original_rate_hz: float, target_rate_hz: float = 360.0) -> list[int]:
    if not math.isfinite(original_rate_hz) or original_rate_hz <= 0:
        raise IngestionError("UNSUPPORTED_SAMPLING_RATE", 422, "Sampling rate must be finite and greater than zero.")
    return [int(round(index * target_rate_hz / original_rate_hz)) for index in sample_indices]
