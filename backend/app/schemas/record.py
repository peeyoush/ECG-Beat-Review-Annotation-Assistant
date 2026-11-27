from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import Field
from app.schemas.common import ClassCode, ContractModel, WarningItem


class HeartRateRange(ContractModel):
    min_bpm: float
    max_bpm: float


class ReviewProgress(ContractModel):
    reviewed: int = Field(ge=0)
    total: int = Field(ge=0)
    corrected: int = Field(ge=0)


class RecordSummary(ContractModel):
    record_id: UUID
    display_name: str
    created_at: datetime
    expires_at: datetime
    source_format: Literal["csv"]
    original_sampling_rate_hz: float = Field(gt=0)
    model_sampling_rate_hz: Literal[360] = 360
    resampled: bool
    duration_sec: float = Field(ge=0)
    n_samples: int = Field(ge=0)
    lead_used: str
    lead_validated: bool
    n_beats: int = Field(ge=0)
    n_beats_scored: int = Field(ge=0)
    n_beats_unscored: int = Field(ge=0)
    mean_heart_rate_bpm: float | None = None
    heart_rate_range_bpm: HeartRateRange | None = None
    class_counts_predicted: dict[ClassCode, int]
    class_percent_estimated: dict[ClassCode, float]
    review_progress: ReviewProgress
    warnings: list[WarningItem]
    model_version: str | None = None
    model_is_stub: bool
    model_calibrated: bool


RecordSourceFormat = Literal["csv"]
