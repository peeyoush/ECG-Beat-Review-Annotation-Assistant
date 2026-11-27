"""Signal retrieval and time-ordered min/max decimation."""
from __future__ import annotations
import zlib
from uuid import UUID
import numpy as np
from sqlalchemy.orm import Session
from app.io.validators import IngestionError
from app.ml.constants import SAMPLE_RATE_HZ
from app.schemas.signal import SignalResponse
from app.services.record_service import get_record_or_404


def decode_signal(record) -> np.ndarray:
    raw = zlib.decompress(record.signal_blob)
    values = np.frombuffer(raw, dtype="<f4")
    if values.size != record.n_samples:
        raise IngestionError("INTERNAL_ERROR", 500, "Stored signal payload failed its integrity check.")
    return values


def minmax_decimate(values: np.ndarray, start_index: int, max_points: int) -> tuple[np.ndarray, np.ndarray]:
    n = len(values)
    indices = np.arange(start_index, start_index + n, dtype=np.int64)
    if n <= max_points:
        return indices, np.asarray(values, dtype=np.float32)
    bucket_count = max(1, max_points // 2)
    selected: list[int] = []
    for bucket in np.array_split(np.arange(n), bucket_count):
        if bucket.size == 0:
            continue
        segment = values[bucket]
        lo = int(bucket[int(np.argmin(segment))])
        hi = int(bucket[int(np.argmax(segment))])
        selected.extend(sorted({lo, hi}))
    selected_array = np.asarray(selected[:max_points], dtype=np.int64)
    return indices[selected_array], np.asarray(values[selected_array], dtype=np.float32)


def get_signal_window(session: Session, record_id: UUID, start_sec: float, end_sec: float | None, max_points: int) -> SignalResponse:
    record = get_record_or_404(session, record_id)
    if max_points < 2:
        raise IngestionError("INVALID_REQUEST", 400, "max_points must be at least 2.")
    if start_sec < 0 or start_sec >= record.duration_sec:
        raise IngestionError("INVALID_REQUEST", 400, "start_sec must be within the record duration.")
    actual_end = min(end_sec if end_sec is not None else start_sec + 120.0, record.duration_sec)
    if actual_end <= start_sec:
        raise IngestionError("INVALID_REQUEST", 400, "end_sec must be greater than start_sec.")
    if actual_end - start_sec > 120.0:
        raise IngestionError("INVALID_REQUEST", 400, "Signal windows cannot exceed 120 seconds.")
    signal = decode_signal(record)
    start_index = max(0, int(np.floor(start_sec * SAMPLE_RATE_HZ)))
    stop_index = min(record.n_samples, int(np.ceil(actual_end * SAMPLE_RATE_HZ)) + 1)
    segment = signal[start_index:stop_index]
    if segment.size == 0:
        raise IngestionError("INVALID_REQUEST", 400, "Requested signal window contains no samples.")
    indices, values = minmax_decimate(segment, start_index, max_points)
    times = (indices / SAMPLE_RATE_HZ).astype(float).tolist()
    return SignalResponse(
        record_id=record.id,
        start_sec=float(times[0]),
        end_sec=float(times[-1]),
        sampling_rate=360,
        lead=record.lead_used,
        y_unit=record.y_unit,
        n_points=len(values),
        downsampled=len(segment) > max_points,
        t=times,
        v=values.astype(float).tolist(),
    )
