"""CSV and JSON export of current annotations and review state."""
from __future__ import annotations
import csv
import io
import json
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.io.validators import IngestionError
from app.storage.models import BeatModel
from app.services.record_service import get_record_or_404


def export_record(session: Session, record_id: UUID, export_format: str) -> tuple[bytes, str, str]:
    record = get_record_or_404(session, record_id)
    if export_format == "physionet":
        raise IngestionError("INVALID_REQUEST", 400, "PhysioNet .atr export is not enabled until symbol mapping and round-trip behaviour are verified.")
    beats = session.scalars(select(BeatModel).where(
        BeatModel.record_id == record_id,
    ).order_by(BeatModel.beat_id)).all()
    rows = [{
        "beat_id": beat.beat_id,
        "sample_index": beat.sample_index,
        "time_sec": beat.time_sec,
        "scored": beat.scored,
        "model_label": beat.model_label,
        "probabilities": beat.probabilities,
        "confidence": beat.confidence,
        "final_label": beat.final_label,
        "label_source": beat.label_source,
        "reviewed": beat.reviewed,
        "pre_rr_sec": beat.pre_rr_sec,
        "post_rr_sec": beat.post_rr_sec,
        "qc_flags": beat.qc_flags,
    } for beat in beats]
    if export_format == "json":
        payload = {
            "record_id": str(record.id), "display_name": record.display_name,
            "sampling_rate_hz": 360, "duration_sec": record.duration_sec,
            "notice": "Educational and annotation assistance only. Not for clinical use or diagnosis.",
            "beats": rows,
        }
        return json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2).encode("utf-8"), "application/json", f"ecg-record-{record.id}.json"
    if export_format != "csv":
        raise IngestionError("INVALID_REQUEST", 400, "Unsupported export format.")
    buffer = io.StringIO(newline="")
    fields = ["beat_id", "sample_index", "time_sec", "scored", "model_label", "probabilities", "confidence", "final_label", "label_source", "reviewed", "pre_rr_sec", "post_rr_sec", "qc_flags"]
    writer = csv.DictWriter(buffer, fieldnames=fields)
    writer.writeheader()
    for row in rows:
        row["probabilities"] = json.dumps(row["probabilities"], separators=(",", ":")) if row["probabilities"] is not None else ""
        row["qc_flags"] = ";".join(row["qc_flags"] or [])
        writer.writerow(row)
    return buffer.getvalue().encode("utf-8"), "text/csv; charset=utf-8", f"ecg-record-{record.id}.csv"
