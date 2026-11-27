"""Session-backed PostgreSQL repository operations used by B5 services."""
from __future__ import annotations
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.storage.models import BeatModel, RecordModel


class PostgresRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_record(self, record: RecordModel) -> RecordModel:
        self.session.add(record)
        self.session.flush()
        return record

    def get_record(self, record_id: UUID) -> RecordModel | None:
        return self.session.scalar(select(RecordModel).where(RecordModel.id == record_id))

    def delete_record(self, record: RecordModel) -> None:
        self.session.delete(record)

    def get_beat(self, record_id: UUID, beat_id: int) -> BeatModel | None:
        return self.session.scalar(select(BeatModel).where(
            BeatModel.record_id == record_id, BeatModel.beat_id == beat_id,
        ))
