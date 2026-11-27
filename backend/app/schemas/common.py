from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

ClassCode = Literal["N", "S", "V", "F", "Q"]
SupportLevel = Literal["supported", "experimental", "unsupported"]
WarningSeverity = Literal["info", "warning", "critical"]
WarningCode = Literal[
    "STUB_MODEL",
    "LEAD_NOT_VALIDATED",
    "RESAMPLED_TO_360HZ",
    "UNKNOWN_ANNOTATION_SYMBOLS",
    "BEATS_NOT_SCORED_EDGE",
    "RR_INTERVALS_MASKED",
    "NOISY_SEGMENTS_MARKED",
    "MODEL_NOT_CALIBRATED",
]

CLASS_ORDER: tuple[ClassCode, ...] = ("N", "S", "V", "F", "Q")


class ContractModel(BaseModel):
    """Base for public API payloads; reject undeclared fields to expose drift."""

    model_config = ConfigDict(extra="forbid", use_enum_values=True)


class WarningItem(ContractModel):
    code: WarningCode
    severity: WarningSeverity
    message: str


class ModelRuntimeInfo(ContractModel):
    loaded: bool
    version: str | None = None
    is_stub: bool
    calibrated: bool
    confidence_threshold: float | None = None


class HealthResponse(ContractModel):
    status: Literal["ok"]
    api_version: str
    time_utc: str
    model: ModelRuntimeInfo


class ClassInfo(ContractModel):
    code: ClassCode
    name: str
    support_level: SupportLevel
    description: str


class ClassCatalog(ContractModel):
    class_order: list[ClassCode] = Field(min_length=5, max_length=5)
    classes: list[ClassInfo] = Field(min_length=5, max_length=5)
    notice: str
