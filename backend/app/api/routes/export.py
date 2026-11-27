from typing import Literal
from uuid import UUID
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.schemas.errors import ErrorResponse
from app.services.export_service import export_record

router = APIRouter()


@router.get("/records/{record_id}/export", summary="Export Record", responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}, 501: {"description": "PhysioNet export is not enabled; CSV/JSON export is available."}})
def export_record_endpoint(
    record_id: UUID, format: Literal["csv", "json", "physionet"] = "csv",
    session: Session = Depends(get_db),
) -> Response:
    if format == "physionet":
        # Keep this stretch export explicitly disabled; the class-to-symbol map is not verified.
        from fastapi import HTTPException
        raise HTTPException(status_code=501, detail="PhysioNet .atr export is not enabled until symbol mapping and round-trip behaviour are verified.")
    content, content_type, filename = export_record(session, record_id, format)
    return Response(content=content, media_type=content_type, headers={"Content-Disposition": f'attachment; filename="{filename}"'})
