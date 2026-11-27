"""SQLAlchemy persistence models for ECG records and human-reviewed beats."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, LargeBinary, String, Uuid, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.storage.database import Base


class RecordModel(Base):
    __tablename__ = "ecg_records"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(160), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    source_format: Mapped[str] = mapped_column(String(16), nullable=False, default="csv")
    original_sampling_rate_hz: Mapped[float] = mapped_column(Float, nullable=False)
    resampled: Mapped[bool] = mapped_column(Boolean, nullable=False)
    duration_sec: Mapped[float] = mapped_column(Float, nullable=False)
    n_samples: Mapped[int] = mapped_column(Integer, nullable=False)
    lead_used: Mapped[str] = mapped_column(String(80), nullable=False)
    lead_validated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    y_unit: Mapped[str] = mapped_column(String(40), nullable=False, default="input units")
    signal_blob: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    warnings: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    model_version: Mapped[str | None] = mapped_column(String(80), nullable=True)
    model_is_stub: Mapped[bool] = mapped_column(Boolean, nullable=False)
    model_calibrated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    mean_heart_rate_bpm: Mapped[float | None] = mapped_column(Float, nullable=True)
    min_heart_rate_bpm: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_heart_rate_bpm: Mapped[float | None] = mapped_column(Float, nullable=True)

    beats: Mapped[list["BeatModel"]] = relationship(
        back_populates="record", cascade="all, delete-orphan", passive_deletes=True,
        order_by="BeatModel.beat_id",
    )


class BeatModel(Base):
    __tablename__ = "ecg_beats"
    __table_args__ = (
        Index("ix_ecg_beats_record_time", "record_id", "time_sec"),
        Index("ix_ecg_beats_record_confidence", "record_id", "confidence"),
        Index("ix_ecg_beats_record_final_label", "record_id", "final_label"),
    )

    record_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("ecg_records.id", ondelete="CASCADE"), primary_key=True,
    )
    beat_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sample_index: Mapped[int] = mapped_column(Integer, nullable=False)
    time_sec: Mapped[float] = mapped_column(Float, nullable=False)
    scored: Mapped[bool] = mapped_column(Boolean, nullable=False)
    model_label: Mapped[str | None] = mapped_column(String(1), nullable=True)
    probabilities: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    low_confidence: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    support_level: Mapped[str | None] = mapped_column(String(16), nullable=True)
    final_label: Mapped[str | None] = mapped_column(String(1), nullable=True)
    label_source: Mapped[str] = mapped_column(String(16), nullable=False)
    reviewed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    pre_rr_sec: Mapped[float | None] = mapped_column(Float, nullable=True)
    post_rr_sec: Mapped[float | None] = mapped_column(Float, nullable=True)
    qc_flags: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    record: Mapped[RecordModel] = relationship(back_populates="beats")
