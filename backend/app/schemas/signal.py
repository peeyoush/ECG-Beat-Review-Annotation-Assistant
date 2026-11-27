from __future__ import annotations

from typing import Literal
from uuid import UUID
from pydantic import Field
from app.schemas.common import ContractModel


class SignalResponse(ContractModel):
    record_id: UUID
    start_sec: float = Field(ge=0)
    end_sec: float = Field(ge=0)
    sampling_rate: Literal[360] = 360
    lead: str
    y_unit: str
    n_points: int = Field(ge=0)
    downsampled: bool
    t: list[float]
    v: list[float]

