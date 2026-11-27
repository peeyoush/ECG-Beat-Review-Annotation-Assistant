from __future__ import annotations

from typing import Literal
from pydantic import Field, model_validator
from app.schemas.common import ClassCode, ContractModel, SupportLevel

LabelSource = Literal["model", "human", "unlabelled"]
BeatSort = Literal["time", "confidence_asc", "confidence_desc"]


class BeatItem(ContractModel):
    beat_id: int = Field(ge=0)
    sample_index: int = Field(ge=0)
    time_sec: float = Field(ge=0)
    scored: bool
    model_label: ClassCode | None = None
    probabilities: dict[ClassCode, float] | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    low_confidence: bool | None = None
    support_level: SupportLevel | None = None
    final_label: ClassCode | None = None
    label_source: LabelSource
    reviewed: bool
    pre_rr_sec: float | None = Field(default=None, ge=0)
    post_rr_sec: float | None = Field(default=None, ge=0)
    qc_flags: list[str] = Field(default_factory=list)


class BeatListResponse(ContractModel):
    items: list[BeatItem]
    total: int = Field(ge=0)
    offset: int = Field(ge=0)
    limit: int = Field(ge=1, le=1000)


class BeatUpdateRequest(ContractModel):
    final_label: ClassCode | None = None
    reviewed: bool | None = None

    @model_validator(mode="after")
    def require_update_field(self):
        if not self.model_fields_set:
            raise ValueError("At least one of final_label or reviewed must be supplied.")
        if self.final_label is None and "final_label" in self.model_fields_set:
            raise ValueError("final_label cannot be null; omit it when only updating reviewed.")
        return self
