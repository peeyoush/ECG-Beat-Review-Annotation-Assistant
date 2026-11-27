from typing import Literal
from app.schemas.common import ContractModel

ExportFormat = Literal["csv", "json", "physionet"]


class ExportMetadata(ContractModel):
    format: ExportFormat
    filename: str
    content_type: str
    record_id: str
    exported_beats: int
