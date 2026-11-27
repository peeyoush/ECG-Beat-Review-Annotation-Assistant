"""Record creation, retrieval, summaries and deletion."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID, uuid4
import zlib
import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.io.annotation_parser import MASK_SYMBOLS
from app.io.validators import IngestionError
from app.ml.constants import CLASS_ORDER, SAMPLE_RATE_HZ
from app.ml.pipeline import Pipeline
from app.ml.windows import extract_beat_windows
from app.ml.reference_features import reference_features
from app.ml.rr_features import align_rr_features, compute_rr_features, compute_rr_features_for_annotations, interval_flags
from app.ml.pipeline import build_feature_matrix
from app.schemas.record import RecordSummary, HeartRateRange, ReviewProgress
from app.schemas.common import WarningItem
from app.services.ingest_service import parse_upload_pair
from app.storage.models import BeatModel, RecordModel
from app.storage.postgres_repo import PostgresRepository


def _class_support_levels() -> dict[str, str]:
    import json
    catalog = Path(__file__).resolve().parents[3] / "contracts" / "class_catalog.json"
    data = json.loads(catalog.read_text(encoding="utf-8"))
    return {item["code"]: item["support_level"] for item in data["classes"]}


def _finite_or_none(value: float) -> float | None:
    return float(value) if np.isfinite(value) else None


def record_to_summary(session: Session, record: RecordModel) -> RecordSummary:
    beats = session.scalars(select(BeatModel).where(BeatModel.record_id == record.id)).all()
    counts = {code: 0 for code in CLASS_ORDER}
    for beat in beats:
        if beat.model_label in counts:
            counts[beat.model_label] += 1
    scored_total = sum(counts.values())
    percentages = {
        code: (100.0 * counts[code] / scored_total if scored_total else 0.0)
        for code in CLASS_ORDER
    }
    reviewed = sum(1 for beat in beats if beat.reviewed)
    corrected = sum(1 for beat in beats if beat.label_source == "human")
    hr_range = None
    if record.min_heart_rate_bpm is not None and record.max_heart_rate_bpm is not None:
        hr_range = HeartRateRange(
            min_bpm=record.min_heart_rate_bpm,
            max_bpm=record.max_heart_rate_bpm,
        )
    return RecordSummary(
        record_id=record.id,
        display_name=record.display_name,
        created_at=record.created_at,
        expires_at=record.expires_at,
        source_format="csv",
        original_sampling_rate_hz=record.original_sampling_rate_hz,
        model_sampling_rate_hz=360,
        resampled=record.resampled,
        duration_sec=record.duration_sec,
        n_samples=record.n_samples,
        lead_used=record.lead_used,
        lead_validated=record.lead_validated,
        n_beats=len(beats),
        n_beats_scored=sum(1 for beat in beats if beat.scored),
        n_beats_unscored=sum(1 for beat in beats if not beat.scored),
        mean_heart_rate_bpm=record.mean_heart_rate_bpm,
        heart_rate_range_bpm=hr_range,
        class_counts_predicted=counts,
        class_percent_estimated=percentages,
        review_progress=ReviewProgress(reviewed=reviewed, total=len(beats), corrected=corrected),
        warnings=[WarningItem.model_validate(item) for item in (record.warnings or [])],
        model_version=record.model_version,
        model_is_stub=record.model_is_stub,
        model_calibrated=record.model_calibrated,
    )


def get_record_or_404(session: Session, record_id: UUID) -> RecordModel:
    record = PostgresRepository(session).get_record(record_id)
    if record is None:
        raise IngestionError("RECORD_NOT_FOUND", 404, "Record was not found or has expired.")
    return record


def create_record_from_uploads(
    session: Session, pipeline: Pipeline, signal_bytes: bytes, annotation_bytes: bytes,
    *, display_name: str | None, lead_name: str | None, sampling_rate_hz: float | None,
    allow_unvalidated_lead: bool,
) -> RecordSummary:
    settings = get_settings()
    parsed = parse_upload_pair(
        signal_bytes, annotation_bytes, lead_name=lead_name,
        sampling_rate_hz=sampling_rate_hz,
        allow_unvalidated_lead=allow_unvalidated_lead,
        max_upload_bytes=settings.upload_max_bytes,
    )
    beat_events = list(parsed.beat_annotations)
    beat_samples = np.asarray([event.sample_index for event in beat_events], dtype=np.int64)
    if beat_samples.size == 0:
        raise IngestionError("MISSING_ANNOTATIONS", 422, "No supported beat annotations were found.")

    windows = extract_beat_windows(parsed.signal, beat_samples)
    if len(beat_samples) >= 2:
        rr_batch = compute_rr_features_for_annotations(parsed.annotations, fs=SAMPLE_RATE_HZ)
        rr_all = align_rr_features(rr_batch, beat_samples)
        marker_events = [event for event in parsed.annotations if event.symbol in MASK_SYMBOLS]
        masked_intervals = interval_flags(
            beat_samples,
            [event.sample_index for event in marker_events],
            [event.symbol for event in marker_events],
        )
    else:
        rr_all = np.full((len(beat_samples), 5), np.nan, dtype=np.float32)
        masked_intervals = np.zeros(len(beat_samples), dtype=bool)

    scored_samples = windows.scored_samples
    if len(scored_samples):
        morphology = reference_features(windows.windows)
        rr_scored = align_rr_features(
            type("RRBatch", (), {"beat_samples": beat_samples, "features": rr_all})(),
            scored_samples,
        )
        feature_matrix = build_feature_matrix(morphology, rr_scored)
        prediction_batch = pipeline.predict_with_details(feature_matrix)
        probabilities = prediction_batch.probabilities
        if probabilities.shape != (len(scored_samples), len(CLASS_ORDER)):
            raise IngestionError("MODEL_NOT_LOADED", 503, "Model returned an incompatible probability matrix.")
        if not (
            len(prediction_batch.labels) == len(scored_samples)
            and len(prediction_batch.confidence) == len(scored_samples)
            and len(prediction_batch.low_confidence) == len(scored_samples)
            and len(prediction_batch.review_reasons) == len(scored_samples)
        ):
            raise IngestionError("MODEL_NOT_LOADED", 503, "Model returned incompatible prediction details.")
    else:
        probabilities = np.empty((0, len(CLASS_ORDER)), dtype=np.float32)
        prediction_batch = None

    support = _class_support_levels()
    sample_to_prediction: dict[int, tuple[str, dict[str, float], float, bool | None, str]] = {}
    counts = {code: 0 for code in CLASS_ORDER}
    for prediction_index, (sample, row) in enumerate(zip(scored_samples, probabilities, strict=True)):
        # M7 labels are the RF argmax; calibrated argmax is used only for review.
        assert prediction_batch is not None
        label = prediction_batch.labels[prediction_index]
        prob_map = {code: float(row[i]) for i, code in enumerate(CLASS_ORDER)}
        confidence = float(prediction_batch.confidence[prediction_index])
        low_conf = prediction_batch.low_confidence[prediction_index]
        review_reason = prediction_batch.review_reasons[prediction_index]
        sample_to_prediction[int(sample)] = (label, prob_map, confidence, low_conf, review_reason)
        counts[label] += 1

    warnings = list(parsed.warnings)
    if pipeline.is_stub:
        warnings.append({
            "code": "STUB_MODEL", "severity": "critical",
            "message": "This record was scored by a deterministic placeholder, not a trained ECG classifier. Predictions are demonstration-only.",
        })
    if not pipeline.calibrated:
        warnings.append({
            "code": "MODEL_NOT_CALIBRATED", "severity": "warning",
            "message": "Model confidence values are not calibrated probabilities.",
        })
    if np.any(~windows.complete_mask):
        warnings.append({
            "code": "BEATS_NOT_SCORED_EDGE", "severity": "info",
            "message": "One or more annotated beats lacked a complete 201-sample window and were not scored.",
        })
    if np.any(masked_intervals):
        warnings.append({
            "code": "RR_INTERVALS_MASKED", "severity": "warning",
            "message": "One or more RR intervals contained a marker that masks the interval under Version A.",
        })
    if any(event.symbol == "~" for event in parsed.annotations):
        warnings.append({
            "code": "NOISY_SEGMENTS_MARKED", "severity": "warning",
            "message": "The annotation file contains noisy-segment markers; affected RR intervals were masked according to Version A.",
        })

    rr_valid = rr_all[:, 0]
    hr_values = 60.0 / rr_valid[np.isfinite(rr_valid) & (rr_valid > 0)]
    mean_hr = float(np.mean(hr_values)) if hr_values.size else None
    min_hr = float(np.min(hr_values)) if hr_values.size else None
    max_hr = float(np.max(hr_values)) if hr_values.size else None

    now = datetime.now(timezone.utc)
    record_id = uuid4()
    safe_name = (display_name or "ECG record").strip()[:160] or "ECG record"
    signal32 = np.asarray(parsed.signal, dtype="<f4")
    record = RecordModel(
        id=record_id,
        display_name=safe_name,
        created_at=now,
        expires_at=now + timedelta(hours=settings.retention_hours),
        source_format="csv",
        original_sampling_rate_hz=parsed.original_sampling_rate_hz,
        resampled=parsed.resampled,
        duration_sec=(len(signal32) - 1) / SAMPLE_RATE_HZ,
        n_samples=len(signal32),
        lead_used=parsed.lead_used,
        lead_validated=parsed.lead_validated,
        y_unit=parsed.y_unit,
        signal_blob=zlib.compress(signal32.tobytes(), level=6),
        warnings=warnings,
        model_version=pipeline.version,
        model_is_stub=pipeline.is_stub,
        model_calibrated=pipeline.calibrated,
        mean_heart_rate_bpm=mean_hr,
        min_heart_rate_bpm=min_hr,
        max_heart_rate_bpm=max_hr,
    )
    for beat_index, (event, is_complete, rr_row) in enumerate(zip(beat_events, windows.complete_mask, rr_all, strict=True)):
        sample = int(event.sample_index)
        prediction = sample_to_prediction.get(sample)
        if prediction is None:
            model_label = None
            prob_map = None
            confidence = None
            low_confidence = None
            final_label = None
            label_source = "unlabelled"
        else:
            model_label, prob_map, confidence, low_confidence, review_reason = prediction
            final_label = model_label
            label_source = "model"
        qc_flags: list[str] = []
        if prediction is not None and review_reason != "NONE":
            qc_flags.extend(review_reason.split(";"))
        if not bool(is_complete):
            qc_flags.append("BEATS_NOT_SCORED_EDGE")
        masked_pre = bool(masked_intervals[beat_index]) if beat_index < len(masked_intervals) else False
        masked_post = bool(masked_intervals[beat_index + 1]) if beat_index + 1 < len(masked_intervals) else False
        if masked_pre or masked_post:
            qc_flags.append("RR_INTERVALS_MASKED")
        record.beats.append(BeatModel(
            record_id=record_id,
            beat_id=beat_index,
            sample_index=sample,
            time_sec=sample / SAMPLE_RATE_HZ,
            scored=bool(is_complete),
            model_label=model_label,
            probabilities=prob_map,
            confidence=confidence,
            low_confidence=low_confidence,
            support_level=support.get(model_label) if model_label else None,
            final_label=final_label,
            label_source=label_source,
            reviewed=False,
            pre_rr_sec=_finite_or_none(float(rr_row[0])),
            post_rr_sec=_finite_or_none(float(rr_row[1])),
            qc_flags=qc_flags,
        ))
    session.add(record)
    session.commit()
    session.refresh(record)
    return record_to_summary(session, record)


def get_record_summary(session: Session, record_id: UUID) -> RecordSummary:
    record = get_record_or_404(session, record_id)
    return record_to_summary(session, record)


def delete_record(session: Session, record_id: UUID) -> None:
    record = get_record_or_404(session, record_id)
    session.delete(record)
    session.commit()
