from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.io.validators import IngestionError
from app.schemas.beat import BeatItem, BeatListResponse, BeatSort, BeatUpdateRequest
from app.schemas.errors import ErrorResponse
from app.schemas.common import ClassCode
from app.services.record_service import get_record_or_404
from app.services.review_service import update_beat
from app.storage.models import BeatModel

router = APIRouter()


def _beat_item(beat: BeatModel) -> BeatItem:
    return BeatItem(
        beat_id=beat.beat_id, sample_index=beat.sample_index, time_sec=beat.time_sec,
        scored=beat.scored, model_label=beat.model_label,
        probabilities=beat.probabilities, confidence=beat.confidence,
        low_confidence=beat.low_confidence, support_level=beat.support_level,
        final_label=beat.final_label, label_source=beat.label_source,
        reviewed=beat.reviewed, pre_rr_sec=beat.pre_rr_sec,
        post_rr_sec=beat.post_rr_sec, qc_flags=beat.qc_flags or [],
    )


@router.get("/records/{record_id}/beats", response_model=BeatListResponse, summary="List Beats", responses={404: {"model": ErrorResponse}})
def list_beats(
    record_id: UUID,
    offset: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=1000),
    sort: BeatSort = "time",
    start_sec: float | None = Query(None, ge=0),
    end_sec: float | None = Query(None, ge=0),
    model_label: ClassCode | None = None,
    final_label: ClassCode | None = None,
    reviewed: bool | None = None,
    low_confidence: bool | None = None,
    scored: bool | None = None,
    session: Session = Depends(get_db),
) -> BeatListResponse:
    get_record_or_404(session, record_id)
    statement = select(BeatModel).where(BeatModel.record_id == record_id)
    if start_sec is not None:
        statement = statement.where(BeatModel.time_sec >= start_sec)
    if end_sec is not None:
        if start_sec is not None and end_sec < start_sec:
            raise IngestionError("INVALID_REQUEST", 400, "end_sec must be greater than or equal to start_sec.")
        statement = statement.where(BeatModel.time_sec <= end_sec)
    if model_label is not None:
        statement = statement.where(BeatModel.model_label == model_label)
    if final_label is not None:
        statement = statement.where(BeatModel.final_label == final_label)
    if reviewed is not None:
        statement = statement.where(BeatModel.reviewed.is_(reviewed))
    if low_confidence is not None:
        statement = statement.where(BeatModel.low_confidence.is_(low_confidence) if low_confidence else or_(BeatModel.low_confidence.is_(False), BeatModel.low_confidence.is_(None)))
    if scored is not None:
        statement = statement.where(BeatModel.scored.is_(scored))
    total = session.scalar(select(func.count()).select_from(statement.subquery())) or 0
    if sort == "confidence_asc":
        statement = statement.order_by(BeatModel.confidence.asc().nulls_last(), BeatModel.beat_id.asc())
    elif sort == "confidence_desc":
        statement = statement.order_by(BeatModel.confidence.desc().nulls_last(), BeatModel.beat_id.asc())
    else:
        statement = statement.order_by(BeatModel.beat_id.asc())
    items = session.scalars(statement.offset(offset).limit(limit)).all()
    return BeatListResponse(items=[_beat_item(item) for item in items], total=int(total), offset=offset, limit=limit)


@router.patch("/records/{record_id}/beats/{beat_id}", response_model=BeatItem, summary="Update Beat", responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def patch_beat(record_id: UUID, beat_id: int, payload: BeatUpdateRequest, session: Session = Depends(get_db)) -> BeatItem:
    return _beat_item(update_beat(session, record_id, beat_id, payload))
