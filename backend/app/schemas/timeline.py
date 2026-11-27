from __future__ import annotations

from uuid import UUID
from pydantic import Field
from app.schemas.common import ClassCode, ContractModel


class TimelineBin(ContractModel):
    start_sec: float = Field(ge=0)
    end_sec: float = Field(ge=0)
    counts_by_final_label: dict[ClassCode, int]
    total_beats: int = Field(ge=0)


class TimelineResponse(ContractModel):
    record_id: UUID
    bin_size_sec: float = Field(gt=0)
    bins: list[TimelineBin]
