"""Ten-second summary bins based on current human-final labels."""
from __future__ import annotations
from math import ceil
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.io.validators import IngestionError
from app.ml.constants import CLASS_ORDER
from app.schemas.timeline import TimelineBin, TimelineResponse
from app.services.record_service import get_record_or_404
from app.storage.models import BeatModel


def get_timeline(session: Session, record_id: UUID) -> TimelineResponse:
    record = get_record_or_404(session, record_id)
    bin_size = 10.0
    count = max(1, int(ceil(record.duration_sec / bin_size)))
    bins: list[TimelineBin] = []
    beats = session.scalars(select(BeatModel).where(
        BeatModel.record_id == record_id, BeatModel.final_label.is_not(None),
    )).all()
    counts = [{code: 0 for code in CLASS_ORDER} for _ in range(count)]
    totals = [0 for _ in range(count)]
    for beat in beats:
        index = min(count - 1, int(beat.time_sec // bin_size))
        if beat.final_label in counts[index]:
            counts[index][beat.final_label] += 1
            totals[index] += 1
    for index in range(count):
        start = index * bin_size
        end = min((index + 1) * bin_size, record.duration_sec)
        bins.append(TimelineBin(
            start_sec=start, end_sec=max(start, end),
            counts_by_final_label=counts[index], total_beats=totals[index],
        ))
    return TimelineResponse(record_id=record_id, bin_size_sec=bin_size, bins=bins)
