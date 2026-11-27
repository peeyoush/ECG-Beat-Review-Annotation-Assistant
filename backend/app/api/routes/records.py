from typing import Literal
from uuid import UUID
from fastapi import APIRouter, Depends, File, Form, Response, UploadFile
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_model_pipeline
from app.core.config import get_settings
from app.io.validators import IngestionError
from app.ml.pipeline import Pipeline
from app.schemas.record import RecordSummary
from app.schemas.errors import ErrorResponse
from app.services.record_service import create_record_from_uploads, delete_record, get_record_summary

router = APIRouter()


@router.post(
    "/records", status_code=201, response_model=RecordSummary, summary="Create Record",
    responses={400: {"model": ErrorResponse}, 413: {"model": ErrorResponse}, 415: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
async def create_record(
    signal_file: UploadFile = File(..., description="ECG signal CSV file"),
    annotation_file: UploadFile = File(..., description="Beat annotation text file"),
    format_hint: Literal["csv"] = Form("csv"),
    lead_name: str | None = Form(None),
    sampling_rate_hz: float | None = Form(None, gt=0),
    allow_unvalidated_lead: bool = Form(False),
    display_name: str | None = Form(None),
    session: Session = Depends(get_db),
    pipeline: Pipeline = Depends(get_model_pipeline),
) -> RecordSummary:
    _ = format_hint
    max_bytes = get_settings().upload_max_bytes
    signal_bytes = await signal_file.read(max_bytes + 1)
    if len(signal_bytes) > max_bytes:
        raise IngestionError("FILE_TOO_LARGE", 413, "Combined upload exceeds the 100 MB request limit.", {"max_bytes": max_bytes})
    annotation_bytes = await annotation_file.read(max_bytes - len(signal_bytes) + 1)
    if len(signal_bytes) + len(annotation_bytes) > max_bytes:
        raise IngestionError("FILE_TOO_LARGE", 413, "Combined upload exceeds the 100 MB request limit.", {"max_bytes": max_bytes})
    return create_record_from_uploads(
        session, pipeline, signal_bytes, annotation_bytes,
        display_name=display_name, lead_name=lead_name,
        sampling_rate_hz=sampling_rate_hz,
        allow_unvalidated_lead=allow_unvalidated_lead,
    )


@router.get("/records/{record_id}", response_model=RecordSummary, summary="Get Record", responses={404: {"model": ErrorResponse}})
def get_record(record_id: UUID, session: Session = Depends(get_db)) -> RecordSummary:
    return get_record_summary(session, record_id)


@router.delete("/records/{record_id}", status_code=204, summary="Delete Record", responses={404: {"model": ErrorResponse}})
def delete_record_endpoint(record_id: UUID, session: Session = Depends(get_db)) -> Response:
    delete_record(session, record_id)
    return Response(status_code=204)
