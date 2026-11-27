"""Human-authoritative beat review updates."""
from __future__ import annotations
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.io.validators import IngestionError
from app.schemas.beat import BeatUpdateRequest
from app.storage.models import BeatModel
from app.services.record_service import get_record_or_404


def update_beat(session: Session, record_id: UUID, beat_id: int, payload: BeatUpdateRequest) -> BeatModel:
    get_record_or_404(session, record_id)
    beat = session.scalar(select(BeatModel).where(
        BeatModel.record_id == record_id, BeatModel.beat_id == beat_id,
    ))
    if beat is None:
        raise IngestionError("BEAT_NOT_FOUND", 404, "Beat was not found in this record.")
    fields = payload.model_fields_set
    if "final_label" in fields:
        if not beat.scored:
            raise IngestionError("INVALID_REQUEST", 400, "An unscored edge beat cannot receive a model-review label through this endpoint.")
        beat.final_label = payload.final_label
        beat.label_source = "model" if payload.final_label == beat.model_label else "human"
        if "reviewed" not in fields or payload.reviewed is None:
            beat.reviewed = True
    if "reviewed" in fields and payload.reviewed is not None:
        beat.reviewed = payload.reviewed
    session.commit()
    session.refresh(beat)
    return beat
