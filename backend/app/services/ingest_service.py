"""Validate and parse a CSV + annotation-text pair without persisting or scoring it.

B3 owns deterministic input parsing. B5 will connect this result to storage, beat
windows, inference and the POST /records response.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.core.config import get_settings
from app.io.annotation_parser import (
    BEAT_SYMBOLS, KNOWN_SYMBOLS, AnnotationEvent, parse_annotation_text,
)
from app.io.csv_reader import SignalData, read_signal_csv
from app.io.resample import MODEL_SAMPLE_RATE_HZ, resample_signal, scale_annotation_positions
from app.io.validators import (
    IngestionError, validate_sampling_rate, validate_signal_length, validate_upload_size,
)

@dataclass(frozen=True)
class IngestedInput:
    signal: np.ndarray
    original_sampling_rate_hz: float
    model_sampling_rate_hz: float
    resampled: bool
    lead_used: str
    lead_validated: bool
    y_unit: str
    annotations: tuple[AnnotationEvent, ...]
    beat_annotations: tuple[AnnotationEvent, ...]
    unknown_symbols: tuple[str, ...]
    warnings: tuple[dict[str, str], ...]

def parse_upload_pair(
    signal_bytes: bytes,
    annotation_bytes: bytes,
    *,
    lead_name: str | None = None,
    sampling_rate_hz: float | None = None,
    allow_unvalidated_lead: bool = False,
    max_upload_bytes: int | None = None,
) -> IngestedInput:
    settings = get_settings()
    validate_upload_size(
        signal_bytes, annotation_bytes,
        settings.upload_max_bytes if max_upload_bytes is None else max_upload_bytes,
    )
    original_rate = validate_sampling_rate(sampling_rate_hz)
    source: SignalData = read_signal_csv(signal_bytes, lead_name=lead_name)
    validate_signal_length(int(source.values.size))
    if not source.lead_validated and not allow_unvalidated_lead:
        raise IngestionError(
            "UNSUPPORTED_LEAD", 422,
            f"Lead '{source.lead_used}' is not a validated MLII/Lead-II-like lead. Set allow_unvalidated_lead=true to proceed with a warning.",
            {"lead_used": source.lead_used},
        )

    parsed = parse_annotation_text(annotation_bytes)
    out_of_range = [e.sample_index for e in parsed if e.sample_index >= source.values.size]
    if out_of_range:
        raise IngestionError(
            "ANNOTATION_MISMATCH", 422,
            "One or more annotation sample positions fall outside the signal.",
            {"signal_samples": int(source.values.size), "out_of_range_sample_indices": out_of_range[:20]},
        )

    # Unknown symbols are reported but excluded from beat and RR event sequences.
    unknown_symbols = tuple(sorted({e.symbol for e in parsed if e.symbol not in KNOWN_SYMBOLS}))
    known_events = [e for e in parsed if e.symbol in KNOWN_SYMBOLS]
    beat_events = [e for e in known_events if e.symbol in BEAT_SYMBOLS]
    if not beat_events:
        raise IngestionError("MISSING_ANNOTATIONS", 422, "No supported beat annotations (N/S/V/F/Q mapping) were found.")

    signal_360, did_resample = resample_signal(source.values, original_rate)
    scaled_all = scale_annotation_positions(
        [e.sample_index for e in known_events], original_rate, MODEL_SAMPLE_RATE_HZ,
    )
    scaled_events = tuple(
        AnnotationEvent(sample_index=sample, symbol=event.symbol)
        for sample, event in zip(scaled_all, known_events, strict=True)
    )
    if any(e.sample_index >= signal_360.size for e in scaled_events):
        raise IngestionError("ANNOTATION_MISMATCH", 422, "Rescaled annotation position falls outside the 360 Hz signal.")
    scaled_beats = tuple(e for e in scaled_events if e.symbol in BEAT_SYMBOLS)
    beat_positions = [e.sample_index for e in scaled_beats]
    if len(beat_positions) != len(set(beat_positions)):
        raise IngestionError(
            "ANNOTATION_MISMATCH", 422,
            "Two or more beat annotations map to the same 360 Hz sample after resampling.",
        )
    if any(a > b for a, b in zip(beat_positions, beat_positions[1:])):
        raise IngestionError("ANNOTATION_MISMATCH", 422, "Beat annotations must be ordered by sample position.")

    warnings: list[dict[str, str]] = []
    if not source.lead_validated:
        warnings.append({"code": "LEAD_NOT_VALIDATED", "severity": "warning", "message": f"Lead '{source.lead_used}' was accepted by explicit override; its suitability has not been validated."})
    if did_resample:
        warnings.append({"code": "RESAMPLED_TO_360HZ", "severity": "info", "message": f"Signal resampled from {original_rate:g} Hz to 360 Hz; annotation positions were scaled to the model grid."})
    if unknown_symbols:
        warnings.append({"code": "UNKNOWN_ANNOTATION_SYMBOLS", "severity": "warning", "message": "Unknown annotation symbols were excluded from beat classification and RR timing: " + ", ".join(unknown_symbols)})
    return IngestedInput(
        signal=signal_360,
        original_sampling_rate_hz=original_rate,
        model_sampling_rate_hz=MODEL_SAMPLE_RATE_HZ,
        resampled=did_resample,
        lead_used=source.lead_used,
        lead_validated=source.lead_validated,
        y_unit=source.y_unit,
        annotations=scaled_events,
        beat_annotations=scaled_beats,
        unknown_symbols=unknown_symbols,
        warnings=tuple(warnings),
    )
