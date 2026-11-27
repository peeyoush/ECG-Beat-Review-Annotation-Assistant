"""Expiry cleanup; raw uploaded files are never retained after parsing."""
from __future__ import annotations
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.storage.models import RecordModel


def cleanup_expired_records(session: Session, now: datetime | None = None) -> int:
    cutoff = now or datetime.now(timezone.utc)
    expired = session.scalars(select(RecordModel).where(RecordModel.expires_at <= cutoff)).all()
    count = len(expired)
    for record in expired:
        session.delete(record)
    if count:
        session.commit()
    return count
